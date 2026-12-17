"""Turn the raw ENTSO-E cache into aligned 15-minute arrays for one year."""
from __future__ import annotations

import logging
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd

from . import config

log = logging.getLogger(__name__)
CAT_IDX = {c: i for i, c in enumerate(config.CATEGORIES)}


@dataclass
class YearData:
    year: int
    index: pd.DatetimeIndex                 # 15-min interval starts, UTC
    nodes: list[str]                        # data zones first, then boundary zones
    n_data: int                             # nodes[:n_data] have generation data
    gen: np.ndarray                         # (T, N, C) float32 MW; NaN rows = zone missing at t
    border_ij: np.ndarray                   # (B, 2) node indices (i, j) of each border
    net: np.ndarray                         # (T, B) float32 net MW i -> j (negative = j -> i)
    ch_flow_filled: np.ndarray              # (T,) bool: a Swiss border value was missing and set to 0
    notes: list[str] = field(default_factory=list)


def _to_grid(df: pd.DataFrame, grid: pd.DatetimeIndex) -> pd.DataFrame:
    """Native resolution (15/30/60 min, MW averages) -> 15-min grid, short gaps interpolated."""
    df = df[~df.index.duplicated(keep="first")].sort_index()
    if len(df) < 2:
        return df.reindex(grid)
    step = pd.Series(df.index).diff().median()
    k = max(int(round(step / pd.Timedelta("15min"))), 1)
    df = df.reindex(grid)
    if k > 1:  # an hourly/half-hourly value holds for each quarter hour of its own interval
        df = df.ffill(limit=k - 1)
    return df.interpolate(limit=config.MAX_FILL_STEPS, limit_area="inside")


def year_grid(year: int, raw: Path) -> pd.DatetimeIndex:
    start = pd.Timestamp(f"{year}-01-01", tz="UTC")
    end = pd.Timestamp(f"{year + 1}-01-01", tz="UTC")
    # A running year ends where CH data ends.
    p = raw / "gen" / f"CH_{year}.parquet"
    if p.exists():
        last = pd.read_parquet(p).index.max()
        end = min(end, (last + pd.Timedelta("1h")).floor("15min"))
    return pd.date_range(start, end, freq=config.FREQ, inclusive="left")


