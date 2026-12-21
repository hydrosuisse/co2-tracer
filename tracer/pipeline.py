"""Run the tracing for whole years and write compact result files for the dashboard.

results/ch_<year>.parquet   15-minute table for Switzerland (MW unless noted):
    cons__<ORIGIN>__<cat>   Swiss consumption by origin group (CH, DE, FR, AT, IT, OTHER) and technology
    prod__<cat>             Swiss generation by technology
    T, D, E, I              pool throughput, consumption (= T - E), exports, imports
    em_other__<set>         emissions (MW x g/kWh) of consumption from countries outside CH/DE/FR/AT/IT,
                            each with its own country factors from the factor table
    imp__<NB>, exp__<NB>    physical net flow per Swiss border
    mcat__<NB>              merit-order marginal technology of the neighbour (category index, -1 = none)
    nbgen__<NB>__<cat>      neighbour's own generation by technology (statistical marginal factors)
    nbpool__<NB>__<cat>     technology mix of the neighbour's pool (own production + its traced imports),
                            i.e. the mix it exports to Switzerland
    nbcons__<NB>__<set>, nbprod__<NB>__<set>   neighbour consumption / production intensity, g/kWh
                            (computed with the default factors in config.py)
    q_*                     quality flags
results/origin_monthly_<year>.parquet   long table: month, origin zone, technology, MWh consumed in CH
results/zones_monthly_<year>.parquet    every country, per local month: consumption and generation (MWh) and the
                                        emissions of its consumption mix and of its generation (t), both factor sets
results/notes_<year>.txt                data-quality notes
A scenario run (tracer/scenario.py) writes the same files to scenarios/<key>/results/, plus changes_<year>.parquet.
"""
from __future__ import annotations

import logging
from pathlib import Path
from typing import Callable

import numpy as np
import pandas as pd

from .files import save_parquet
from . import config, swissgrid
from .merit import marginal_category
from .prepare import load_year
from .tracing import build_network, pool_by_technology, trace

log = logging.getLogger(__name__)
CHUNK = 96 * 14  # two weeks of 15-minute steps per solve


def _ef_by_node(nodes: list[str]) -> np.ndarray:
    """(N,C,2) emission factors per node and category from the single-source table."""
    return np.array([[[config.factor(s, z, c) for s in ("direct", "lifecycle")] for c in config.CATEGORIES]
                     for z in nodes])


def _storage_mask(yd, nodes: list[str]) -> np.ndarray:
    """(N,C) True where a data zone has no published factor for a storage technology."""
    lookup = config.factor_lookup(config.factor_table())
    endo = np.zeros((len(nodes), len(config.CATEGORIES)), bool)
    for n, z in enumerate(nodes[: yd.n_data]):
        for c, cat in enumerate(config.CATEGORIES):
            mode = config.CAT_TO_MODE[cat]
            if mode in config.STORAGE_MODES and not config.has_country_factor("direct", z, mode, lookup):
                endo[n, c] = True
    return endo


def _with_storage(efn: np.ndarray, endo: np.ndarray, f: np.ndarray) -> np.ndarray:
    out = efn.copy()
    out[endo] = 0.0
    return out + endo[:, :, None] * f[:, None, :]


