"""Download ENTSO-E data (generation per production type, cross-border physical flows) into a local cache.

Layout of the cache (all values in MW, UTC timestamps, native ENTSO-E resolution):
    data/raw/gen/<ZONE>_<YEAR>.parquet        columns = ENTSO-E production type names
    data/raw/flow/<FROM>_<TO>_<YEAR>.parquet  column  = "mw" (physical flow FROM -> TO)
    data/raw/price/<ZONE>_<YEAR>.parquet      column  = "eur_mwh" (day-ahead price; Switzerland only, for
                                               the price-guided scenario)
    *.none                                     marker: queried, no data published (not re-queried)
    *.partial                                  marker: some months failed; the year is fetched again next run

The download is resumable: files already present are skipped, so an interrupted run simply continues
where it stopped when started again. Ten years for ~40 countries and ~90 borders means ~2,100 jobs; generation
and flows are requested one whole year per request (ENTSO-E allows up to one year), falling back to month by
month only if that fails. The first run still takes a few hours, more when the ENTSO-E servers are busy (HTTP 599). Switzerland, its neighbours and recent years are fetched first, so results for
the core region are usable early.
"""
from __future__ import annotations

import logging
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Iterable

import pandas as pd

from .files import save_parquet
from . import config

log = logging.getLogger(__name__)


class TokenError(Exception):
    """ENTSO-E rejected the security token: the only error that stops a download run."""


# Fetch order: Switzerland and its neighbours first, then their neighbours, then the rest.
_CORE = {"CH": 0, "DE": 0, "FR": 0, "AT": 0, "IT": 0}
_RING2 = {"BE", "NL", "LU", "CZ", "PL", "DK", "SI", "ES", "GR", "HU", "SK", "HR", "ME", "NO", "SE"}


PRICE_ZONES = ["CH"]


def _priority(zones: tuple[str, ...]) -> int:
    return min(_CORE.get(z, 1 if z in _RING2 else 2) for z in zones)


@dataclass
class Job:
    kind: str          # "gen" | "flow" | "price"
    year: int
    zone: str = ""
    src: str = ""
    dst: str = ""
    partial: list | None = None   # months that failed (the year is cached and retried on the next run)
    since: pd.Timestamp | None = None   # refresh: only request from here on and merge into the cached file

    def path(self, raw: Path) -> Path:
        if self.kind == "gen":
            return raw / "gen" / f"{self.zone}_{self.year}.parquet"
        if self.kind == "price":
            return raw / "price" / f"{self.zone}_{self.year}.parquet"
        return raw / "flow" / f"{self.src}_{self.dst}_{self.year}.parquet"

    def label(self) -> str:
        if self.kind in ("gen", "price"):
            return f"{self.kind} {self.zone} {self.year}"
        return f"flow {self.src}->{self.dst} {self.year}"


def _year_bounds(year: int) -> tuple[pd.Timestamp, pd.Timestamp] | None:
    start = pd.Timestamp(f"{year}-01-01", tz="UTC")
    end = pd.Timestamp(f"{year + 1}-01-01", tz="UTC")
    now = pd.Timestamp.now(tz="UTC").floor("D")
    if start >= now:
        return None
    return start, min(end, now)


# A refresh requests only the tail of a cached year: from the last cached quarter-hour minus this many days (ENTSO-E
# and the TSOs still correct recent values), instead of the whole year again.
REFRESH_LOOKBACK = pd.Timedelta(days=7)


def _refresh_start(p: Path, year: int) -> pd.Timestamp | None:
    """Start of the refresh window for a cached file, or None (request the whole year)."""
    try:
        idx = pd.read_parquet(p, columns=[]).index
    except Exception:
        return None
    if len(idx) == 0:
        return None
    start = pd.Timestamp(f"{year}-01-01", tz="UTC")
    return max(start, pd.DatetimeIndex(idx).tz_convert("UTC").max().floor("D") - REFRESH_LOOKBACK)


NONE_RECHECK = pd.Timedelta(days=7)


def _age(p: Path) -> pd.Timedelta:
    try:
        return pd.Timestamp.now(tz="UTC") - pd.Timestamp(p.stat().st_mtime, unit="s", tz="UTC")
    except OSError:
        return pd.Timedelta.max


