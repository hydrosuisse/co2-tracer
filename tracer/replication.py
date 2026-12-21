"""Replication package: raw data of one month + an R script that recomputes every step in base R.

    python -m tracer.pipeline replication --year 2025 --month 1 --out co2_reproduction_2025-01.zip

The zip contains
    reproduction.R           step-by-step R script (dplyr, tidyr, zoo, ggplot2; English comments)
    README.md               what is in the package and how to run it
    daten/*.rds             raw ENTSO-E data of the month (plus the days needed before and after it),
                            Swissgrid values if they were used, settings and emission factors, and the
                            results of the Python pipeline and of the dashboard for comparison.

Times are stored as seconds since 1970-01-01 UTC (column `utc_s`), so that R needs no extra package.
"""
from __future__ import annotations

import shutil
import tempfile
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

from . import analysis as A
from . import config, swissgrid
from .prepare import load_year

ROOT = Path(__file__).resolve().parent.parent
R_DIR = ROOT / "replication"


def _secs(idx: pd.DatetimeIndex) -> np.ndarray:
    idx = pd.DatetimeIndex(idx).tz_convert("UTC")
    return ((idx - pd.Timestamp("1970-01-01", tz="UTC")) // pd.Timedelta("1s")).to_numpy(dtype=np.float64)


def _k(df: pd.DataFrame) -> int:
    """Resolution step of a raw file in quarter-hours, computed exactly as tracer.prepare._to_grid does."""
    df = df[~df.index.duplicated(keep="first")].sort_index()
    if len(df) < 2:
        return 1
    step = pd.Series(df.index).diff().median()
    return max(int(round(step / pd.Timedelta("15min"))), 1)


def default_month(data_dir: Path) -> tuple[int, int]:
    """January of the latest year whose results cover the whole January."""
    years = A.available_years(data_dir)
    for y in sorted(years, reverse=True):
        r = pd.read_parquet(Path(data_dir) / "results" / f"ch_{y}.parquet", columns=["D"])
        jan = r[r.index.tz_convert("Europe/Zurich").month == 1]
        if len(jan) > 96 * 30:
            return y, 1
    return years[-1], 1


def build(data_dir: Path, out_zip: Path, year: int | None = None, month: int | None = None,
          use_swissgrid: bool = True) -> Path:
    import pyreadr

    data_dir = Path(data_dir)
    if year is None or month is None:
        year, month = default_month(data_dir)
    raw = data_dir / "raw"
    # The month in Swiss local time, as shown in the dashboard, on the 15-minute UTC grid.
    m0 = pd.Timestamp(year=year, month=month, day=1, tz="Europe/Zurich").tz_convert("UTC")
    m1 = (pd.Timestamp(year=year, month=month, day=1, tz="Europe/Zurich") + pd.offsets.MonthBegin(1)).tz_convert("UTC")
    y0, y1 = pd.Timestamp(f"{year}-01-01", tz="UTC"), pd.Timestamp(f"{year + 1}-01-01", tz="UTC")
    m0, m1 = max(m0, y0), min(m1, y1)
    # Raw window: 29 days before (28-day rolling maximum of the merit-order view) and 3 days after.
    w0, w1 = max(y0, m0 - pd.Timedelta(days=29)), min(y1, m1 + pd.Timedelta(days=3))

    sg = swissgrid.load_all(data_dir / "swissgrid") if use_swissgrid else None
    yd = load_year(data_dir, year, sg)
    grid = yd.index
    nodes, n_data = yd.nodes, yd.n_data
    tmp = Path(tempfile.mkdtemp())
    dd = tmp / "daten"
    dd.mkdir()

    def save(name: str, df: pd.DataFrame) -> None:
        pyreadr.write_rds(str(dd / f"{name}.rds"), df.reset_index(drop=True), compress="gzip")

    # ---- raw ENTSO-E data in the window, long format, and the resolution step of every file
    gen_rows, res_rows = [], []
    for z in nodes[:n_data]:
        df = pd.read_parquet(raw / "gen" / f"{z}_{year}.parquet")
        res_rows.append({"kind": "gen", "zone": z, "src": "", "dst": "", "k": _k(df)})
        w = df[(df.index >= w0 - pd.Timedelta("1h")) & (df.index < w1)]
        long = w.reset_index().melt(id_vars=w.index.name or "index", var_name="psr", value_name="mw")
        long = long.rename(columns={w.index.name or "index": "t"})
        long["order"] = np.arange(len(long))
        gen_rows.append(pd.DataFrame({"zone": z, "psr": long["psr"].astype(str), "utc_s": _secs(pd.DatetimeIndex(long["t"])),
                                      "mw": long["mw"].astype(float)}))
    flow_rows = []
    for a, b in config.BORDERS:
        if a not in nodes or b not in nodes:
            continue
        for s_, d_ in ((a, b), (b, a)):
            p = raw / "flow" / f"{s_}_{d_}_{year}.parquet"
            if not p.exists():
                res_rows.append({"kind": "flow", "zone": "", "src": s_, "dst": d_, "k": -1})   # file missing
                continue
            df = pd.read_parquet(p)
            res_rows.append({"kind": "flow", "zone": "", "src": s_, "dst": d_, "k": _k(df)})
            w = df[(df.index >= w0 - pd.Timedelta("1h")) & (df.index < w1)]
            flow_rows.append(pd.DataFrame({"src": s_, "dst": d_, "utc_s": _secs(w.index), "mw": w["mw"].astype(float)}))
    save("roh_erzeugung", pd.concat(gen_rows, ignore_index=True))
    save("roh_fluesse", pd.concat(flow_rows, ignore_index=True) if flow_rows else
         pd.DataFrame(columns=["src", "dst", "utc_s", "mw"]))
    save("aufloesung", pd.DataFrame(res_rows))

    # ---- Swissgrid (only if the pipeline used it)
    if sg is not None and len(sg):
        s = sg[(sg.index >= w0) & (sg.index < w1)]
        save("swissgrid", pd.DataFrame({"utc_s": _secs(s.index), **{c: s[c].astype(float).to_numpy() for c in s.columns}}))

    # ---- settings
    save("einstellungen", pd.DataFrame({
        "name": ["year", "month", "window_start_s", "window_end_s", "month_start_s", "month_end_s", "max_fill_steps",
                 "marginal_min_mw", "marginal_min_share", "uses_swissgrid"],
        "value": [year, month, _secs(pd.DatetimeIndex([w0]))[0], _secs(pd.DatetimeIndex([w1]))[0],
                  _secs(pd.DatetimeIndex([m0]))[0], _secs(pd.DatetimeIndex([m1]))[0], config.MAX_FILL_STEPS,
                  config.MARGINAL_MIN_MW, config.MARGINAL_MIN_SHARE, float(sg is not None and len(sg) > 0)]}))
    save("knoten", pd.DataFrame({"zone": nodes, "has_data": [i < n_data for i in range(len(nodes))]}))
    save("grenzen", pd.DataFrame({"a": [nodes[i] for i, _ in yd.border_ij], "b": [nodes[j] for _, j in yd.border_ij]}))
    save("kategorien", pd.DataFrame({"cat": config.CATEGORIES, "mode": [config.CAT_TO_MODE[c] for c in config.CATEGORIES],
                                     "storage": [config.CAT_TO_MODE[c] in config.STORAGE_MODES for c in config.CATEGORIES]}))
    save("psr_kategorie", pd.DataFrame({"psr": list(config.PSR_TO_CAT), "cat": list(config.PSR_TO_CAT.values())}))
    save("merit_order", pd.DataFrame({"cat": config.MERIT_FALLBACK + config.MERIT_ORDER,
                                      "rank": range(len(config.MERIT_FALLBACK + config.MERIT_ORDER))}))
    save("emissionsfaktoren", config.factor_table()[["country", "mode", "set", "value"]])
    save("nachbarn", pd.DataFrame({"zone": config.SWISS_NEIGHBOURS}))
    save("herkunftsgruppen", pd.DataFrame({"group": config.ORIGIN_GROUPS}))

    # ---- storage factors: computed over the whole year, given here as input
    sfp = data_dir / "results" / f"storage_factors_{year}.parquet"
    pip_sf = pd.read_parquet(sfp)[["zone", "set", "value"]] if sfp.exists() else pd.DataFrame(columns=["zone", "set", "value"])
    years = A.available_years(data_dir)
    fac = A.Factors(A.default_factor_table())
    d_all, _, dash_sf = A.derive(A.load(data_dir, years), fac)
    save("speicherfaktoren_pipeline", pip_sf)
    save("speicherfaktor_ch_dashboard", dash_sf[["set", "year", "value"]] if not dash_sf.empty else
         pd.DataFrame(columns=["set", "year", "value"]))

    # ---- reference results for the month
    sel = (grid >= m0) & (grid < m1)
    g = yd.gen[sel]
    T_, N, C = g.shape
    gl = pd.DataFrame(g.reshape(T_ * N, C), columns=config.CATEGORIES)
    gl.insert(0, "zone", np.tile(nodes, T_))
    gl.insert(0, "utc_s", np.repeat(_secs(grid[sel]), N))
    save("ref_aufbereitet_erzeugung", gl[gl["zone"].isin(nodes[:n_data])])
    nt = pd.DataFrame(yd.net[sel], columns=[f"{nodes[i]}>{nodes[j]}" for i, j in yd.border_ij])
    nt.insert(0, "utc_s", _secs(grid[sel]))
    save("ref_aufbereitet_netto", nt)
    ch = pd.read_parquet(data_dir / "results" / f"ch_{year}.parquet")
    ch = ch[(ch.index >= m0) & (ch.index < m1)]
    keep = ["T", "D", "E", "I"] + [c for c in ch if c.startswith(("cons__", "prod__", "imp__", "exp__", "mcat__",
                                                                   "nbpool__"))]
    rc = ch[keep].astype(float)
    rc.insert(0, "utc_s", _secs(ch.index))
    save("ref_pipeline_viertelstunde", rc)
    dm = d_all[(d_all.index >= m0) & (d_all.index < m1)]
    q = A.add_ratios(dm[[c for c in dm if not c.startswith("nb_")]])
    cols = [f"{k}__{s}" for k in ("em_cons", "em_prod", "em_marg", "int_cons", "int_prod", "int_marg")
            for s in A.SETS] + ["prod"]
    rq = q[cols].astype(float)
    rq.insert(0, "utc_s", _secs(dm.index))
    save("ref_dashboard_viertelstunde", rq)
    tot = A.aggregate(dm, None).iloc[0]
    save("ref_dashboard_monat", pd.DataFrame({"name": [f"int_{k}__{s}" for k in ("cons", "prod", "marg") for s in A.SETS],
                                              "value": [float(tot[f"int_{k}__{s}"]) for k in ("cons", "prod", "marg")
                                                        for s in A.SETS]}))

    for f in ("reproduction.R", "README.md"):
        shutil.copy2(R_DIR / f, tmp / f)
    out_zip = Path(out_zip)
    out_zip.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED) as z:
        for p in sorted(tmp.rglob("*")):
            if p.is_file():
                z.write(p, p.relative_to(tmp).as_posix())
    shutil.rmtree(tmp, ignore_errors=True)
    return out_zip