def _endogenous_storage(yd, efn: np.ndarray, nodes: list[str]) -> tuple[np.ndarray, pd.DataFrame]:
    """Storage output (pumped storage, batteries) carries the intensity of the stored electricity
    (Electricity Maps method). For countries without a published value, use the country's own annual
    mean consumption intensity. Emissions are linear in the factors, so one tracing pass suffices:
    every zone's consumption is split into the emissions of all other technologies (a) and the storage
    output of each such country it receives (M); then f solves  D f = a + M f  exactly.
    Returns the updated factors and a table zone x set -> g/kWh for the countries computed here."""
    endo = _storage_mask(yd, nodes)
    rows_n = np.where(endo.any(axis=1))[0]
    if len(rows_n) == 0:
        return efn, pd.DataFrame(columns=["zone", "set", "value"])
    N, K = len(nodes), len(rows_n)
    base = _with_storage(efn, endo, np.zeros((N, 2)))
    a = np.zeros((N, 2))
    M = np.zeros((N, K))
    D = np.zeros(N)
    T_len = len(yd.index)
    for s0 in range(0, T_len, CHUNK):
        sl = slice(s0, min(s0 + CHUNK, T_len))
        G, F, missing, _ = build_network(yd, sl)
        E = np.einsum("tnc,ncs->tns", G, base)                               # (t,N,2)
        st = np.zeros(G.shape[:2] + (K,))
        for k, n in enumerate(rows_n):
            st[:, n, k] = (G[:, n, :] * endo[n]).sum(axis=1)                    # MW of storage output of n
        res = trace(G, F, missing, 0, emissions=np.concatenate([E, st], axis=2))
        Dn = np.clip(res["T"] - F.sum(axis=2), 0, None)
        w = res["cons_int"] * Dn[:, :, None]
        a += np.nansum(w[:, :, :2], axis=0)
        M += np.nansum(w[:, :, 2:], axis=0)
        D += Dn.sum(axis=0)
    # unknowns: f at rows_n;  D_n f_n - sum_k M[n,k] f_k = a_n
    Ms = M[rows_n]                                                               # (K,K)
    lhs = np.diag(D[rows_n]) - Ms
    f = np.zeros((N, 2))
    try:
        f[rows_n] = np.linalg.solve(lhs, a[rows_n])
    except np.linalg.LinAlgError:
        f[rows_n] = np.linalg.lstsq(lhs, a[rows_n], rcond=None)[0]
    f = np.clip(f, 0, None)
    table = pd.DataFrame([{"zone": nodes[n], "set": st_, "value": float(f[n, k])}
                          for n in rows_n for k, st_ in enumerate(("direct", "lifecycle"))])
    return _with_storage(efn, endo, f), table


def _storage_from_table(yd, efn: np.ndarray, nodes: list[str], table: pd.DataFrame) -> np.ndarray:
    """Use storage factors computed earlier (baseline); zones not in the table keep 0."""
    endo = _storage_mask(yd, nodes)
    f = np.zeros((len(nodes), 2))
    for r in table.itertuples():
        if r.zone in nodes:
            f[nodes.index(r.zone), 0 if r.set == "direct" else 1] = r.value
    return _with_storage(efn, endo, f)


def _subset(yd, mask: np.ndarray, gen: np.ndarray | None = None, net: np.ndarray | None = None):
    """YearData restricted to the intervals in mask (optionally with other generation / flows)."""
    from dataclasses import replace
    return replace(yd, index=yd.index[mask], gen=(yd.gen if gen is None else gen)[mask],
                   net=(yd.net if net is None else net)[mask], ch_flow_filled=yd.ch_flow_filled[mask], notes=[])