def plan_jobs(years: Iterable[int], raw: Path, refresh_current_year: bool | Iterable[int] = False) -> list[Job]:
    """refresh_current_year: True = refresh the current year; or a list of years to refresh. A refresh of a complete
    cached file only requests the last days (see REFRESH_LOOKBACK) and merges them in."""
    jobs: list[Job] = []
    this_year = pd.Timestamp.now(tz="UTC").year
    if refresh_current_year is True:
        refresh = {this_year}
    elif refresh_current_year:
        refresh = set(refresh_current_year)
    else:
        refresh = set()
    for y in years:
        if _year_bounds(y) is None:
            continue
        cands = [Job("gen", y, zone=z) for z in config.GEN_ZONES] + [Job("price", y, zone=z) for z in PRICE_ZONES]
        for a, b in config.BORDERS:
            cands += [Job("flow", y, src=a, dst=b), Job("flow", y, src=b, dst=a)]
        for j in cands:
            p = j.path(raw)
            done = (p.exists() or p.with_suffix(".none").exists()) and not p.with_suffix(".partial").exists()
            if done and y not in refresh:
                continue
            if done and p.exists():
                j.since = _refresh_start(p, y)
            elif done and _age(p.with_suffix(".none")) < NONE_RECHECK:
                continue                 # nothing published (e.g. borders to Russia): ask again once a week only
            jobs.append(j)
    # core region first, recent years first, generation before flows
    jobs.sort(key=lambda j: (_priority((j.zone,) if j.kind != "flow" else (j.src, j.dst)), -j.year, j.kind == "flow"))
    return jobs


def _generation_frame(raw_df: pd.DataFrame) -> pd.DataFrame:
    """Keep 'Actual Aggregated' (generation), drop 'Actual Consumption' (e.g. pumping)."""
    df = raw_df
    if isinstance(df.columns, pd.MultiIndex):
        keep = [c for c in df.columns if str(c[-1]).lower().startswith("actual aggregated")]
        df = df[keep]
        df.columns = [c[0] for c in df.columns]
    df = df.T.groupby(level=0).sum(min_count=1).T  # merge duplicate type columns
    df.index = pd.DatetimeIndex(df.index).tz_convert("UTC")
    return df.astype("float64")


def _no_data_errors() -> tuple:
    from entsoe.exceptions import InvalidBusinessParameterError, InvalidParameterError, NoMatchingDataError
    return NoMatchingDataError, InvalidBusinessParameterError, InvalidParameterError


def _year_generation(client, code: str, start: pd.Timestamp, end: pd.Timestamp) -> pd.DataFrame:
    """One request for the whole year (ENTSO-E allows up to one year per request), bypassing entsoe-py's
    month-by-month splitting. Raises if the client cannot do it; the caller then falls back to months."""
    from entsoe import EntsoeRawClient
    from entsoe.mappings import lookup_area
    from entsoe.parsers import parse_generation
    text = EntsoeRawClient.query_generation(client, country_code=lookup_area(code), start=start, end=end)
    return parse_generation(text).truncate(before=start, after=end)


def _year_flows(client, a: str, b: str, start: pd.Timestamp, end: pd.Timestamp) -> pd.Series:
    from entsoe import EntsoeRawClient
    from entsoe.mappings import lookup_area
    from entsoe.parsers import parse_crossborder_flows
    text = EntsoeRawClient.query_crossborder_flows(client, country_code_from=lookup_area(a),
                                                   country_code_to=lookup_area(b), start=start, end=end)
    return parse_crossborder_flows(text).truncate(before=start, after=end)


def _month_bounds(start: pd.Timestamp, end: pd.Timestamp) -> list[tuple[pd.Timestamp, pd.Timestamp]]:
    bounds = list(pd.date_range(start, end, freq="MS", tz="UTC")) or [start]
    if bounds[0] > start:
        bounds.insert(0, start)
    if bounds[-1] < end:
        bounds.append(end)
    return list(zip(bounds[:-1], bounds[1:]))


def _query_generation(client, code: str, start: pd.Timestamp, end: pd.Timestamp, job: Job) -> pd.DataFrame | None:
    """Generation for a year: one request for the whole year; if that fails, month by month.

    Month by month, each month is cleaned before combining.

    entsoe-py splits the year into months itself but then concatenates months whose columns differ
    (with/without 'Actual Consumption' for pumped storage), which fails with NotImplementedError.
    Here every month is normalised first; a month that keeps failing is skipped and reported."""
    no_data = _no_data_errors()
    try:
        raw = _with_retry(lambda: _year_generation(client, code, start, end), job)
        return _generation_frame(raw) if raw is not None and len(raw) else None
    except no_data:
        return None
    except TokenError:
        raise
    except Exception as e:                          # e.g. client without raw access, oversized answer
        log.info("%s: whole-year request failed (%s), trying month by month", job.label(), type(e).__name__)
    frames, failed = [], []
    for a, b in _month_bounds(start, end):
        try:
            raw = _with_retry(lambda a=a, b=b: client.query_generation(code, start=a, end=b), job)
        except no_data:
            continue
        except TokenError:
            raise
        except Exception as e:                      # keep the rest of the year
            failed.append(f"{a:%Y-%m}: {type(e).__name__}")
            continue
        if raw is not None and len(raw):
            frames.append(_generation_frame(raw))
    if failed:
        log.warning("%s: months skipped (%s)", job.label(), ", ".join(failed))
        job.partial = failed
    if not frames:
        return None
    df = pd.concat(frames).sort_index()
    df = df[~df.index.duplicated(keep="first")]
    return df.T.groupby(level=0).sum(min_count=1).T


