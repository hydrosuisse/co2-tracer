"""Synthetic data in the same cache format as the ENTSO-E fetcher, to try the app without a token.

The numbers are invented (plausible shapes only). Never use them for conclusions.
    python -m tracer.demo            -> writes data_demo/raw and runs the tracing for 2024-2025
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

ZONES = {  # zone: (native resolution, typical load GW)
    "CH": ("60min", 7.0), "DE": ("15min", 58), "FR": ("15min", 52), "AT": ("15min", 7.5),
    "IT": ("60min", 33), "PL": ("15min", 19), "CZ": ("15min", 7.5), "NL": ("15min", 13),
    "BE": ("15min", 9.5), "SI": ("60min", 1.6), "ES": ("60min", 28),
}


def _profiles(idx: pd.DatetimeIndex, rng):
    doy = idx.dayofyear.to_numpy()
    hour = (idx.hour + idx.minute / 60).to_numpy()
    winter = np.cos(2 * np.pi * (doy - 15) / 365)                      # +1 mid-Jan, -1 mid-Jul
    day = np.clip(np.sin(np.pi * (hour - 6) / 12), 0, None)            # daylight shape
    diurnal = 0.15 * np.sin(np.pi * (hour - 6) / 12) + 0.05 * np.sin(np.pi * (hour - 15) / 6)
    wind = np.convolve(rng.gamma(1.5, 1, len(idx) + 400), np.ones(400) / 400, "valid")[: len(idx)]
    return winter, day, diurnal, wind / wind.mean()


def _gen(zone, idx, rng, year):
    w, day, d, wind = _profiles(idx, rng)
    L = ZONES[zone][1] * 1000 * (1 + 0.12 * w + d)
    sun = day * (0.6 - 0.4 * w) * (1.1 if year >= 2025 else 1.0)
    g = {}
    if zone == "CH":
        g["Nuclear"] = np.where((idx.month >= 6) & (idx.month <= 7), 1900, 2950) + 0 * w
        g["Hydro Run-of-river and poundage"] = 1900 - 1100 * w
        g["Hydro Water Reservoir"] = np.clip(1500 + 1800 * w + 2500 * d, 200, None)
        g["Hydro Pumped Storage"] = np.clip(1200 * d, 0, None)
        g["Solar"] = 5000 * sun
        g["Waste"] = 260 + 0 * w
    elif zone == "DE":
        g["Solar"] = 55000 * sun
        g["Wind Onshore"] = 13000 * wind
        g["Wind Offshore"] = 3000 * wind
        g["Biomass"] = 4500 + 0 * w
        g["Hydro Run-of-river and poundage"] = 1500 + 0 * w
        resid = np.clip(L - sum(g.values()), 0, None)
        g["Fossil Brown coal/Lignite"] = np.clip(resid, 3000, 15000)
        r2 = resid - g["Fossil Brown coal/Lignite"]
        g["Fossil Hard coal"] = np.clip(r2 * 0.4, 600, 10000)
        g["Fossil Gas"] = np.clip(r2 * 0.6, 2000, 20000)
    elif zone == "FR":
        g["Nuclear"] = 42000 + 8000 * w
        g["Hydro Run-of-river and poundage"] = 5000 - 1500 * w
        g["Hydro Water Reservoir"] = np.clip(2500 + 2000 * d + 1000 * w, 500, None)
        g["Wind Onshore"] = 7000 * wind
        g["Solar"] = 16000 * sun
        g["Fossil Gas"] = np.clip(L - sum(g.values()), 800, 9000)
    elif zone == "IT":
        g["Solar"] = 25000 * sun
        g["Hydro Run-of-river and poundage"] = 4000 - 1000 * w
        g["Hydro Water Reservoir"] = 2000 + 1500 * d
        g["Wind Onshore"] = 3500 * wind
        g["Geothermal"] = 650 + 0 * w
        g["Fossil Gas"] = np.clip(L - 4000 - sum(g.values()), 6000, 30000)
        g["Fossil Hard coal"] = 600 + 300 * w
    elif zone == "AT":
        g["Hydro Run-of-river and poundage"] = 3500 - 1500 * w
        g["Hydro Pumped Storage"] = np.clip(2000 * d, 0, None)
        g["Wind Onshore"] = 2000 * wind
        g["Solar"] = 5000 * sun
        g["Fossil Gas"] = np.clip(L - sum(g.values()), 400, 4000)
    elif zone in ("PL", "CZ"):
        g["Fossil Hard coal" if zone == "PL" else "Nuclear"] = 0.45 * L
        g["Fossil Brown coal/Lignite"] = 0.35 * L
        g["Wind Onshore"] = 0.12 * L * wind
        g["Solar"] = 0.25 * L * sun
    else:  # NL, BE, SI, ES
        g["Fossil Gas"] = 0.35 * L
        g["Nuclear"] = 0.3 * L
        g["Wind Onshore"] = 0.2 * L * wind
        g["Solar"] = 0.3 * L * sun
    g = {k: np.clip(np.asarray(v, float) * rng.normal(1, 0.02, len(idx)), 0, None) for k, v in g.items()}
    return pd.DataFrame(g, index=idx), L


def write_demo(data_dir: Path, years=(2024, 2025), seed=7):
    rng = np.random.default_rng(seed)
    raw = Path(data_dir) / "raw"
    (raw / "gen").mkdir(parents=True, exist_ok=True)
    (raw / "flow").mkdir(parents=True, exist_ok=True)
    for y in years:
        idx = pd.date_range(f"{y}-01-01", f"{y + 1}-01-01", freq="15min", tz="UTC", inclusive="left")
        bal = {}
        for z, (res, _) in ZONES.items():
            df, L = _gen(z, idx, rng, y)
            bal[z] = df.sum(axis=1).to_numpy() - L
            df.resample(res).mean().to_parquet(raw / "gen" / f"{z}_{y}.parquet")
        w = _profiles(idx, rng)[0]

        def put(a, b, net, res="60min"):  # net a->b, written as two gross directions
            s = pd.Series(net, index=idx)
            pd.DataFrame({"mw": s.clip(lower=0)}).resample(res).mean().to_parquet(raw / "flow" / f"{a}_{b}_{y}.parquet")
            pd.DataFrame({"mw": (-s).clip(lower=0)}).resample(res).mean().to_parquet(raw / "flow" / f"{b}_{a}_{y}.parquet")

        ch_to_it = 2500 + 800 * rng.standard_normal(len(idx)).cumsum().clip(-2, 2) / 3
        need = -bal["CH"] + ch_to_it                    # what CH must import from the north
        put("CH", "IT", ch_to_it, "15min")
        put("DE", "CH", 0.55 * need + 400, "15min")
        put("FR", "CH", 0.35 * need - 200, "15min")
        put("AT", "CH", 0.10 * need - 200, "15min")
        put("FR", "IT", 2800 + 500 * w)
        put("AT", "IT", 300 + 0 * w)
        put("SI", "IT", 600 + 0 * w)
        put("FR", "DE", 1500 + 1500 * w)
        put("FR", "BE", 1200 + 800 * w)
        put("FR", "ES", 1000 + 0 * w)
        put("DE", "AT", 2500 + 500 * w)
        put("DE", "NL", 1000 + 1500 * rng.standard_normal(len(idx)).clip(-1.5, 1.5))
        put("PL", "DE", 400 + 300 * w)
        put("CZ", "DE", 800 + 400 * w)
        put("CZ", "AT", 600 + 0 * w)
        put("AT", "SI", 300 + 0 * w)
        put("NL", "BE", 800 + 0 * w)
        # synthetic Swiss day-ahead price: higher when Switzerland needs imports, plus a daily shape
        (raw / "price").mkdir(parents=True, exist_ok=True)
        hour = idx.tz_convert("Europe/Zurich").hour.to_numpy()
        price = 70 + 0.008 * need + 15 * np.isin(hour, (8, 9, 10, 18, 19, 20)) + 5 * rng.standard_normal(len(idx))
        pd.DataFrame({"eur_mwh": price}, index=idx).resample("60min").mean().to_parquet(raw / "price" / f"CH_{y}.parquet")
    return raw


if __name__ == "__main__":
    import logging

    from .pipeline import compute_year

    logging.basicConfig(level=logging.INFO)
    d = Path("data_demo")
    write_demo(d)
    for y in (2024, 2025):
        compute_year(d, y)