def load_year(data_dir: Path, year: int, swissgrid: pd.DataFrame | None = None,
              ch_gap: str = "residual") -> YearData:
    raw = Path(data_dir) / "raw"
    grid = year_grid(year, raw)
    T, C = len(grid), len(config.CATEGORIES)
    notes: list[str] = []

    data_zones = [z for z in config.GEN_ZONES if (raw / "gen" / f"{z}_{year}.parquet").exists()]
    if "CH" not in data_zones:
        raise FileNotFoundError(f"No Swiss generation data for {year} yet (fetch it first).")
    flow_only = sorted({z for b in config.BORDERS for z in b} - set(data_zones))
    nodes = data_zones + flow_only
    nidx = {z: i for i, z in enumerate(nodes)}
    N = len(nodes)

    gen = np.full((T, N, C), np.nan, dtype=np.float32)
    for z in data_zones:
        df = pd.read_parquet(raw / "gen" / f"{z}_{year}.parquet")
        df = _to_grid(df.clip(lower=0), grid)
        present = df.notna().any(axis=1).to_numpy()
        block = np.zeros((T, C), dtype=np.float32)
        for col in df.columns:
            cat = config.PSR_TO_CAT.get(str(col), "other")
            block[:, CAT_IDX[cat]] += df[col].fillna(0).to_numpy(dtype=np.float32)
        block[~present] = np.nan
        gen[:, nidx[z], :] = block
        miss = 1 - present.mean()
        if miss > 0.01:
            notes.append(f"{z}: generation missing in {miss:.1%} of intervals")

    bij = [(nidx[a], nidx[b]) for a, b in config.BORDERS if a in nidx and b in nidx]
    bpos = {ij: k for k, ij in enumerate(bij)}
    gross = np.zeros((T, len(bij), 2), dtype=np.float32)   # [:, k, 0] = i->j, [:, k, 1] = j->i
    ch_filled = np.zeros(T, dtype=bool)
    for a, b in config.BORDERS:
        if a not in nidx or b not in nidx:
            continue
        k = bpos[(nidx[a], nidx[b])]
        for d_, (s, d) in enumerate(((a, b), (b, a))):
            p = raw / "flow" / f"{s}_{d}_{year}.parquet"
            if not p.exists():
                if "CH" in (s, d):
                    ch_filled[:] = True
                continue
            ser = _to_grid(pd.read_parquet(p), grid)["mw"].clip(lower=0)
            if "CH" in (s, d):
                ch_filled |= ser.isna().to_numpy()
            gross[:, k, d_] = ser.fillna(0).to_numpy(dtype=np.float32)

    if swissgrid is not None:
        sg = swissgrid.reindex(grid)
        have = sg.notna().all(axis=1).to_numpy()
        if have.any():
            ch = nidx["CH"]
            for nb in config.SWISS_NEIGHBOURS:
                j = nidx.get(nb)
                if j is None:
                    continue
                a_, b_ = sorted([ch, j])
                k = bpos.get((a_, b_)) if (a_, b_) in bpos else bpos.get((b_, a_))
                if k is None:
                    continue
                out_ = sg.loc[have, f"CH->{nb}"].to_numpy(dtype=np.float32)
                in_ = sg.loc[have, f"{nb}->CH"].to_numpy(dtype=np.float32)
                if bij[k][0] == ch:
                    gross[have, k, 0], gross[have, k, 1] = out_, in_
                else:
                    gross[have, k, 0], gross[have, k, 1] = in_, out_
            ch_filled[have] = False
            ch_ = nidx["CH"]
            unk = config.CATEGORIES.index("unknown")
            tot = np.nansum(gen[:, ch_, :], axis=1)
            sgp = sg["prod_mw"].to_numpy(dtype=np.float64)
            ok = have & (tot > 0) & ~np.isnan(gen[:, ch_, 0])
            if ch_gap == "scale":
                f = np.clip(sgp / np.where(tot > 0, tot, 1), 0.5, 2.0)
                gen[ok, ch_, :] *= f[ok, None].astype(np.float32)
            else:
                # Swiss production that ENTSO-E does not report (thermal: waste incineration, gas CHP,
                # biomass; plus small hydro and PV) is added as "unknown" and gets Electricity Maps' Swiss
                # factor for exactly this residual. Where ENTSO-E reports more than Swissgrid, scale down.
                gap = np.where(ok, sgp - tot, 0.0)
                up = gap > 0
                gen[up, ch_, unk] = np.nan_to_num(gen[up, ch_, unk]) + gap[up].astype(np.float32)
                down = ok & (gap < 0)
                f = np.clip(sgp / np.where(tot > 0, tot, 1), 0.5, 1.0)
                gen[down, ch_, :] *= f[down, None].astype(np.float32)
                step_h = (grid[1] - grid[0]).total_seconds() / 3600 if len(grid) > 1 else 0.25
                notes.append(f"Swiss production not in ENTSO-E added from Swissgrid: {gap[up].sum() * step_h / 1e6:.2f} TWh "
                             f"({gap[up].sum() / max(np.nansum(sgp[ok]), 1):.1%} of production)")
            notes.append(f"Swissgrid 15-min metering used for {have.mean():.0%} of intervals")

    if ch_filled.mean() > 0.01:
        notes.append(f"Swiss border flows missing (set to 0) in {ch_filled.mean():.1%} of intervals")
    net = gross[:, :, 0] - gross[:, :, 1]
    return YearData(year, grid, nodes, len(data_zones), gen, np.array(bij, dtype=np.int32).reshape(-1, 2),
                    net, ch_filled, notes)
