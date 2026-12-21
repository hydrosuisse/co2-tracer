"""Export the traced results as small JSON files for the static web page (web/ -> site/).

The web page is plain HTML/JavaScript and does no tracing itself: everything it shows is precomputed here,
as additive sums per local (year, month), so that the page can combine any selection of years and seasons
exactly like the local app. 15-minute values are split into one file per month and loaded on demand.
Scenario variants (tracer.scenario.web_grid) are exported if they have been computed.

    python -m tracer.pipeline web --data data --out site
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

import numpy as np
import pandas as pd

from . import analysis as A
from . import config
from . import i18n
from . import scenario as S
from .i18n_extra import REFS

ROOT = Path(__file__).resolve().parent.parent
SETS = A.SETS
HIST_BIN = 2.0          # g/kWh per histogram bin (duration curve)
HIST_MAX = 1200.0


def _write(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, separators=(",", ":"), ensure_ascii=False, allow_nan=False))


def _records(df: pd.DataFrame, digits: int = 1) -> dict:
    """Column-oriented, rounded, NaN -> None (compact and valid JSON)."""
    out = {}
    for c in df.columns:
        v = df[c]
        if pd.api.types.is_numeric_dtype(v):
            arr = np.round(v.to_numpy(dtype=float), digits)
            out[c] = [None if not np.isfinite(x) else (int(x) if float(x).is_integer() else float(x)) for x in arr]
        else:
            out[c] = v.astype(str).tolist()
    return out


def _local(df: pd.DataFrame) -> pd.DataFrame:
    d = df.copy()
    d.index = d.index.tz_convert("Europe/Zurich")
    return d


ADDITIVE = ["D", "T", "E", "I", "prod", "imp_consumed", "imp_reexported", "transit_swissgrid"]


def _additive_cols(d: pd.DataFrame) -> list[str]:
    cols = ADDITIVE + [c for c in d if c.startswith(("imp_cons__", "imp_reexp__", "exp__", "cons_origin__",
                                                   "cons_tech__", "em_cons__", "em_prod__", "em_marg__",
                                                   "em_stat__"))]
    return [c for c in dict.fromkeys(cols) if c in d]


def _monthly(d: pd.DataFrame) -> pd.DataFrame:
    loc = _local(d)
    cols = _additive_cols(loc)
    g = loc[cols].groupby([loc.index.year, loc.index.month]).sum()
    n = loc.groupby([loc.index.year, loc.index.month]).size()
    g.index.names = ["year", "month"]
    g["n"] = n
    return g.reset_index()


def _translations() -> dict:
    tables = {}
    for name, tab in (("CAT", i18n.CAT), ("MODE", i18n.MODE), ("GROUP", i18n.GROUP), ("COUNTRY", i18n.COUNTRY)):
        tables[name] = {lang: {k: v[i] for k, v in tab.items()} for lang, i in i18n._IDX.items()}
    return {"S": i18n.S, **tables, "REFS": REFS}


def export(data_dir: Path, out: Path, copy_static: bool = True, previous: Path | None = None,
           scenario_cutoff: tuple[int, int] | None = None, state: dict | None = None,
           fresh_from: tuple[int, int] | None = None, scenario_until: tuple[int, int] | None = None) -> Path:
    """previous: data folder of the last published export. With scenario_cutoff=(year, month), scenario months
    before the cutoff are taken from there and only later months from the variants computed now (daily update).
    fresh_from=(year, month): 15-minute files of earlier months are copied from previous (their data did not
    change) instead of being written again.
    scenario_until=(year, month): the reverse of scenario_cutoff, for a full run over older years only: scenario
    months before it from the variants computed now, later months from previous."""
    data_dir, out = Path(data_dir), Path(out)
    years = A.available_years(data_dir)
    if not years:
        raise SystemExit(f"No traced results in {data_dir / 'results'}")
    dd = out / "data"
    if previous is not None and Path(previous).exists() and Path(previous).resolve() == dd.resolve():
        import tempfile
        tmp = Path(tempfile.mkdtemp())
        shutil.copytree(previous, tmp / "data")
        previous = tmp / "data"
    if dd.exists():
        shutil.rmtree(dd)
    dd.mkdir(parents=True)

    fac = A.Factors(A.default_factor_table())
    raw = A.load(data_dir, years)
    d, mef_table, storage = A.derive(raw, fac)

    # ---- per-month sums (overview, imports, marginal view)
    m = _monthly(d)
    _write(dd / "monthly.json", _records(m, 1))

    # ---- month x hour (heatmaps) and intensity histograms (duration curves)
    loc = _local(d)
    hm = loc[["D"] + [f"em_cons__{s}" for s in SETS]].groupby(
        [loc.index.year, loc.index.month, loc.index.hour]).sum()
    hm.index.names = ["year", "month", "hour"]
    _write(dd / "heat.json", _records(hm.reset_index(), 1))
    bins = np.arange(0, HIST_MAX + HIST_BIN, HIST_BIN)
    hist = {"bin": HIST_BIN, "rows": []}
    for (y, mo), g in loc.groupby([loc.index.year, loc.index.month]):
        row = {"year": int(y), "month": int(mo)}
        for s in SETS:
            x = (g[f"em_cons__{s}"] / g["D"].where(g["D"] > 0)).dropna().clip(0, HIST_MAX - 1e-9)
            c = np.histogram(x, bins=bins)[0]
            nz = np.nonzero(c)[0]
            row[s] = [[int(i), int(c[i])] for i in nz]
        hist["rows"].append(row)
    _write(dd / "hist.json", hist)

    # ---- origin of emissions (every country of origin, per month)
    origin = A.load_origin(data_dir, years)
    oe = A.origin_emissions(origin, fac, "all", storage)
    og = oe.groupby(["year", "month", "origin", "group"], as_index=False)[["mwh"] + [f"kt__{s}" for s in SETS]].sum()
    _write(dd / "origin.json", _records(og, 4))

    # ---- marginal view: share of imports per marginal technology, fitted MEF table
    rows = []
    for nb in config.SWISS_NEIGHBOURS:
        if f"mcat__{nb}" not in raw:
            continue
        mc = raw[f"mcat__{nb}"].astype(int)
        lab = mc.map(lambda c: config.CATEGORIES[c] if c >= 0 else "fallback")
        imp = _local(raw[[f"imp__{nb}"]])[f"imp__{nb}"]
        lab.index = imp.index
        g = imp.groupby([imp.index.year, imp.index.month, lab.to_numpy()]).sum()
        rows += [{"year": int(y), "month": int(mo), "nb": nb, "cat": c, "mw": float(v)} for (y, mo, c), v in g.items()]
    _write(dd / "merit.json", _records(pd.DataFrame(rows), 1))
    _write(dd / "mef.json", _records(mef_table if not mef_table.empty else pd.DataFrame(), 3))

    # ---- emission factors and Swiss production per mode
    wide = A.factors_wide(fac.table)
    prod_rows = []
    lraw = _local(raw)
    for c in config.CATEGORIES:
        col = f"prod__{c}"
        if col in lraw:
            g = lraw[col].groupby([lraw.index.year, lraw.index.month]).sum()
            prod_rows += [{"year": int(y), "month": int(mo), "mode": config.CAT_TO_MODE[c], "mw": float(v)}
                          for (y, mo), v in g.items()]
    _write(dd / "factors.json", {"wide": _records(wide, 2), "storage": _records(storage, 2),
                                 "prod": _records(pd.DataFrame(prod_rows), 1),
                                 "modes": config.MODES, "storage_modes": sorted(config.STORAGE_MODES)})

    # ---- data quality per year, notes translated
    lr = _local(raw)
    unk = [c for c in raw if c.startswith("cons__") and c.endswith("__unknown")]
    q = pd.DataFrame({"gen": lr["q_ch_gen_missing"], "flow": lr["q_ch_flow_filled"],
                      "deficit": (lr["q_deficit"] > 1).astype(float), "zones": lr["q_zones_missing"],
                      "unk": lr[unk].sum(axis=1) if unk else 0.0, "D": loc["D"]}, index=lr.index)
    qy = q.groupby(q.index.year).agg(gen=("gen", "mean"), flow=("flow", "mean"), deficit=("deficit", "mean"),
                                     zones=("zones", "mean"), unk=("unk", "sum"), D=("D", "sum"), n=("gen", "size"))
    qy["unk"] = qy["unk"] / qy["D"]
    notes = {}
    for y in years:
        p = data_dir / "results" / f"notes_{y}.txt"
        lines = p.read_text().splitlines() if p.exists() else []
        notes[str(y)] = {lang: [i18n.Translator(lang).note(x) for x in lines] for lang in i18n.LANGS}
    qy.index.name = "year"
    _write(dd / "quality.json", {"years": _records(qy.reset_index(), 4), "notes": notes})

    # ---- 15-minute values, one file per local month
    q15 = A.aggregate(d, "15min")
    keep = ([c for c in q15 if c.startswith(("cons_origin__", "cons_tech__"))] + ["I", "E", "imp_reexported"] +
            [f"int_{m_}__{s}" for m_ in ("cons", "prod", "marg", "stat") for s in SETS])
    months = []
    for (y, mo), g in q15[keep].groupby([q15.index.year, q15.index.month]):
        key = f"{y}-{mo:02d}"
        months.append(key)
        old = Path(previous) / "qh" / f"{key}.json" if previous is not None else None
        if fresh_from is not None and (y, mo) < tuple(fresh_from) and old is not None and old.exists():
            (dd / "qh").mkdir(exist_ok=True)
            shutil.copy2(old, dd / "qh" / f"{key}.json")
            continue
        body = _records(g.reset_index(drop=True), 1)
        body["t0"] = int(g.index[0].tz_convert("UTC").timestamp() * 1000)
        body["utc"] = [int(x.timestamp() * 1000) for x in g.index.tz_convert("UTC")]
        _write(dd / "qh" / f"{key}.json", body)

    # ---- scenario variants that have been computed
    zones_b = A.load_zones(data_dir, years)
    scen_index = []
    for s in S.web_grid(data_dir):
        sd = S.scenario_dir(data_dir, s)
        yrs = [y for y in years if (sd / "results" / f"ch_{y}.parquet").exists()]
        prev_file = Path(previous) / "scenarios" / f"{s.key()}.json" if previous else None
        has_prev = prev_file is not None and prev_file.exists()
        if not yrs and not has_prev and not (Path(data_dir) / "scenario_json" / f"{s.key()}.json").exists():
            continue
        pre = Path(data_dir) / "scenario_json" / f"{s.key()}.json"   # summary written right after the variant ran
        if pre.exists():
            body = json.loads(pre.read_text())
            yrs = body.pop("_years", yrs)
        elif yrs:
            base_s = d[np.isin(d.index.tz_convert("Europe/Zurich").year, yrs)]
            body = _scenario(sd, yrs, base_s, fac, zones_b[zones_b.year.isin(yrs)] if not zones_b.empty else zones_b)
        else:
            body = None
        if body is None and not has_prev:
            continue
        if has_prev and scenario_until is not None:
            body = _merge_scenario(json.loads(prev_file.read_text()), body, scenario_until, new_first=True)
        elif has_prev and (body is None or len(yrs) < len(years)):
            body = _merge_scenario(json.loads(prev_file.read_text()), body, scenario_cutoff or (0, 0))
        if body is None:
            continue
        scen_index.append({"key": s.key(), "twh": s.twh_per_winter, "disp": s.dispersion, "rep": s.replace,
                           "red": s.redispatch, "res": s.reserve, "rtwh": s.reserve_twh})
        _write(dd / "scenarios" / f"{s.key()}.json", body)

    # ---- reproduction package (R): one month of raw data, two step-by-step scripts and the values to compare.
    # Kept under data/ (cached between daily runs); rebuilt only when the data of its years changed.
    replication = None
    try:
        import zipfile
        from .replication import build as build_replication, default_month
        y_, m_ = default_month(data_dir)
        name = f"co2_reproduction_{y_}-{m_:02d}.zip"
        target = dd / "downloads" / name
        old_zip = Path(previous) / "downloads" / name if previous is not None else None
        prev_meta = Path(previous) / "meta.json" if previous is not None else None
        unchanged = fresh_from is not None and y_ < fresh_from[0]          # winter (y-1)/y: both years unchanged
        if unchanged and old_zip.exists() and prev_meta.exists() and \
                (json.loads(prev_meta.read_text()).get("replication") or {}).get("values"):
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(old_zip, target)
            replication = json.loads(prev_meta.read_text())["replication"]
        else:
            build_replication(data_dir, target, y_, m_)
            with zipfile.ZipFile(target) as z:
                values = json.loads(z.read("values.json")) if "values.json" in z.namelist() else None
            replication = {"file": f"data/downloads/{name}", "month": f"{y_}-{m_:02d}", "values": values}
    except Exception as e:                      # e.g. pyreadr not installed: the page works without it
        print("replication package skipped:", e)

    meta = {"generated": pd.Timestamp.now(tz="Europe/Zurich").isoformat(timespec="minutes"),
            "years": years, "qh_months": months, "scenarios": scen_index, "wasta_mw": S.STORAGE_TURBINE_MW,
            "grid": {"twh": list(S.WEB_TWH), "disp": list(S.WEB_DISPERSION), "rep": list(S.WEB_REPLACE),
                     "red": list(S.WEB_REDISPATCH)},
            "origin_groups": A.ORIGINS, "tech_groups": list(A.TECH_GROUPS), "neighbours": config.SWISS_NEIGHBOURS,
            "categories": config.CATEGORIES,
            "data_until": (state or {}).get("data_until") or _data_until(d),
            "last_check": (state or {}).get("last_check"),
            "replication": replication,
            # Reserve power plants: emission factors per fuel (Electricity Maps, as for all Swiss factors: natural gas
            # = EU gas value; HVO counted like biomass) and the factor of the slot they are traced in, to correct.
            "reserve": {"mw": S.RESERVE_MW, "fixed": list(S.WEB_RES_FIXED), "hydro": list(S.WEB_RES_TWH),
                        "clearing_price": S.CLEARING_PRICE, "clearing_hits": S.clearing_hits(data_dir),
                        "ef": {f: {st: config.factor(st, "CH", cat) for st in SETS}
                               for f, cat in (("gas", "gas"), ("hvo", "biomass"), ("slot", "hydro_reservoir"))}}}
    _write(dd / "meta.json", meta)
    _write(dd / "i18n.json", _translations())

    if copy_static:
        shutil.copytree(ROOT / "web", out, dirs_exist_ok=True)
        shutil.copytree(ROOT / "static", out / "static", dirs_exist_ok=True)
    return out


def _data_until(d: pd.DataFrame) -> str | None:
    x = d.index[d["D"].to_numpy() > 0]
    return x.max().isoformat() if len(x) else None


def _merge_scenario(prev: dict, new: dict | None, cutoff: tuple[int, int], new_first: bool = False) -> dict:
    """Months before cutoff from the previous export, the rest from the new computation
    (new_first=True: the other way round, for a full run over older years only)."""
    out = {}
    c = cutoff[0] * 100 + cutoff[1]
    for part in ("monthly", "zones"):
        old = pd.DataFrame(prev.get(part, {}))
        cur = pd.DataFrame(new[part]) if new is not None and new.get(part) else pd.DataFrame()
        if not old.empty and not cur.empty:
            key = old["year"] * 100 + old["month"]
            old = old[key >= c] if new_first else old[key < c]
        if not cur.empty:
            key = cur["year"] * 100 + cur["month"]
            cur = cur[key < c] if new_first else cur[key >= c]
        both = pd.concat([old, cur], ignore_index=True)
        out[part] = _records(both, 2) if not both.empty else {}
    return out


def _scenario(sd: Path, years: list[int], base: pd.DataFrame, fac: A.Factors, zones_b: pd.DataFrame) -> dict:
    raw_s = A.load(sd, years)
    scen, _, _ = A.derive(raw_s, fac, marginal=False)
    # Base years are cut by Swiss local year, scenario result files by UTC year: the local year starts one hour before
    # the UTC year (31.12. 23:00 UTC), and those quarter-hours sit in the previous UTC file, which may not have been
    # recomputed for the scenario. Compare only the quarter-hours that both have.
    idx = base.index[A.season_mask(base.index, "winter")].intersection(scen.index)
    b, sc = _local(base.loc[idx]), _local(scen.loc[idx])
    cols = ["D", "I"] + [f"em_cons__{s}" for s in SETS]
    mb = b[cols].groupby([b.index.year, b.index.month]).sum()
    ms = sc[cols].groupby([sc.index.year, sc.index.month]).sum()
    ch = pd.concat([pd.read_parquet(sd / "results" / f"changes_{y}.parquet") for y in years]).sort_index()
    ch = ch[~ch.index.duplicated()]
    chl = _local(ch)
    chg = pd.DataFrame({"H": chl["H"], "dom": chl["displaced_ch"],
                        "dI": chl[[c for c in chl if c.startswith("dI__")]].sum(axis=1),
                        "dE": chl[[c for c in chl if c.startswith("dE__")]].sum(axis=1),
                        "dG": chl[[c for c in chl if c.startswith("dG__")]].sum(axis=1)})
    # Reserve power plants: output R, and where it ends up by the pool rule in every quarter-hour: Swiss
    # consumption (everything not exported, incl. pumping) or exports to each neighbour (first border only).
    rp = sd / "reserve.parquet"
    if rp.exists():
        R = pd.read_parquet(rp)["R"].reindex(raw_s.index).fillna(0.0)
        T = raw_s["T"].where(raw_s["T"] > 0)
        share = (R / T).fillna(0.0)
        rr = pd.DataFrame({"R": R, "Rc": R - share * raw_s["E"]})
        for nb in config.SWISS_NEIGHBOURS:
            if f"exp__{nb}" in raw_s:
                rr[f"Rx__{nb}"] = share * raw_s[f"exp__{nb}"]
        rr = _local(rr)
        chg["H"] = chg["H"] - rr["R"].reindex(chg.index).fillna(0.0)    # H was hydro + reserve on the network
        chg = chg.join(rr, how="left").fillna(0.0)
    cg = chg.groupby([chg.index.year, chg.index.month]).sum()
    mon = pd.concat([mb.add_prefix("b_"), ms.add_prefix("s_"), cg], axis=1).fillna(0)
    mon.index.names = ["year", "month"]
    zones_s = A.load_zones(sd, years)
    zrows = []
    if not zones_b.empty and not zones_s.empty:
        num = ["cons_mwh"] + [f"em_{k}_{s}_t" for k in ("cons", "gen") for s in SETS]
        for tag, z in (("b", zones_b), ("s", zones_s)):
            z = z[z.month.isin(S.WINTER_MONTHS)]
            g = z.groupby(["year", "month", "zone"], as_index=False)[num].sum()
            zrows.append(g.set_index(["year", "month", "zone"]).add_prefix(f"{tag}_"))
        zz = pd.concat(zrows, axis=1).fillna(0).reset_index()
    else:
        zz = pd.DataFrame()
    return {"monthly": _records(mon.reset_index(), 1), "zones": _records(zz, 2)}


# ---------------------------------------------------------------------------------------------------------------
# Scenario summary right after a variant ran. The full results of a variant (every quarter-hour of every year)
# take hundreds of MB; with 300+ variants they do not fit on a GitHub runner. So each variant is summarised at once
# into the small JSON the page needs (data/scenario_json/<key>.json) and its full results are deleted.
_BASE_CACHE: dict = {}


def _base_for(data_dir: Path, yrs: tuple[int, ...]):
    key = (str(data_dir), yrs)
    if key not in _BASE_CACHE:
        _BASE_CACHE.clear()
        fac = A.Factors(A.default_factor_table())
        d, _, _ = A.derive(A.load(data_dir, list(yrs)), fac, marginal=False)
        zones = A.load_zones(data_dir, list(yrs))
        _BASE_CACHE[key] = (d, zones, fac)
    return _BASE_CACHE[key]


def summarise_scenario(data_dir: Path, s, keep_results: bool = False) -> Path | None:
    from . import scenario as S
    data_dir = Path(data_dir)
    sd = S.scenario_dir(data_dir, s)
    yrs = sorted(int(p.stem.split("_")[1]) for p in (sd / "results").glob("ch_*.parquet"))
    if not yrs:
        return None
    d, zones, fac = _base_for(data_dir, tuple(yrs))
    base_s = d[np.isin(d.index.tz_convert("Europe/Zurich").year, yrs)]
    body = _scenario(sd, yrs, base_s, fac, zones[zones.year.isin(yrs)] if not zones.empty else zones)
    body["_years"] = yrs
    out = data_dir / "scenario_json" / f"{s.key()}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(body, separators=(",", ":")))
    if not keep_results:
        shutil.rmtree(sd, ignore_errors=True)
    return out
