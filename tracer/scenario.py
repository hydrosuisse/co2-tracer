"""Scenario: additional Swiss storage hydropower in winter, traced through the whole European network.

1. Dispatch. X TWh per winter half-year (BFE definition: October to March) are spread over the winter
   quarter-hours: equally (flat), in proportion to Swiss net imports, in proportion to the CO2 carried
   by imports, or price-guided (into the quarter-hours with the highest Swiss day-ahead price, as a
   reservoir operator would; needs the ENTSO-E prices, fetched together with the other data).
   Power limit: the extra water runs through the existing storage and pumped-storage turbines, so in every
   quarter-hour at most their free capacity is available: installed capacity (WASTA, BFE) minus what those
   plants already produce at that moment (ENTSO-E). Energy that does not fit moves to other quarter-hours. A turbine power cap (MW) can be set; energy above it moves to other quarter-hours.
   Optionally a share is taken from the preceding summer (water held back in the reservoir).
2. Replacement in Switzerland. The extra production first replaces Swiss fossil/thermal production
   (optional, most expensive first), then imports on all borders pro rata; any surplus is exported.
   In summer (water held back) exports fall first, then imports rise. Swiss demand is unchanged.
3. Re-dispatch abroad. Every change on a Swiss border is balanced by the neighbour's own generation, so
   that its demand stays unchanged too: if Switzerland imports less or exports more, the neighbour
   produces less, either at its merit-order margin (most expensive fossil technology first, then flexible
   hydro, then nuclear, then pro rata) or pro rata across its whole generation mix ("average").
Reserve power plants (optional, "what if"): 583 MW of thermal reserve plants (UVEK selection of May 2025) run
   either when the Swiss day-ahead auction does not clear (price at the technical maximum) or for a fixed energy
   per winter in the most expensive quarter-hours. On the network they act like any additional Swiss production
   (same replacement and re-dispatch rules); they are traced in the reservoir slot, and their own emissions are
   added per fuel afterwards (natural gas or HVO), so the fuel can be switched without re-tracing.
4. Re-tracing. The modified network is traced again for the whole of Europe with the pooled rule, so
   the lower carbon intensity of Swiss exports, and of neighbours whose generation fell, propagates to
   every country's consumption mix, including loop flows back into Switzerland.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Callable

import numpy as np
import pandas as pd

from .files import save_parquet
from . import config

WINTER_MONTHS = (10, 11, 12, 1, 2, 3)       # BFE / ElCom winter half-year
# Maximum possible output at the generator of Swiss storage (49.3 %) and pumped-storage (21.3 %) plants,
# WASTA (BFE), status 1 January 2026: 16'475 MW in total -> 11'631 MW.
WASTA_TOTAL_MW = 16475.0
WASTA_STORAGE_SHARE = 0.493 + 0.213
STORAGE_TURBINE_MW = round(WASTA_TOTAL_MW * WASTA_STORAGE_SHARE)
SUMMER_MONTHS = (4, 5, 6, 7, 8, 9)
# Reserve power plants selected by UVEK in May 2025: Monthey 55, Sisslerfeld 1 13, Stein 44, Sisslerfeld 2 180,
# Auhafen 291 MW.
RESERVE_MW = 583.0
# Missing market clearing: the Swiss day-ahead auction ends at its technical maximum price (3000 EUR/MWh until
# 2022, 4000 since); taken as reached from 3000 EUR/MWh.
CLEARING_PRICE = 3000.0
# Swiss production that new storage hydro may displace, most expensive first.
DISPLACEABLE_CH = ["oil", "oil_shale", "peat", "other", "coal_gas", "gas", "hard_coal", "lignite"]
# Order in which a neighbour reduces generation under merit-order re-dispatch (most expensive first).
REDISPATCH_ORDER = list(reversed(config.MERIT_ORDER)) + list(reversed(config.MERIT_FALLBACK))
CAT_IDX = {c: i for i, c in enumerate(config.CATEGORIES)}


@dataclass(frozen=True)
class Settings:
    twh_per_winter: float = 2.0
    dispersion: str = "flat"                # flat | net_imports | import_co2 | price
    cap_mw: float = float(STORAGE_TURBINE_MW)   # installed storage + pumped-storage turbines (WASTA)
    replace: str = "imports"                # imports | domestic_first
    summer_shift: float = 0.0               # kept for old settings; the app no longer offers it
    redispatch: str = "merit"               # merit | average
    reserve: str = "off"                    # off | clearing | fixed (reserve power plants, RESERVE_MW)
    reserve_twh: float = 0.0                # fixed: energy per winter

    def key(self) -> str:
        d = asdict(self)
        if self.reserve == "off":           # variants without reserve keep the keys they had before
            d.pop("reserve"), d.pop("reserve_twh")
        return hashlib.sha1(json.dumps(d, sort_keys=True).encode()).hexdigest()[:10]


# ---------------------------------------------------------------------------- dispatch
def _season_keys(index: pd.DatetimeIndex) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    loc = index.tz_convert("Europe/Zurich")
    m, y = loc.month.to_numpy(), loc.year.to_numpy()
    winter = np.isin(m, WINTER_MONTHS)
    summer = np.isin(m, SUMMER_MONTHS)
    wkey = np.where(m >= 10, y, y - 1)          # winter 2024/25 -> 2024
    return winter, summer, np.where(winter, wkey, y)


def _full_count(kind: str, key: int) -> int:
    """Number of quarter-hours in a complete winter (key = start year) or summer (key = year)."""
    if kind == "winter":
        a, b = pd.Timestamp(f"{key}-10-01", tz="Europe/Zurich"), pd.Timestamp(f"{key + 1}-04-01", tz="Europe/Zurich")
    else:
        a, b = pd.Timestamp(f"{key}-04-01", tz="Europe/Zurich"), pd.Timestamp(f"{key}-10-01", tz="Europe/Zurich")
    return int((b - a) / pd.Timedelta("15min"))


def water_fill(energy_mwh: float, weights: np.ndarray, cap_mw) -> tuple[np.ndarray, float]:
    """Distribute energy (MWh) over quarter-hours in proportion to weights, never above cap_mw
    (a number or one value per quarter-hour).

    Returns power per quarter-hour (MW) and the energy that could not be placed (MWh)."""
    n = len(weights)
    p = np.zeros(n)
    if n == 0 or energy_mwh <= 0:
        return p, max(energy_mwh, 0.0)
    w = np.clip(np.nan_to_num(weights), 0, None)
    cap = np.broadcast_to(np.asarray(cap_mw, dtype=float), (n,))
    if w.sum() <= 0:
        w = np.ones(n)
    w = np.where(cap > 0, w, 0.0)
    if w.sum() <= 0:
        w = (cap > 0).astype(float)
    free = cap > 0
    remaining = energy_mwh
    for _ in range(100):
        ws = w[free].sum()
        if remaining <= 1e-9 or ws <= 0:
            break
        trial = p + remaining * 4 * w / ws * free             # MW; 0.25 h per quarter-hour
        over = free & (trial > cap)
        if not over.any():
            p, remaining = trial, 0.0
            break
        p[over] = cap[over]
        free &= ~over
        remaining = energy_mwh - p.sum() * 0.25
        if not free.any():
            break
    return p, max(remaining, 0.0)


def price_fill(energy_mwh: float, prices: np.ndarray, cap_mw) -> tuple[np.ndarray, float]:
    """Price-guided dispatch: run at the full available power in the most expensive quarter-hours first,
    until the energy is used up. Quarter-hours without a price come last. cap_mw is a number or one value
    per quarter-hour. Returns MW per quarter-hour and the energy that could not be placed (MWh)."""
    n = len(prices)
    p = np.zeros(n)
    if n == 0 or energy_mwh <= 0:
        return p, max(energy_mwh, 0.0)
    cap = np.clip(np.broadcast_to(np.asarray(cap_mw, dtype=float), (n,)), 0, None)
    order = np.argsort(-np.nan_to_num(prices, nan=-np.inf), kind="stable")
    if not np.all(np.isfinite(cap)):                       # no cap: everything in the dearest quarter-hour
        p[order[0]] = energy_mwh * 4
        return p, 0.0
    cum = np.cumsum(cap[order] * 0.25)                     # MWh placed if filled up to each position
    full = int(np.searchsorted(cum, energy_mwh, side="right"))
    p[order[:full]] = cap[order[:full]]
    rest = energy_mwh - (cum[full - 1] if full > 0 else 0.0)
    if full < n and rest > 0:
        p[order[full]] = rest * 4
        rest = 0.0
    return p, max(rest, 0.0)


def load_prices(data_dir: Path, index: pd.DatetimeIndex) -> pd.Series:
    """Swiss day-ahead prices (EUR/MWh) on the 15-minute grid; NaN where none were fetched."""
    raw = Path(data_dir) / "raw" / "price"
    years = sorted(set(index.year))
    parts = [pd.read_parquet(p).iloc[:, 0] for y in years if (p := raw / f"CH_{y}.parquet").exists()]
    if not parts:
        return pd.Series(np.nan, index=index)
    s = pd.concat(parts).sort_index()
    s = s[~s.index.duplicated()]
    return s.reindex(index)


def co2_weights(base: pd.DataFrame) -> pd.Series:
    """Emissions arriving with Swiss imports (life-cycle, MW x g/kWh), from baseline results."""
    w = pd.Series(0.0, index=base.index)
    for nb in config.SWISS_NEIGHBOURS:
        pcols = [c for c in base if c.startswith(f"nbpool__{nb}__")]
        if f"imp__{nb}" not in base or not pcols:
            continue
        g = base[pcols].to_numpy(dtype=float)
        f = np.array([config.factor("lifecycle", nb, c.split("__")[2]) for c in pcols])
        tot = g.sum(axis=1)
        pooled = np.where(tot > 0, (g @ f) / np.where(tot > 0, tot, 1), 0)
        w += base[f"imp__{nb}"].to_numpy(dtype=float) * pooled
    return w


def reserve_dispatch(base: pd.DataFrame, s: Settings, prices: pd.Series | None) -> pd.Series:
    """Output of the reserve power plants (MW) per quarter-hour."""
    idx = base.index
    R = np.zeros(len(idx))
    if s.reserve == "off":
        return pd.Series(R, index=idx, name="R")
    pr = prices.reindex(idx).to_numpy(dtype=float) if prices is not None else np.full(len(idx), np.nan)
    winter, _, key = _season_keys(idx)
    if s.reserve == "clearing":
        R[winter & (np.nan_to_num(pr, nan=-np.inf) >= CLEARING_PRICE)] = RESERVE_MW
    elif s.reserve == "fixed":
        netimp = np.clip(base["I"].to_numpy() - base["E"].to_numpy(), 0, None)
        for k in np.unique(key[winter]):
            sel = winter & (key == k)
            target = s.reserve_twh * 1e6 * sel.sum() / _full_count("winter", int(k))
            rank = pr[sel] if np.isfinite(pr[sel]).any() else netimp[sel]   # no prices: highest net imports
            p, _ = price_fill(target, rank, RESERVE_MW)
            R[sel] = p
    return pd.Series(R, index=idx, name="R")


def clearing_hits(data_dir: Path) -> int:
    """Winter quarter-hours in which the Swiss day-ahead price reached the technical maximum (all years)."""
    raw = Path(data_dir) / "raw" / "price"
    n = 0
    for p in raw.glob("CH_*.parquet"):
        x = pd.read_parquet(p).iloc[:, 0]
        if len(x):
            m = x.index.tz_convert("Europe/Zurich").month
            n += int(((x >= CLEARING_PRICE) & np.isin(m, WINTER_MONTHS)).sum())
    return n


def dispatch(base: pd.DataFrame, s: Settings, prices: pd.Series | None = None) -> tuple[pd.Series, pd.DataFrame]:
    """Signed change in Swiss reservoir output (MW) per quarter-hour from baseline results, plus a summary."""
    idx = base.index
    winter, summer, key = _season_keys(idx)
    H = np.zeros(len(idx))
    if s.dispersion == "net_imports":
        weights = np.clip(base["I"].to_numpy() - base["E"].to_numpy(), 0, None)
    elif s.dispersion == "import_co2":
        weights = co2_weights(base).to_numpy()
    elif s.dispersion == "price":
        if prices is None or prices.reindex(idx).notna().sum() == 0:
            raise ValueError("No Swiss day-ahead prices found (data/raw/price). Fetch the data first.")
        weights = prices.reindex(idx).to_numpy(dtype=float)
    else:
        weights = np.ones(len(idx))
    res = base["prod__hydro_reservoir"].to_numpy(dtype=float) if "prod__hydro_reservoir" in base else np.zeros(len(idx))
    pump = base["prod__hydro_pumped"].to_numpy(dtype=float) if "prod__hydro_pumped" in base else np.zeros(len(idx))
    headroom = np.clip(s.cap_mw - np.nan_to_num(res) - np.nan_to_num(pump), 0, None)   # free turbine capacity
    rows = []
    for k in np.unique(key[winter]):
        sel = winter & (key == k)
        target = s.twh_per_winter * 1e6 * sel.sum() / _full_count("winter", int(k))   # prorated if partial
        if s.dispersion == "price":
            p, unplaced = price_fill(target, weights[sel], headroom[sel])
        else:
            p, unplaced = water_fill(target, weights[sel], headroom[sel])
        H[sel] += p
        rows.append({"season": f"{k}/{str(k + 1)[2:]}", "kind": "winter", "target_twh": target / 1e6,
                     "placed_twh": p.sum() * 0.25 / 1e6, "unplaced_twh": unplaced / 1e6})
    if s.summer_shift > 0:
        for k in np.unique(key[summer]):
            ssel = summer & (key == k)
            take = s.summer_shift * s.twh_per_winter * 1e6 * ssel.sum() / _full_count("summer", int(k))
            cut, _ = water_fill(take, np.ones(ssel.sum()), np.inf)
            cut = np.minimum(cut, res[ssel])                # cannot go below today's reservoir output
            H[ssel] -= cut
            rows.append({"season": f"{k}", "kind": "summer", "target_twh": -take / 1e6,
                         "placed_twh": -cut.sum() * 0.25 / 1e6, "unplaced_twh": (take - cut.sum() * 0.25) / 1e6})
    return pd.Series(H, index=idx, name="H"), pd.DataFrame(rows)


# ---------------------------------------------------------------------------- network changes
def _ch_borders(yd) -> dict[str, tuple[int, bool]]:
    """neighbour -> (border column, True if the border is stored as CH -> neighbour)."""
    ch = yd.nodes.index("CH")
    out = {}
    for k, (i, j) in enumerate(yd.border_ij):
        if ch in (i, j):
            other = yd.nodes[j if i == ch else i]
            if other in config.SWISS_NEIGHBOURS:
                out[other] = (k, i == ch)
    return out


def redispatch(gen: np.ndarray, delta: np.ndarray, mode: str, mcat: np.ndarray | None = None) -> np.ndarray:
    """Change a zone's generation (t,C) so that it falls by `delta` MW (negative: rises). Returns new gen."""
    g = gen.copy()
    ok = ~np.isnan(g[:, 0])
    g = np.nan_to_num(g)
    down = np.where(ok, np.clip(delta, 0, None), 0)
    up = np.where(ok, np.clip(-delta, 0, None), 0)
    if mode == "merit":
        rem = down.copy()
        for cat in REDISPATCH_ORDER:
            c = CAT_IDX[cat]
            x = np.minimum(rem, g[:, c])
            g[:, c] -= x
            rem -= x
        tot = g.sum(axis=1)                                  # anything left: pro rata over what still runs
        g -= np.where(tot > 0, np.minimum(rem, tot) / np.where(tot > 0, tot, 1), 0)[:, None] * g
        if mcat is not None:                                 # rises go to the marginal technology
            has = mcat >= 0
            rows = np.where(has & (up > 0))[0]
            g[rows, mcat[rows]] += up[rows]
            up = np.where(has, 0, up)
    else:
        tot = g.sum(axis=1)
        g -= np.where(tot > 0, np.minimum(down, tot) / np.where(tot > 0, tot, 1), 0)[:, None] * g
    tot = g.sum(axis=1)                                      # remaining rises: pro rata
    g += np.where(tot > 0, up / np.where(tot > 0, tot, 1), 0)[:, None] * g
    g = np.clip(g, 0, None)
    g[~ok] = np.nan
    return g.astype(np.float32)