def _price_series(parsed) -> pd.Series:
    """entsoe-py returns a dict {'15min','30min','60min'} (or a Series in old versions): one 15-min series,
    finest resolution first."""
    if isinstance(parsed, pd.Series):
        parts = [parsed]
    else:
        parts = [parsed.get(k) for k in ("15min", "30min", "60min")]
    out = None
    for p in parts:
        if p is None or len(p) == 0:
            continue
        p = p.astype("float64")
        p.index = pd.DatetimeIndex(p.index).tz_convert("UTC")
        p = p[~p.index.duplicated()].sort_index()
        step = pd.Series(p.index).diff().median() if len(p) > 1 else pd.Timedelta("60min")
        step = step if pd.notna(step) else pd.Timedelta("60min")
        k = max(int(step / pd.Timedelta("15min")), 1)
        p = p.reindex(pd.date_range(p.index[0], p.index[-1] + step - pd.Timedelta("15min"),
                                    freq="15min", tz="UTC"))
        p = p.ffill(limit=k - 1) if k > 1 else p
        out = p if out is None else out.combine_first(p)
    return out if out is not None else pd.Series(dtype="float64")


def _query_prices(client, code: str, start: pd.Timestamp, end: pd.Timestamp, job: Job) -> pd.Series | None:
    """Day-ahead prices for a year: one request; if that fails, month by month."""
    from entsoe import EntsoeRawClient
    from entsoe.mappings import lookup_area
    from entsoe.parsers import parse_prices
    no_data = _no_data_errors()

    def one(a, b):
        return _price_series(parse_prices(EntsoeRawClient.query_day_ahead_prices(client, lookup_area(code), start=a, end=b)))
    try:
        s = _with_retry(lambda: one(start, end), job)
        if s is not None and len(s):
            return s.truncate(before=start, after=end - pd.Timedelta("15min"))
    except no_data:
        return None
    except TokenError:
        raise
    except Exception as e:
        log.info("%s: whole-year request failed (%s), trying month by month", job.label(), type(e).__name__)
    parts, failed = [], []
    for a, b in _month_bounds(start, end):
        try:
            s = _with_retry(lambda a=a, b=b: one(a, b), job)
        except no_data:
            continue
        except TokenError:
            raise
        except Exception as e:
            failed.append(f"{a:%Y-%m}: {type(e).__name__}")
            continue
        if s is not None and len(s):
            parts.append(s.truncate(before=a, after=b - pd.Timedelta("15min")))
    if failed:
        job.partial = failed
    if not parts:
        return None
    s = pd.concat(parts).sort_index()
    return s[~s.index.duplicated(keep="first")]


def _run_job(client, job: Job) -> pd.DataFrame | pd.Series | None:
    no_data = _no_data_errors()
    start, end = _year_bounds(job.year)
    if job.since is not None:
        start = job.since
        if start >= end:
            return None
    if job.kind == "price":
        s = _query_prices(client, job.zone, start, end, job)
        return None if s is None or len(s) == 0 else s.rename("eur_mwh")
    if job.kind == "gen":
        for code in config.GEN_ZONES[job.zone]:
            if isinstance(code, tuple):
                parts = [p for sub in code if (p := _query_generation(client, sub, start, end, job)) is not None]
                if not parts:
                    continue
                df = pd.concat(parts, axis=1)
                return df.T.groupby(level=0).sum(min_count=1).T
            try:
                df = _query_generation(client, code, start, end, job)
            except no_data:
                continue
            if df is not None:
                return df
        return None
    for a in config.FLOW_CODES.get(job.src, [job.src]):
        for b in config.FLOW_CODES.get(job.dst, [job.dst]):
            try:
                s = _query_flows(client, a, b, start, end, job)
            except (KeyError, ValueError):  # unknown area code combination in entsoe-py
                continue
            if s is None:
                continue
            s.index = pd.DatetimeIndex(s.index).tz_convert("UTC")
            return s.astype("float64").rename("mw")
    return None