def _core(yd, efn: np.ndarray, mcat: dict[str, np.ndarray], progress=None):
    """Trace every interval of yd. Returns the per-interval frame, origin rows (month, origin, cat, mwh),
    zone rows (year, month, zone, cons_mwh, gen_mwh, em_* in kg) and the worst rule residual."""
    nodes = yd.nodes
    ch = nodes.index("CH")
    nb_idx = {nb: nodes.index(nb) for nb in config.SWISS_NEIGHBOURS if nb in nodes}
    T_len, C = len(yd.index), len(config.CATEGORIES)
    origin_group = np.array([config.ORIGIN_GROUPS.index(z) if z in config.ORIGIN_GROUPS else len(config.ORIGIN_GROUPS)
                             for z in nodes])
    groups = config.ORIGIN_GROUPS + ["OTHER"]
    other_nodes = origin_group == len(config.ORIGIN_GROUPS)

    cons = np.zeros((T_len, len(groups), C), dtype=np.float32)
    local = yd.index.tz_convert("Europe/Zurich")
    month = local.month.to_numpy()
    origin_month = np.zeros((13, len(nodes), C))                      # MWh by local month
    ym_keys, ym = np.unique(local.year.to_numpy() * 100 + month, return_inverse=True)
    zone_acc = np.zeros((len(ym_keys), len(nodes), 6))                # D, G, em_cons d/l, em_gen d/l
    cols: dict[str, np.ndarray] = {k: np.zeros(T_len, np.float32) for k in ("T", "D", "E", "I", "q_deficit",
                                                                            "em_other__direct", "em_other__lifecycle")}
    for nb in nb_idx:
        cols[f"imp__{nb}"] = np.zeros(T_len, np.float32)
        cols[f"exp__{nb}"] = np.zeros(T_len, np.float32)
        for s in ("direct", "lifecycle"):
            cols[f"nbcons__{nb}__{s}"] = np.zeros(T_len, np.float32)
            cols[f"nbprod__{nb}__{s}"] = np.zeros(T_len, np.float32)
    cols["q_zones_missing"] = np.zeros(T_len, np.float32)
    cols["q_ch_gen_missing"] = np.zeros(T_len, np.float32)
    prod = np.zeros((T_len, C), dtype=np.float32)
    nbpool = {nb: np.zeros((T_len, C), dtype=np.float32) for nb in nb_idx}
    nbgen = {nb: np.zeros((T_len, C), dtype=np.float32) for nb in nb_idx}

    worst_residual = 0.0
    starts = range(0, T_len, CHUNK)
    for n_chunk, s0 in enumerate(starts):
        sl = slice(s0, min(s0 + CHUNK, T_len))
        G, F, missing, deficit = build_network(yd, sl)
        em_gen = np.einsum("tnc,ncs->tns", G, efn)
        res = trace(G, F, missing, ch, emissions=em_gen)
        Dn = np.clip(res["T"] - F.sum(axis=2), 0, None)                 # each zone's consumption (pool rule)
        acc = np.concatenate([Dn[:, :, None], G.sum(axis=2)[:, :, None],
                              res["cons_int"] * Dn[:, :, None], em_gen], axis=2) * 0.25   # MWh; MWh*g/kWh = kg
        np.add.at(zone_acc, ym[sl], acc)
        worst_residual = max(worst_residual, res["rule_residual"])
        pools = pool_by_technology(G, F, list(nb_idx.values()))
        Tch = res["T"][:, ch]
        E = F[:, ch, :].sum(axis=1)
        I = F[:, :, ch].sum(axis=1)
        D = np.clip(Tch - E, 0, None)
        share = np.where(Tch > 1e-9, D / np.where(Tch > 1e-9, Tch, 1), 0.0)
        cons_full = res["comp"] * share[:, None, None]                  # (t,N,C) consumed in CH
        np.add.at(origin_month, month[sl], cons_full * 0.25)
        em_other = np.einsum("tnc,ncs->ts", cons_full[:, other_nodes, :], efn[other_nodes])
        cols["em_other__direct"][sl], cols["em_other__lifecycle"][sl] = em_other[:, 0], em_other[:, 1]
        for g in range(len(groups)):
            cons[sl, g, :] = cons_full[:, origin_group == g, :].sum(axis=1)
        prod[sl] = G[:, ch, :]
        cols["T"][sl], cols["D"][sl], cols["E"][sl], cols["I"][sl] = Tch, D, E, I
        cols["q_deficit"][sl] = deficit[:, ch]
        cols["q_zones_missing"][sl] = missing[:, : yd.n_data].sum(axis=1)
        cols["q_ch_gen_missing"][sl] = missing[:, ch]
        for nb, j in nb_idx.items():
            nbpool[nb][sl] = pools[:, list(nb_idx).index(nb), :]
            nbgen[nb][sl] = G[:, j, :]
            cols[f"imp__{nb}"][sl] = F[:, j, ch]
            cols[f"exp__{nb}"][sl] = F[:, ch, j]
            for k, s in enumerate(("direct", "lifecycle")):
                cols[f"nbcons__{nb}__{s}"][sl] = res["cons_int"][:, j, k]
                cols[f"nbprod__{nb}__{s}"][sl] = res["prod_int"][:, j, k]
        if progress:
            progress((n_chunk + 1) / len(starts))

    out = {}
    for g, name in enumerate(groups):
        for c, cat in enumerate(config.CATEGORIES):
            v = cons[:, g, c]
            if np.any(v > 0.01):
                out[f"cons__{name}__{cat}"] = v
    for c, cat in enumerate(config.CATEGORIES):
        if np.any(prod[:, c] > 0.01):
            out[f"prod__{cat}"] = prod[:, c]
    for prefix, dct in (("nbpool", nbpool), ("nbgen", nbgen)):
        for nb, arr in dct.items():
            for c, cat in enumerate(config.CATEGORIES):
                if np.any(arr[:, c] > 0.01):
                    out[f"{prefix}__{nb}__{cat}"] = arr[:, c]
    out.update(cols)
    for nb in nb_idx:
        out[f"mcat__{nb}"] = mcat[nb]
    out["q_ch_flow_filled"] = yd.ch_flow_filled.astype(np.float32)
    df = pd.DataFrame(out, index=yd.index)
    df.index.name = "utc"

    rows = []
    for m in np.unique(month):
        tot = origin_month[m]
        nz = np.argwhere(tot > 1e-6)
        rows += [(int(m), nodes[i], config.CATEGORIES[c], float(tot[i, c])) for i, c in nz]
    om = pd.DataFrame(rows, columns=["month", "origin", "cat", "mwh"])
    zrows = [(int(k // 100), int(k % 100), nodes[n], *zone_acc[i, n]) for i, k in enumerate(ym_keys)
             for n in range(len(nodes)) if zone_acc[i, n, 0] > 0 or zone_acc[i, n, 1] > 0]
    zm = pd.DataFrame(zrows, columns=["year", "month", "zone", "cons_mwh", "gen_mwh", "em_cons_direct_t",
                                      "em_cons_lifecycle_t", "em_gen_direct_t", "em_gen_lifecycle_t"])
    return df, om, zm, worst_residual


ZM_NUM = ["cons_mwh", "gen_mwh", "em_cons_direct_t", "em_cons_lifecycle_t", "em_gen_direct_t", "em_gen_lifecycle_t"]


def _kg_to_t(zm: pd.DataFrame) -> pd.DataFrame:
    for c in [c for c in zm if c.endswith("_t")]:
        zm[c] = zm[c] / 1000.0
    return zm


def compute_year(data_dir: Path, year: int, use_swissgrid: bool = True,
                 progress: Callable[[float], None] | None = None,
                 scenario=None, H: pd.Series | None = None, out_dir: Path | None = None,
                 delta: bool = True) -> Path:
    data_dir = Path(data_dir)
    sg = swissgrid.load_all(data_dir / "swissgrid") if use_swissgrid else None
    yd = load_year(data_dir, year, sg)
    nodes = yd.nodes
    res_dir = Path(out_dir) if out_dir else data_dir / "results"
    res_dir.mkdir(parents=True, exist_ok=True)
    base_dir = data_dir / "results"
    efn0 = _ef_by_node(nodes)

    if scenario is None:
        efn, storage_tab = _endogenous_storage(yd, efn0, nodes)
        mcat = {nb: marginal_category(yd.gen[:, nodes.index(nb), :], yd.index)
                for nb in config.SWISS_NEIGHBOURS if nb in nodes}
        df, om, zm, worst = _core(yd, efn, mcat, progress)
        zm = _kg_to_t(zm)
    else:
        from .scenario import apply_to_network
        # Storage factors stay those of the baseline, so that only the scenario itself changes the result.
        sf_path = base_dir / f"storage_factors_{year}.parquet"
        if sf_path.exists():
            storage_tab = pd.read_parquet(sf_path)
            efn = _storage_from_table(yd, efn0, nodes, storage_tab)
        else:
            efn, storage_tab = _endogenous_storage(yd, efn0, nodes)
        mcats = {nb: marginal_category(yd.gen[:, nodes.index(nb), :], yd.index)
                 for nb in config.SWISS_NEIGHBOURS if nb in nodes}
        h = H.reindex(yd.index).fillna(0).to_numpy() if H is not None else np.zeros(len(yd.index))
        gen0, net0 = yd.gen.copy(), yd.net.copy()
        changes = apply_to_network(yd, h, scenario, mcats)
        save_parquet(changes, res_dir / f"changes_{year}.parquet")
        mcat = {nb: marginal_category(yd.gen[:, nodes.index(nb), :], yd.index) for nb in mcats}
        changed = np.abs(h) > 1e-9
        base_files = [base_dir / f"{k}_{year}.parquet" for k in ("ch", "origin_monthly", "zones_monthly")]
        if delta and all(p.exists() for p in base_files) and changed.any():
            # Only quarter-hours with a change are traced, once as they are and once with the change;
            # the difference is added to the baseline results.
            mc = {nb: v[changed] for nb, v in mcat.items()}
            mc0 = {nb: v[changed] for nb, v in mcats.items()}
            df_s, om_s, zm_s, worst = _core(_subset(yd, changed), efn, mc,
                                            (lambda f: progress(0.5 * f)) if progress else None)
            _, om_b, zm_b, _ = _core(_subset(yd, changed, gen0, net0), efn, mc0,
                                     (lambda f: progress(0.5 + 0.5 * f)) if progress else None)
            df = pd.read_parquet(base_files[0])
            for c in df_s.columns.difference(df.columns):
                df[c] = np.float32(0)
            gone = df.columns.difference(df_s.columns)              # all zero in the changed quarter-hours
            df_s = df_s.reindex(columns=df.columns, fill_value=0)
            df.loc[df_s.index, :] = df_s.astype(df.dtypes.to_dict())
            log.debug("scenario %s: %d columns zero in changed quarter-hours", year, len(gone))
            om0 = pd.read_parquet(base_files[1])[["month", "origin", "cat", "mwh"]]
            om_b = om_b.assign(mwh=-om_b["mwh"])
            om = pd.concat([om0, om_s, om_b]).groupby(["month", "origin", "cat"], as_index=False)["mwh"].sum()
            om = om[om["mwh"] > 0.5]
            zm0 = pd.read_parquet(base_files[2])
            zm_s, zm_b = _kg_to_t(zm_s), _kg_to_t(zm_b)
            zm_b[ZM_NUM] = -zm_b[ZM_NUM]
            zm = pd.concat([zm0[["year", "month", "zone"] + ZM_NUM], zm_s, zm_b]) \
                .groupby(["year", "month", "zone"], as_index=False)[ZM_NUM].sum()
        else:
            df, om, zm, worst = _core(yd, efn, mcat, progress)
            zm = _kg_to_t(zm)

    path = res_dir / f"ch_{year}.parquet"
    save_parquet(df, path)
    save_parquet(om.assign(year=year), res_dir / f"origin_monthly_{year}.parquet")
    zm["data"] = zm["zone"].isin(nodes[: yd.n_data])
    save_parquet(zm, res_dir / f"zones_monthly_{year}.parquet")
    save_parquet(storage_tab.assign(year=year), res_dir / f"storage_factors_{year}.parquet")
    ch_sf = storage_tab[storage_tab.zone == "CH"]
    if not ch_sf.empty:
        yd.notes.append("Swiss storage factor (annual mean consumption intensity): "
                        + ", ".join(f"{r.set} {r.value:.0f} g/kWh" for r in ch_sf.itertuples()))
    if worst > 1e-6:
        yd.notes.append(f"WARNING: re-export rule violated by up to {worst:.2e} (relative)")
    else:
        yd.notes.append(f"Re-export rule verified in every zone and interval (max deviation {worst:.0e})")
    (res_dir / f"notes_{year}.txt").write_text("\n".join(yd.notes))
    log.info("wrote %s", path)
    return path


def main(argv: list[str] | None = None) -> None:
    import argparse
    import os

    from .fetch import fetch

    ap = argparse.ArgumentParser(description="Swiss consumption-based CO2 intensity via European flow tracing")
    ap.add_argument("command", choices=["fetch", "compute", "all", "status", "scenario", "grid", "web", "update",
                                        "bundle", "replication"])
    ap.add_argument("--years", default=f"{config.DEFAULT_YEARS[0]}-{config.DEFAULT_YEARS[-1]}",
                    help="e.g. 2016-2025 or 2024")
    ap.add_argument("--data", default="data")
    ap.add_argument("--token", default=os.environ.get("ENTSOE_TOKEN", ""))
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--no-swissgrid", action="store_true")
    ap.add_argument("--variant", default="all",
                    help="scenario: index into the web grid (see 'grid'), a range like 0-11, or 'all'")
    ap.add_argument("--out", default="site", help="web: output folder of the static site")
    ap.add_argument("--month", default=None, help="replication: month as YYYY-MM (default: latest full January)")
    ap.add_argument("--scenarios", action="store_true", help="update: also recompute the web scenario variants")
    ap.add_argument("--web", default=None, help="update: export the web page into this folder if data changed")
    ap.add_argument("--previous", default=None, help="update, web: data folder of the last published web export")
    ap.add_argument("--scenario-until", default=None,
                    help="web: YYYY-MM; scenario months from here on are kept from --previous (full run over older years)")
    ap.add_argument("--force", action="store_true", help="update: recompute even if nothing changed")
    ap.add_argument("--refresh-current", action="store_true",
                    help="fetch: download the current year again (new months since the last run)")
    a = ap.parse_args(argv)
    lo, _, hi = a.years.partition("-")
    years = list(range(int(lo), int(hi or lo) + 1))
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    if a.command == "status":
        print_status(Path(a.data), years)
        return
    if a.command == "grid":                      # JSON list of variant ranges, for the GitHub workflow matrix
        import json

        from .scenario import web_grid
        n = len(web_grid(Path(a.data)))
        per = -(-n // 240)                       # GitHub allows at most 256 jobs per matrix
        print(json.dumps([f"{i}-{min(i + per, n) - 1}" for i in range(0, n, per)]))
        return
    if a.command == "scenario":
        from .scenario import run, web_grid
        grid = web_grid(Path(a.data))
        if a.variant == "all":
            idx = list(range(len(grid)))
        elif "-" in a.variant:
            lo_, hi_ = a.variant.split("-")
            idx = list(range(int(lo_), int(hi_) + 1))
        else:
            idx = [int(x) for x in a.variant.split(",")]
        have = [y for y in years if (Path(a.data) / "results" / f"ch_{y}.parquet").exists()]
        for i in idx:
            s_ = grid[i]
            if s_.dispersion == "price" and not any((Path(a.data) / "raw" / "price" / f"CH_{y}.parquet").exists()
                                                   for y in have):
                print(f"variant {i}: skipped (no day-ahead prices)")
                continue
            print(f"variant {i}: {s_}")
            run(Path(a.data), have, s_, use_swissgrid=not a.no_swissgrid)
            if a.web:                                # GitHub: keep only the small summary for the page
                from .web_export import summarise_scenario
                summarise_scenario(Path(a.data), s_)
        return
    if a.command == "replication":
        from .replication import build
        y_, m_ = (None, None)
        if a.month:
            y_, m_ = (int(x) for x in a.month.split("-"))
        print("wrote", build(Path(a.data), Path(a.out if a.out != "site" else "co2_reproduction.zip"), y_, m_,
                             use_swissgrid=not a.no_swissgrid))
        return
    if a.command == "bundle":
        from .bundle import bundle
        bundle(Path(a.data), Path(a.out if a.out != "site" else "co2-data.zip"))
        return
    if a.command == "update":
        import json

        from .update import update
        if not a.token:
            raise SystemExit("Set ENTSOE_TOKEN (environment variable) for the update")
        st_ = update(Path(a.data), a.token, scenarios=a.scenarios, web_out=Path(a.web) if a.web else None,
                     previous=Path(a.previous) if a.previous else None, force=a.force,
                     use_swissgrid=not a.no_swissgrid)
        print(json.dumps(st_, indent=1))
        gh = os.environ.get("GITHUB_OUTPUT")
        if gh:                                   # tell the GitHub workflow whether to publish
            with open(gh, "a") as f:
                f.write(f"changed={'true' if st_.get('changed_years') else 'false'}\n")
        return
    if a.command == "web":
        from .web_export import export
        until = tuple(int(x) for x in a.scenario_until.split("-")) if a.scenario_until else None
        print("wrote", export(Path(a.data), Path(a.out), previous=Path(a.previous) if a.previous else None,
                              scenario_until=until))
        return
    if a.command in ("fetch", "all"):
        from .fetch import TokenError
        if not a.token:
            raise SystemExit("Set ENTSOE_TOKEN or pass --token")
        try:
            summary = fetch(a.token, years, Path(a.data), workers=a.workers, refresh_current_year=a.refresh_current,
                            progress=lambda d, n, lab: print(f"\r[{d}/{n}] {lab:<40}", end="", flush=True))
        except TokenError as e:
            raise SystemExit(str(e))
        print(f"\nDone: {summary['ok']} downloaded, {summary['empty']} not published by ENTSO-E, "
              f"{len(summary['failed'])} failed, {len(summary['partial'])} with skipped months.")
        for f in summary["failed"][:30] + summary["partial"][:30]:
            print("  ", f)
        if summary["failed"] or summary["partial"]:
            print("Run the same command again later: only the missing parts are fetched.")
    if a.command in ("compute", "all"):
        from .files import WriteError
        from .update import exclusive
        done, skipped, failed = [], [], []
        with exclusive(Path(a.data)):            # no daily background update while computing
            for y in years:
                try:
                    print("tracing", y)
                    compute_year(Path(a.data), y, use_swissgrid=not a.no_swissgrid)
                    done.append(y)
                except FileNotFoundError as e:
                    skipped.append(y)
                    print("  skipped:", e)
                except WriteError as e:          # keep going with the other years
                    failed.append(y)
                    print("  NOT SAVED:", e)
        if failed:
            print(f"Could not save: {failed}. Run the same command again after fixing the cause above.")
        print(f"Traced: {done or 'none'}" + (f"; skipped (no Swiss data yet): {skipped}" if skipped else ""))
        if done:
            print_status(Path(a.data), done)


def print_status(data_dir: Path, years: list[int]) -> None:
    """How complete the download is, per year: Swiss core and the rest of Europe."""
    from .fetch import plan_jobs
    raw = data_dir / "raw"
    print(f"{'year':<6}{'CH+neighbours gen':>19}{'Swiss borders':>15}{'all countries gen':>19}{'all flows':>11}")
    for y in years:
        def have(p: Path) -> bool:
            return p.exists() or p.with_suffix(".none").exists()
        core = [z for z in ["CH"] + config.SWISS_NEIGHBOURS]
        core_ok = sum(have(raw / "gen" / f"{z}_{y}.parquet") for z in core)
        chb = [(a, b) for a, b in config.BORDERS if "CH" in (a, b)]
        chb_ok = sum(have(raw / "flow" / f"{s}_{d}_{y}.parquet") for a, b in chb for s, d in ((a, b), (b, a)))
        gen_ok = sum(have(raw / "gen" / f"{z}_{y}.parquet") for z in config.GEN_ZONES)
        fl_ok = sum(have(raw / "flow" / f"{s}_{d}_{y}.parquet") for a, b in config.BORDERS for s, d in ((a, b), (b, a)))
        print(f"{y:<6}{core_ok:>13}/{len(core):<5}{chb_ok:>9}/{2 * len(chb):<5}{gen_ok:>13}/{len(config.GEN_ZONES):<5}"
              f"{fl_ok:>6}/{2 * len(config.BORDERS)}")
    left = len(plan_jobs(years, raw))
    print(f"{left} downloads still to do." if left else "Download complete for these years.")


if __name__ == "__main__":
    main()