def apply_to_network(yd, H: np.ndarray, s: Settings, mcats: dict[str, np.ndarray] | None = None) -> pd.DataFrame:
    """Modify YearData in place: Swiss generation, Swiss border flows, neighbours' generation.
    Returns the changes per quarter-hour (MW)."""
    ch = yd.nodes.index("CH")
    borders = _ch_borders(yd)
    nbs = list(borders)
    n = len(yd.index)
    gch = yd.gen[:, ch, :].astype(float)
    ch_ok = ~np.isnan(gch[:, 0])
    h = np.where(ch_ok, np.nan_to_num(H), 0.0)
    imp = {nb: np.clip(yd.net[:, k] * (-1 if out else 1), 0, None).astype(float) for nb, (k, out) in borders.items()}
    exp = {nb: np.clip(yd.net[:, k] * (1 if out else -1), 0, None).astype(float) for nb, (k, out) in borders.items()}
    I = sum(imp.values()) if nbs else np.zeros(n)
    E = sum(exp.values()) if nbs else np.zeros(n)
    tot_i, tot_e = max(I.sum(), 1.0), max(E.sum(), 1.0)
    long_i = {nb: imp[nb].sum() / tot_i for nb in nbs}
    long_e = {nb: exp[nb].sum() / tot_e for nb in nbs}

    add, cut = np.clip(h, 0, None), np.clip(-h, 0, None)
    res_i = CAT_IDX["hydro_reservoir"]
    cut = np.minimum(cut, np.nan_to_num(gch[:, res_i]))
    gch[:, res_i] += add - cut
    displaced = np.zeros(n)
    left = add.copy()
    if s.replace == "domestic_first":
        for cat in DISPLACEABLE_CH:
            c = CAT_IDX[cat]
            x = np.minimum(left, np.nan_to_num(gch[:, c]))
            gch[:, c] -= x
            displaced += x
            left -= x
    r_imp = np.minimum(left, I)          # imports avoided
    x_exp = left - r_imp                 # surplus exported
    r_exp = np.minimum(cut, E)           # summer: fewer exports first
    a_imp = cut - r_exp                  # then more imports
    yd.gen[:, ch, :] = gch.astype(np.float32)

    changes = pd.DataFrame(index=yd.index)
    changes["H"] = add - cut
    changes["displaced_ch"] = displaced
    for nb in nbs:
        k, out = borders[nb]
        si = np.where(I > 1e-9, imp[nb] / np.where(I > 1e-9, I, 1), long_i[nb])
        se = np.where(E > 1e-9, exp[nb] / np.where(E > 1e-9, E, 1), long_e[nb])
        new_i = np.clip(imp[nb] - r_imp * si + a_imp * si, 0, None)
        new_e = np.clip(exp[nb] + x_exp * se - r_exp * se, 0, None)
        yd.net[:, k] = ((new_e - new_i) if out else (new_i - new_e)).astype(np.float32)
        changes[f"dI__{nb}"] = new_i - imp[nb]
        changes[f"dE__{nb}"] = new_e - exp[nb]
        # The neighbour balances the change with its own generation (its demand stays unchanged).
        j = yd.nodes.index(nb)
        if j < yd.n_data:
            delta = (imp[nb] - new_i) + (new_e - exp[nb])     # > 0: neighbour produces less
            before = yd.gen[:, j, :].astype(float)
            yd.gen[:, j, :] = redispatch(before, delta, s.redispatch, (mcats or {}).get(nb))
            changes[f"dG__{nb}"] = np.nan_to_num(yd.gen[:, j, :].astype(float)).sum(1) - np.nan_to_num(before).sum(1)
    return changes


