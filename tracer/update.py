"""Daily incremental update: fetch what is new from ENTSO-E and recompute only what changed.

    python -m tracer.pipeline update                      # data + baseline
    python -m tracer.pipeline update --scenarios          # + scenario variants of the web page
    python -m tracer.pipeline update --scenarios --web site --previous prev_site/data

What it does:
1. Downloads what is new since the cached data, plus the last 7 days again (ENTSO-E publishes with about one
   hour delay and corrects recent values); in January also the end of the previous year.
2. Compares a fingerprint of every downloaded file (rows, last timestamp, sum of values) with the state before.
   Only years whose data changed are traced again.
3. Optionally recomputes the scenario variants for the current winter and exports the web page, keeping the
   older months from the previous export.
4. Writes data/update_state.json: last check, last change, data available until, and which years changed.
   The local app checks once per day, the GitHub workflow runs daily.
"""
from __future__ import annotations

import hashlib
import json
import logging
import os
from pathlib import Path

import numpy as np
import pandas as pd

log = logging.getLogger(__name__)

STATE_FILE = "update_state.json"
LOCK_FILE = "update.lock"
CHECK_EVERY = pd.Timedelta(hours=24)
RETRY_AFTER = pd.Timedelta(hours=3)


def state_path(data_dir: Path) -> Path:
    return Path(data_dir) / STATE_FILE


def read_state(data_dir: Path) -> dict:
    p = state_path(data_dir)
    try:
        return json.loads(p.read_text()) if p.exists() else {}
    except (OSError, ValueError):
        return {}


def due(data_dir: Path, now: pd.Timestamp | None = None) -> bool:
    """True if the last check is older than one day (or never happened) and no update is running."""
    now = now or pd.Timestamp.now(tz="UTC")
    lock = Path(data_dir) / LOCK_FILE
    if lock.exists() and now - pd.Timestamp(lock.stat().st_mtime, unit="s", tz="UTC") < pd.Timedelta(hours=6):
        return False
    st = read_state(data_dir)
    last = st.get("last_check")
    every = RETRY_AFTER if st.get("fetch_ok") is False else CHECK_EVERY   # ENTSO-E unreachable: try again sooner
    return last is None or now - pd.Timestamp(last) >= every


class exclusive:
    """Holds the update lock while a manual compute runs; waits (up to 1 h) if a background update is running."""

    def __init__(self, data_dir: Path):
        self.lock = Path(data_dir) / LOCK_FILE

    def __enter__(self):
        import time
        waited = 0
        while self.lock.exists() and waited < 3600 and \
                pd.Timestamp.now(tz="UTC") - pd.Timestamp(self.lock.stat().st_mtime, unit="s", tz="UTC") < pd.Timedelta(hours=6):
            if waited == 0:
                print("A background update is running; waiting until it has finished …", flush=True)
            time.sleep(10)
            waited += 10
        self.lock.parent.mkdir(parents=True, exist_ok=True)
        self.lock.write_text(f"compute {os.getpid()}")
        return self

    def __exit__(self, *exc):
        self.lock.unlink(missing_ok=True)
        return False


def years_to_refresh(now: pd.Timestamp) -> list[int]:
    return [now.year - 1, now.year] if now.month == 1 else [now.year]


def _file_print(p: Path) -> str:
    try:
        df = pd.read_parquet(p)
    except Exception:
        return "unreadable"
    v = df.select_dtypes("number").to_numpy(dtype=float)
    last = str(df.index.max()) if len(df) else ""
    return f"{len(df)}|{last}|{np.nansum(v):.3f}"


def fingerprint(data_dir: Path, year: int) -> str:
    """One hash over all downloaded files of a year (generation, flows, prices)."""
    raw = Path(data_dir) / "raw"
    h = hashlib.sha1()
    for p in sorted(list(raw.glob(f"*/*_{year}.parquet"))):
        h.update(p.relative_to(raw).as_posix().encode())
        h.update(_file_print(p).encode())
    return h.hexdigest()


def data_until(data_dir: Path) -> str | None:
    """Last quarter-hour with traced Swiss consumption."""
    res = sorted((Path(data_dir) / "results").glob("ch_*.parquet"))
    if not res:
        return None
    df = pd.read_parquet(res[-1], columns=["D"])
    d = df.index[df["D"].to_numpy() > 0]
    return d.max().isoformat() if len(d) else None


def update(data_dir: Path, token: str, scenarios: bool = False, web_out: Path | None = None,
           previous: Path | None = None, force: bool = False, use_swissgrid: bool = True) -> dict:
    from .fetch import fetch
    from .pipeline import compute_year

    data_dir = Path(data_dir)
    data_dir.mkdir(parents=True, exist_ok=True)
    lock = data_dir / LOCK_FILE
    lock.write_text(str(os.getpid()))
    now = pd.Timestamp.now(tz="UTC")
    try:
        years = years_to_refresh(now)
        before = {y: fingerprint(data_dir, y) for y in years}
        summary = fetch(token, years, data_dir, refresh_current_year=years)
        after = {y: fingerprint(data_dir, y) for y in years}
        missing = [y for y in years if not (data_dir / "results" / f"ch_{y}.parquet").exists()]
        changed = sorted({y for y in years if before[y] != after[y] or force} | set(missing))
        traced = []
        for y in changed:
            try:
                compute_year(data_dir, y, use_swissgrid=use_swissgrid)
                traced.append(y)
            except FileNotFoundError as e:
                log.warning("%s", e)
        if traced and scenarios:
            _scenarios(data_dir, now, use_swissgrid)
        state = read_state(data_dir)
        state.update({"last_check": now.isoformat(), "checked_years": years, "changed_years": traced,
                      "fetch_failed": len(summary["failed"]), "data_until": data_until(data_dir),
                      "fetch_ok": bool(summary.get("ok", 0) + summary.get("empty", 0) > 0 or not summary["failed"])})
        if traced:
            state["last_change"] = now.isoformat()
        state_path(data_dir).write_text(json.dumps(state, indent=1))
        if web_out is not None and (traced or force or not (Path(web_out) / "data" / "meta.json").exists()):
            from .web_export import export
            export(data_dir, Path(web_out), previous=Path(previous) if previous else None,
                   scenario_cutoff=(now.year - 1, 10) if previous else None, state=state)
        state["web_rebuilt"] = bool(web_out is not None and (traced or force))
        return state
    finally:
        lock.unlink(missing_ok=True)


def _scenarios(data_dir: Path, now: pd.Timestamp, use_swissgrid: bool) -> None:
    """Recompute the web scenario variants for the previous and the current year (covers the current winter)."""
    from . import scenario as S
    years = [y for y in (now.year - 1, now.year) if (data_dir / "results" / f"ch_{y}.parquet").exists()]
    have_prices = any((data_dir / "raw" / "price" / f"CH_{y}.parquet").exists() for y in years)
    for s in S.web_grid():
        if s.dispersion == "price" and not have_prices:
            continue
        S.run(data_dir, years, s, use_swissgrid=use_swissgrid)
