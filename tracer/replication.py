"""Replication package: raw data of one month + an R script that recomputes every step in base R.

    python -m tracer.pipeline replication --year 2025 --month 1 --out co2_reproduction_2025-01.zip

The zip contains
    reproduction.R           step-by-step R script (dplyr, tidyr, zoo, ggplot2; English comments)
    reproduction_scenario.R  the winter-power scenario for one variant (REPRO_SCENARIO), built on reproduction.R
    README.md               what is in the package and how to run it
    data/*.rds              raw ENTSO-E data of the month (plus the days needed before and after it),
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


# The scenario variant recomputed by reproduction_scenario.R: +2 TWh storage hydro, price-guided, replacing imports,
# merit-order re-dispatch abroad, plus reserve power plants with a fixed 0.5 TWh per winter.
def repro_scenario():
    from . import scenario as S
    return S.Settings(twh_per_winter=2.0, dispersion="price", replace="imports", redispatch="merit",
                      reserve="fixed", reserve_twh=0.5)


def default_month(data_dir: Path, today: pd.Timestamp | None = None) -> tuple[int, int]:
    """January of the latest year before the current one whose results cover the whole January (its winter is
    complete and its data no longer change, so the package need not be rebuilt every day); else the latest."""
    years = A.available_years(data_dir)
    this_year = (today or pd.Timestamp.now(tz="Europe/Zurich")).year
    for y in sorted([y for y in years if y < this_year], reverse=True) + sorted(years, reverse=True):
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
    dd = tmp / "data"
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
    save("raw_generation", pd.concat(gen_rows, ignore_index=True))
    save("raw_flows", pd.concat(flow_rows, ignore_index=True) if flow_rows else
         pd.DataFrame(columns=["src", "dst", "utc_s", "mw"]))
    save("time_resolution", pd.DataFrame(res_rows))

    # ---- Swissgrid (only if the pipeline used it)
    if sg is not None and len(sg):
        s = sg[(sg.index >= w0) & (sg.index < w1)]
        save("swissgrid", pd.DataFrame({"utc_s": _secs(s.index), **{c: s[c].astype(float).to_numpy() for c in s.columns}}))

    # ---- settings
    save("settings", pd.DataFrame({
        "name": ["year", "month", "window_start_s", "window_end_s", "month_start_s", "month_end_s", "max_fill_steps",
                 "marginal_min_mw", "marginal_min_share", "uses_swissgrid"],
        "value": [year, month, _secs(pd.DatetimeIndex([w0]))[0], _secs(pd.DatetimeIndex([w1]))[0],
                  _secs(pd.DatetimeIndex([m0]))[0], _secs(pd.DatetimeIndex([m1]))[0], config.MAX_FILL_STEPS,
                  config.MARGINAL_MIN_MW, config.MARGINAL_MIN_SHARE, float(sg is not None and len(sg) > 0)]}))
    save("zones", pd.DataFrame({"zone": nodes, "has_data": [i < n_data for i in range(len(nodes))]}))
    save("borders", pd.DataFrame({"a": [nodes[i] for i, _ in yd.border_ij], "b": [nodes[j] for _, j in yd.border_ij]}))
    save("technologies", pd.DataFrame({"cat": config.CATEGORIES, "mode": [config.CAT_TO_MODE[c] for c in config.CATEGORIES],
                                     "storage": [config.CAT_TO_MODE[c] in config.STORAGE_MODES for c in config.CATEGORIES]}))
    save("production_type_to_technology", pd.DataFrame({"psr": list(config.PSR_TO_CAT), "cat": list(config.PSR_TO_CAT.values())}))
    save("merit_order", pd.DataFrame({"cat": config.MERIT_FALLBACK + config.MERIT_ORDER,
                                      "rank": range(len(config.MERIT_FALLBACK + config.MERIT_ORDER))}))
    save("emission_factors", config.factor_table()[["country", "mode", "set", "value"]])
    save("neighbours", pd.DataFrame({"zone": config.SWISS_NEIGHBOURS}))
    save("origin_groups", pd.DataFrame({"group": config.ORIGIN_GROUPS}))

    # ---- storage factors: computed over the whole year, given here as input
    sfp = data_dir / "results" / f"storage_factors_{year}.parquet"
    pip_sf = pd.read_parquet(sfp)[["zone", "set", "value"]] if sfp.exists() else pd.DataFrame(columns=["zone", "set", "value"])
    years = A.available_years(data_dir)
    fac = A.Factors(A.default_factor_table())
    d_all, _, dash_sf = A.derive(A.load(data_dir, years), fac)
    save("storage_factors_network", pip_sf)
    save("storage_factor_switzerland_app", dash_sf[["set", "year", "value"]] if not dash_sf.empty else
         pd.DataFrame(columns=["set", "year", "value"]))

    # ---- reference results for the month
    sel = (grid >= m0) & (grid < m1)
    g = yd.gen[sel]
    T_, N, C = g.shape
    gl = pd.DataFrame(g.reshape(T_ * N, C), columns=config.CATEGORIES)
    gl.insert(0, "zone", np.tile(nodes, T_))
    gl.insert(0, "utc_s", np.repeat(_secs(grid[sel]), N))
    save("app_prepared_generation", gl[gl["zone"].isin(nodes[:n_data])])
    nt = pd.DataFrame(yd.net[sel], columns=[f"{nodes[i]}>{nodes[j]}" for i, j in yd.border_ij])
    nt.insert(0, "utc_s", _secs(grid[sel]))
    save("app_net_flows", nt)
    ch = pd.read_parquet(data_dir / "results" / f"ch_{year}.parquet")
    ch = ch[(ch.index >= m0) & (ch.index < m1)]
    keep = ["T", "D", "E", "I"] + [c for c in ch if c.startswith(("cons__", "prod__", "imp__", "exp__", "mcat__",
                                                                   "nbpool__"))]
    rc = ch[keep].astype(float)
    rc.insert(0, "utc_s", _secs(ch.index))
    save("app_network_quarter_hours", rc)
    dm = d_all[(d_all.index >= m0) & (d_all.index < m1)]
    q = A.add_ratios(dm[[c for c in dm if not c.startswith("nb_")]])
    cols = [f"{k}__{s}" for k in ("em_cons", "em_prod", "em_marg", "int_cons", "int_prod", "int_marg")
            for s in A.SETS] + ["prod"]
    rq = q[cols].astype(float)
    rq.insert(0, "utc_s", _secs(dm.index))
    save("app_results_quarter_hours", rq)
    tot = A.aggregate(dm, None).iloc[0]
    save("app_results_month", pd.DataFrame({"name": [f"int_{k}__{s}" for k in ("cons", "prod", "marg") for s in A.SETS],
                                              "value": [float(tot[f"int_{k}__{s}"]) for k in ("cons", "prod", "marg")
                                                        for s in A.SETS]}))

    # ---- scenario (one variant) for reproduction_scenario.R
    values = {"month": f"{year}-{month:02d}",
              "base": {k: {s_: float(tot[f"int_{k}__{s_}"]) for s_ in A.SETS} for k in ("cons", "marg")}}
    try:
        values["scenario"] = _scenario_part(data_dir, save, year, month, m0, m1, yd, fac, use_swissgrid)
    except Exception as e:                           # the package still works for the first script
        print("scenario part of the reproduction package skipped:", e)
    (tmp / "values.json").write_text(__import__("json").dumps(values, indent=1))

    for f in ("reproduction.R", "reproduction_scenario.R", "README.md"):
        shutil.copy2(R_DIR / f, tmp / f)
    out_zip = Path(out_zip)
    out_zip.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED) as z:
        for p in sorted(tmp.rglob("*")):
            if p.is_file():
                z.write(p, p.relative_to(tmp).as_posix())
    shutil.rmtree(tmp, ignore_errors=True)
    return out_zip


def _scenario_part(data_dir: Path, save, year: int, month: int, m0, m1, yd, fac, use_swissgrid: bool) -> dict:
    """Run the variant of repro_scenario() for the winter of the month (in a temporary folder, so that nothing of
    the app's own results changes) and save its inputs and results for reproduction_scenario.R."""
    import json
    import os
    from . import scenario as S

    sv = repro_scenario()
    k = year if month >= 10 else year - 1                      # winter key: winter k/k+1
    years = [y for y in (k, k + 1) if (data_dir / "results" / f"ch_{y}.parquet").exists()]
    if month not in S.WINTER_MONTHS or year not in years:
        raise ValueError("the month is not in a winter with results")
    work = Path(tempfile.mkdtemp())
    for sub in ("raw", "results", "swissgrid"):
        if (data_dir / sub).exists():
            os.symlink((data_dir / sub).resolve(), work / sub)
    try:
        sd = S.run(work, years, sv, use_swissgrid=use_swissgrid)
        base = A.load(work, years)
        prices = S.load_prices(work, base.index)
        winter, _, key = S._season_keys(base.index)
        sel = winter & (key == k)
        b = base[sel]
        save("scenario_winter_inputs", pd.DataFrame({
            "utc_s": _secs(b.index), "price_eur_mwh": prices[sel].to_numpy(dtype=float),
            "reservoir_mw": b.get("prod__hydro_reservoir", pd.Series(0.0, index=b.index)).to_numpy(dtype=float),
            "pumped_mw": b.get("prod__hydro_pumped", pd.Series(0.0, index=b.index)).to_numpy(dtype=float),
            "imports_mw": b["I"].to_numpy(dtype=float), "exports_mw": b["E"].to_numpy(dtype=float)}))
        ef = {f: {st: config.factor(st, "CH", cat) for st in A.SETS}
              for f, cat in (("gas", "gas"), ("hvo", "biomass"), ("slot", "hydro_reservoir"))}
        settings = {"hydro_twh_per_winter": sv.twh_per_winter, "turbine_capacity_mw": sv.cap_mw,
                    "reserve_twh_per_winter": sv.reserve_twh, "reserve_mw": S.RESERVE_MW,
                    "full_winter_quarter_hours": S._full_count("winter", k), "winter_start_year": k,
                    **{f"factor_{f}_{st}": v for f, d in ef.items() for st, v in d.items()}}
        save("scenario_settings", pd.DataFrame({"name": list(settings), "value": [float(v) for v in settings.values()]}))
        save("scenario_text", pd.DataFrame({"name": ["dispersion", "replace", "redispatch", "reserve"],
                                            "value": [sv.dispersion, sv.replace, sv.redispatch, sv.reserve]}))
        # The app's dispatch (the network gets hydro + reserve; the reserve part is stored separately)
        ch = pd.concat([pd.read_parquet(sd / "results" / f"changes_{y}.parquet") for y in years]).sort_index()
        ch = ch[~ch.index.duplicated()]
        R = pd.read_parquet(sd / "reserve.parquet")["R"].reindex(b.index).fillna(0.0)
        Hall = ch["H"].reindex(b.index).fillna(0.0)
        save("app_scenario_dispatch", pd.DataFrame({"utc_s": _secs(b.index), "hydro_mw": (Hall - R).to_numpy(),
                                                    "reserve_mw": R.to_numpy()}))
        # Long-run shares of the Swiss borders over the year (used where Switzerland has no exports at all)
        borders = S._ch_borders(yd)
        exp = {nb: np.clip(yd.net[:, kk] * (1 if out else -1), 0, None).astype(float).sum() for nb, (kk, out) in borders.items()}
        imp = {nb: np.clip(yd.net[:, kk] * (-1 if out else 1), 0, None).astype(float).sum() for nb, (kk, out) in borders.items()}
        save("long_run_border_shares", pd.DataFrame({"neighbour": list(borders),
                                                     "import_share": [imp[n] / max(sum(imp.values()), 1.0) for n in borders],
                                                     "export_share": [exp[n] / max(sum(exp.values()), 1.0) for n in borders]}))
        # The app's scenario results for the month
        chm = ch[(ch.index >= m0) & (ch.index < m1)]
        chg = pd.DataFrame({"utc_s": _secs(chm.index)})
        for c in chm.columns:
            if c.startswith(("dI__", "dE__", "dG__")):
                chg[c] = chm[c].to_numpy(dtype=float)
        save("app_scenario_changes", chg)
        rs = pd.read_parquet(sd / "results" / f"ch_{year}.parquet")
        rs = rs[(rs.index >= m0) & (rs.index < m1)]
        keep = ["T", "D", "E", "I"] + [c for c in rs if c.startswith("cons__")]
        rq = rs[keep].astype(float)
        rq.insert(0, "utc_s", _secs(rs.index))
        save("app_scenario_network_quarter_hours", rq)
        d_s, _, sf_s = A.derive(A.load(sd, years), fac)
        save("storage_factor_switzerland_scenario", sf_s[["set", "year", "value"]] if not sf_s.empty else
             pd.DataFrame(columns=["set", "year", "value"]))
        dm = d_s[(d_s.index >= m0) & (d_s.index < m1)]
        q = pd.DataFrame({"utc_s": _secs(dm.index)})
        for st in A.SETS:
            q[f"int_cons__{st}"] = (dm[f"em_cons__{st}"] / dm["D"].where(dm["D"] > 0)).to_numpy(dtype=float)
        save("app_scenario_results_quarter_hours", q)
        # Reserve output by the pool rule: the part not exported stays in Swiss consumption
        Rm = R.reindex(dm.index).fillna(0.0)
        rsl = rs.reindex(dm.index)
        Rc = Rm - Rm / rsl["T"].where(rsl["T"] > 0) * rsl["E"]
        Rc = Rc.fillna(0.0)
        D = float(dm["D"].sum())
        out = {"hydro_twh_winter": float((Hall - R).sum() * 0.25 / 1e6), "reserve_twh_winter": float(R.sum() * 0.25 / 1e6),
               "cons_traced": {}, "cons_gas": {}, "cons_hvo": {}}
        for st in A.SETS:
            em = float(dm[f"em_cons__{st}"].sum())
            out["cons_traced"][st] = em / D
            for f in ("gas", "hvo"):
                out[f"cons_{f}"][st] = (em + (ef[f][st] - ef["slot"][st]) * float(Rc.sum())) / D
        save("app_scenario_month", pd.DataFrame({"name": [f"{k}__{st}" for k in ("cons_traced", "cons_gas", "cons_hvo") for st in A.SETS]
                                                          + ["hydro_twh_winter", "reserve_twh_winter"],
                                                  "value": [out[k][st] for k in ("cons_traced", "cons_gas", "cons_hvo") for st in A.SETS]
                                                           + [out["hydro_twh_winter"], out["reserve_twh_winter"]]}))
        return out
    finally:
        shutil.rmtree(work, ignore_errors=True)