# ---------------------------------------------------------------------------- driver
def scenario_dir(data_dir: Path, s: Settings) -> Path:
    # Content hash of the factor table (not its file date), so that the same folder name results on every
    # machine and in every GitHub workflow job.
    stamp = hashlib.sha1(config.FACTOR_FILE.read_bytes()).hexdigest()[:8] if config.FACTOR_FILE.exists() else "0"
    return Path(data_dir) / "scenarios" / f"{s.key()}_{stamp}"


# Variants precomputed for the web version (the static page cannot run the tracing itself).
# 0.5, then steps of 0.1 from 1 to 2, then 2.5 and 3 TWh per winter (written out, so the values are exact decimals
# and match the folder names of variants computed earlier).
WEB_TWH = (0.5, 1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7, 1.8, 1.9, 2.0, 2.5, 3.0)
WEB_DISPERSION = ("flat", "net_imports", "import_co2", "price")
WEB_REPLACE = ("imports", "domestic_first")
WEB_REDISPATCH = ("merit", "average")


# With reserve power plants: hydro 0 (nothing to spread, so one dispersion), 1 or 2 TWh.
WEB_RES_TWH = (0.0, 1.0, 2.0)
WEB_RES_FIXED = (0.25, 0.5, 1.0)


def web_grid(data_dir: Path | None = None) -> list[Settings]:
    """Variants for the web page. Reserve plants on "missing market clearing" are included only if that ever
    happened in the data (data_dir given); otherwise they change nothing and the page shows the variant without."""
    out = [Settings(twh_per_winter=w, dispersion=d, replace=r, redispatch=x)
           for w in WEB_TWH for d in WEB_DISPERSION for r in WEB_REPLACE for x in WEB_REDISPATCH]
    modes = [("fixed", t) for t in WEB_RES_FIXED]
    if data_dir is not None and clearing_hits(data_dir) > 0:
        modes.append(("clearing", 0.0))
    for w in WEB_RES_TWH:
        for d in (("flat",) if w == 0 else WEB_DISPERSION):
            for r in WEB_REPLACE:
                for x in WEB_REDISPATCH:
                    for m, t in modes:
                        out.append(Settings(twh_per_winter=w, dispersion=d, replace=r, redispatch=x,
                                            reserve=m, reserve_twh=t))
    return out