def _query_flows(client, a: str, b: str, start: pd.Timestamp, end: pd.Timestamp, job: Job) -> pd.Series | None:
    """Physical flows a -> b for a year: one request; if that fails, month by month."""
    no_data = _no_data_errors()
    try:
        s = _with_retry(lambda: _year_flows(client, a, b, start, end), job)
        return s if s is not None and len(s) else None
    except no_data:
        return None
    except (TokenError, KeyError, ValueError):
        raise
    except Exception as e:
        log.info("%s: whole-year request failed (%s), trying month by month", job.label(), type(e).__name__)
    parts, failed = [], []
    for m0, m1 in _month_bounds(start, end):
        try:
            s = _with_retry(lambda m0=m0, m1=m1: client.query_crossborder_flows(a, b, start=m0, end=m1), job)
        except no_data:
            continue
        except TokenError:
            raise
        except Exception as e:
            failed.append(f"{m0:%Y-%m}: {type(e).__name__}")
            continue
        if s is not None and len(s):
            parts.append(s)
    if failed:
        job.partial = failed
    if not parts:
        return None
    s = pd.concat(parts).sort_index()
    return s[~s.index.duplicated(keep="first")]


def _with_retry(fn: Callable, job: Job, tries: int = 4):
    import requests

    delay = 5.0
    for attempt in range(tries):
        try:
            return fn()
        except requests.HTTPError as e:  # 429 rate limit, 5xx server errors
            code = getattr(e.response, "status_code", None)
            if code in (401, 403):
                raise TokenError("ENTSO-E rejected the token (HTTP %s). Check the security token." % code) from e
            if attempt == tries - 1:
                raise
        except (requests.ConnectionError, requests.Timeout):
            if attempt == tries - 1:
                raise
        log.warning("retry %s in %.0fs", job.label(), delay)
        time.sleep(delay)
        delay *= 2


def _hide_token(text: str) -> str:
    """Error messages of requests can contain the full URL, including the token: never print or store it."""
    import re
    return re.sub(r"(securityToken=)[^&\s'\"]+", r"\1***", text)


REQUEST_TIMEOUT = 45          # seconds per ENTSO-E request


def fetch(token: str, years: Iterable[int], data_dir: Path, workers: int = 4,
          refresh_current_year: bool | Iterable[int] = False,
          progress: Callable[[int, int, str], None] | None = None) -> dict:
    """Download everything that is not cached yet. Returns a summary dict."""
    from entsoe import EntsoePandasClient

    raw = Path(data_dir) / "raw"
    (raw / "gen").mkdir(parents=True, exist_ok=True)
    (raw / "flow").mkdir(parents=True, exist_ok=True)
    (raw / "price").mkdir(parents=True, exist_ok=True)
    jobs = plan_jobs(years, raw, refresh_current_year)
    summary = {"planned": len(jobs), "ok": 0, "empty": 0, "failed": [], "partial": []}
    if not jobs:
        return summary
    # A request that hangs is cut after REQUEST_TIMEOUT s and retried, instead of blocking a worker for minutes.
    client = EntsoePandasClient(api_key=token, retry_count=2, retry_delay=5, timeout=REQUEST_TIMEOUT)
    took: dict[str, float] = {}

    def work(job: Job):
        t0 = time.monotonic()
        try:
            return _work(job)
        finally:
            took[job.label()] = time.monotonic() - t0

    def _work(job: Job):
        res = _with_retry(lambda: _run_job(client, job), job)
        p = job.path(raw)
        if job.since is not None:                    # refresh: keep the cached file, replace only its tail
            if res is None or len(res) == 0:
                return job, "empty"
            if isinstance(res, pd.Series):
                res = res.to_frame()
            old = pd.read_parquet(p)
            old = old[pd.DatetimeIndex(old.index).tz_convert("UTC") < job.since]
            res = pd.concat([old, res]).sort_index()
            res = res[~res.index.duplicated(keep="last")]
        if res is None or len(res) == 0:
            p.with_suffix(".none").write_text("no data published")
            return job, "empty"
        if isinstance(res, pd.Series):
            res = res.to_frame()
        save_parquet(res, p)
        marker = p.with_suffix(".partial")
        if job.partial:
            marker.write_text("\n".join(job.partial))           # keep what we have; retry the year next run
            summary["partial"].append(f"{job.label()}: months skipped {', '.join(job.partial)}")
        elif marker.exists():
            marker.unlink()
        return job, "ok"

    done = 0
    with ThreadPoolExecutor(max_workers=workers) as ex:  # ENTSO-E allows 400 requests/minute
        futs = {ex.submit(work, j): j for j in jobs}
        for f in as_completed(futs):
            j = futs[f]
            done += 1
            try:
                _, status = f.result()
                summary[status] += 1
            except TokenError:
                ex.shutdown(cancel_futures=True)
                raise
            except Exception as e:  # keep going, report at the end; not cached, so retried next run
                summary["failed"].append(_hide_token(f"{j.label()}: {type(e).__name__}: {e}"))
            if progress:
                progress(done, len(jobs), j.label())
    slow = sorted(took.items(), key=lambda kv: -kv[1])[:5]
    summary["slowest"] = [f"{k} {v:.0f}s" for k, v in slow]
    log.info("fetch: %d requests, %d workers; slowest: %s", len(jobs), workers, ", ".join(summary["slowest"]))
    return summary
