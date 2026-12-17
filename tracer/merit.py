"""Merit-order proxy for the marginal technology of a zone in each 15-minute interval.

Idea (as in the UNIGE/Empa work on Swiss imports): an extra kWh imported by Switzerland is
supplied by the plant at the top of the exporting country's merit order, not by the average mix.
We do not observe bids, so the marginal technology is approximated as the most expensive
fossil technology (config.MERIT_ORDER) that is clearly running: above MARGINAL_MIN_MW and
above MARGINAL_MIN_SHARE of its own 28-day maximum. If no fossil technology qualifies, flexible
hydro and then nuclear are used (config.MERIT_FALLBACK); if nothing qualifies, -1 is returned and
the dashboard falls back to the zone's average production intensity.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import config
from .prepare import CAT_IDX


def marginal_category(gen_zone: np.ndarray, index: pd.DatetimeIndex) -> np.ndarray:
    """gen_zone (T,C) MW with NaN rows for missing intervals -> (T,) int8 category index or -1."""
    T = gen_zone.shape[0]
    out = np.full(T, -1, dtype=np.int8)
    missing = np.isnan(gen_zone[:, 0])
    g = np.nan_to_num(gen_zone, nan=0.0)
    window = 28 * 96
    for cat in config.MERIT_FALLBACK + config.MERIT_ORDER:  # later assignments override earlier
        c = CAT_IDX[cat]
        series = pd.Series(g[:, c], index=index)
        if series.max() <= 0:
            continue
        rmax = series.rolling(window, min_periods=96).max().bfill().to_numpy()
        running = (g[:, c] >= config.MARGINAL_MIN_MW) & (g[:, c] >= config.MARGINAL_MIN_SHARE * rmax)
        out[running] = c
    out[missing] = -1
    return out