def run(data_dir: Path, years: list[int], s: Settings, use_swissgrid: bool = True,
        progress: Callable[[float, str], None] | None = None) -> Path:
    """Dispatch over the whole period (from baseline results), then re-trace each year with the changes."""
    from . import analysis
    from .pipeline import compute_year

    if progress:
        progress(0.0, "baseline")
    base = analysis.load(data_dir, years)
    if progress:
        progress(0.02, "dispatch")
    need_prices = s.dispersion == "price" or s.reserve != "off"
    prices = load_prices(data_dir, base.index) if need_prices else None
    H, summary = dispatch(base, s, prices)
    out = scenario_dir(data_dir, s)
    (out / "results").mkdir(parents=True, exist_ok=True)
    if s.reserve != "off":
        # On the network the reserve output acts like further Swiss production (traced in the reservoir slot);
        # its own emissions are added per fuel in the export (see web_export).
        R = reserve_dispatch(base, s, prices)
        save_parquet(R.to_frame(), out / "reserve.parquet")
        H = H + R
    save_parquet(summary, out / "dispatch_summary.parquet")
    (out / "settings.json").write_text(json.dumps(asdict(s), indent=1))
    for n, y in enumerate(years):
        compute_year(data_dir, y, use_swissgrid=use_swissgrid, scenario=s, H=H, out_dir=out / "results",
                     progress=(lambda f, n=n, y=y: progress(0.03 + 0.97 * (n + f) / len(years), str(y)))
                     if progress else None)
    return out


def avoided_abroad(changes: pd.DataFrame, derived: pd.DataFrame, sset: str) -> pd.DataFrame:
    """Statistical cross-check: emissions avoided abroad if each MWh of re-dispatch has the neighbour's
    statistical (or merit-order) marginal factor (MW x g/kWh)."""
    out = pd.DataFrame(index=changes.index)
    for kind in ("merit", "stat"):
        em = np.zeros(len(changes))
        for nb in config.SWISS_NEIGHBOURS:
            col = f"nb_{kind}__{nb}__{sset}"
            if f"dI__{nb}" in changes and col in derived:
                displaced_abroad = -changes[f"dI__{nb}"] + changes[f"dE__{nb}"]
                em += displaced_abroad.to_numpy() * derived[col].reindex(changes.index).to_numpy()
        out[kind] = em
    return out
