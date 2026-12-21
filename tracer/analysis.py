"""Turn traced compositions into intensities for any set of emission factors (used by the dashboard).

All derived columns are additive (MW or MW x g/kWh), so they can be summed over any period
first and divided afterwards: an intensity over a month is total emissions / total energy,
never an average of 15-minute intensities.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from . import config

SETS = ("direct", "lifecycle")
TECH_GROUPS = {  # 8 display groups, fixed order (colour follows the group)
    "nuclear": ["nuclear"],
    "hydro": ["hydro_ror", "hydro_reservoir", "hydro_pumped"],
    "solar": ["solar"],
    "wind": ["wind_onshore", "wind_offshore"],
    "gas": ["gas"],
    "coal": ["lignite", "hard_coal", "coal_gas", "peat", "oil_shale"],
    "oil_other": ["oil", "other", "unknown"],
    "bio_other": ["biomass", "waste", "geothermal", "marine", "other_renewable", "storage"],
}
CAT_TO_GROUP = {c: g for g, cs in TECH_GROUPS.items() for c in cs}
ORIGINS = config.ORIGIN_GROUPS + ["OTHER"]
# Technologies that do not respond to demand within the hour (excluded from the regression's
# explanatory variable): their output follows weather, not load.
NON_DISPATCHABLE = {"wind_onshore", "wind_offshore", "solar", "hydro_ror", "marine"}
MEF_MIN_OBS = 100
MEF_CAP = 1500.0
LEVELS = ("low", "mid", "high")


def load_zones(data_dir: Path, years: list[int]) -> pd.DataFrame:
    """Every country, per local month: consumption, generation and emissions (from zones_monthly files)."""
    frames = [pd.read_parquet(p) for y in years
              if (p := Path(data_dir) / "results" / f"zones_monthly_{y}.parquet").exists()]
    return pd.concat(frames) if frames else pd.DataFrame()


def available_years(data_dir: Path) -> list[int]:
    return sorted(int(p.stem.split("_")[1]) for p in (Path(data_dir) / "results").glob("ch_*.parquet"))


def load(data_dir: Path, years: list[int]) -> pd.DataFrame:
    frames = [pd.read_parquet(Path(data_dir) / "results" / f"ch_{y}.parquet") for y in years]
    df = pd.concat(frames).sort_index().fillna(0)
    return df[~df.index.duplicated()]


def load_origin(data_dir: Path, years: list[int]) -> pd.DataFrame:
    return pd.concat([pd.read_parquet(Path(data_dir) / "results" / f"origin_monthly_{y}.parquet") for y in years])


# ---------------------------------------------------------------------------- factors
def default_factor_table() -> pd.DataFrame:
    """The single-source table shipped with the app (Electricity Maps, means over years and sub-zones)."""
    return config.factor_table()


def factors_wide(table: pd.DataFrame) -> pd.DataFrame:
    """Long table -> one row per (country, mode) with direct and lifecycle columns, for editing."""
    wide = table.pivot_table(index=["country", "mode"], columns="set", values="value", aggfunc="first").reset_index()
    meta = table.groupby(["country", "mode"]).agg(n=("n", "max"), years=("years", "first"),
                                                  source=("source", "first")).reset_index()
    wide = wide.merge(meta, on=["country", "mode"], how="left")
    for c in SETS:
        if c not in wide:
            wide[c] = np.nan
    focus = ["DEFAULT", "CH"] + config.SWISS_NEIGHBOURS
    wide["_o"] = wide["country"].map(lambda c: focus.index(c) if c in focus else len(focus))
    wide = wide.sort_values(["_o", "country", "mode"]).drop(columns="_o").reset_index(drop=True)
    wide["years"] = wide["years"].fillna("").astype(str)
    wide["source"] = wide["source"].fillna("").astype(str)
    return wide[["country", "mode", "direct", "lifecycle", "n", "years", "source"]]


def factors_long(wide: pd.DataFrame) -> pd.DataFrame:
    """Edited wide table -> long table; empty cells are dropped, so the default applies there."""
    e = wide.dropna(subset=["country", "mode"]).copy()
    e["country"] = e["country"].astype(str).str.strip().str.upper()
    long = e.melt(id_vars=["country", "mode", "n", "years", "source"], value_vars=list(SETS),
                  var_name="set", value_name="value").dropna(subset=["value"])
    return long[["country", "mode", "set", "value", "n", "years", "source"]].reset_index(drop=True)


class Factors:
    """Resolves (set, country, technology) -> g/kWh: country value if published, else the default."""

    def __init__(self, table: pd.DataFrame):
        self.table = table
        self.lookup = config.factor_lookup(table)

    def __call__(self, s: str, country: str, cat: str) -> float:
        return config.factor(s, country, cat, self.lookup)

    def vector(self, s: str, country: str) -> np.ndarray:
        return np.array([self(s, country, c) for c in config.CATEGORIES])

    def has(self, s: str, country: str, mode: str) -> bool:
        return config.has_country_factor(s, country, mode, self.lookup)


# ---------------------------------------------------------------------------- helpers
def season_mask(index: pd.DatetimeIndex, season: str) -> np.ndarray:
    m = index.tz_convert("Europe/Zurich").month
    if season == "winter":
        return np.asarray((m >= 10) | (m <= 3))
    if season == "summer":
        return np.asarray((m >= 4) & (m <= 9))
    return np.ones(len(index), bool)


def _cols(df: pd.DataFrame, prefix: str) -> tuple[list[str], list[str]]:
    cols = [c for c in df if c.startswith(prefix)]
    return cols, [c.split("__")[-1] for c in cols]


# ---------------------------------------------------------------------------- statistical MEF
def statistical_mef(gen: pd.DataFrame, f: np.ndarray, neighbour: str = "") -> tuple[pd.Series, pd.DataFrame]:
    """Marginal emission factor from hourly changes: dE = MEF * dG_dispatchable, by year, season, load level.

    gen: 15-min generation by technology (columns = categories), f: factor per category (aligned to columns).
    Returns the MEF for every 15-min interval and a table of the fitted bins.
    """
    E = pd.Series(gen.to_numpy() @ f, index=gen.index)
    disp_cols = [c for c in gen.columns if c not in NON_DISPATCHABLE]
    Dg = gen[disp_cols].sum(axis=1)
    h = pd.DataFrame({"E": E, "D": Dg}).resample("h").mean().dropna()
    h["dE"], h["dD"] = h["E"].diff(), h["D"].diff()
    loc = h.index.tz_convert("Europe/Zurich")
    h["year"] = loc.year
    h["season"] = np.where((loc.month >= 10) | (loc.month <= 3), "winter", "summer")
    h["level"] = h.groupby(["year", "season"])["D"].transform(
        lambda x: pd.qcut(x.rank(method="first"), 3, labels=list(LEVELS)) if len(x) >= 3 else "mid").astype(str)
    h = h.dropna(subset=["dE", "dD"])

    def fit(g: pd.DataFrame) -> pd.Series:
        sxx = float((g["dD"] ** 2).sum())
        if len(g) < MEF_MIN_OBS or sxx <= 0:
            return pd.Series({"mef": np.nan, "r2": np.nan, "n": len(g)})
        b = float((g["dE"] * g["dD"]).sum()) / sxx
        resid = g["dE"] - b * g["dD"]
        syy = float((g["dE"] ** 2).sum())
        return pd.Series({"mef": float(np.clip(b, 0, MEF_CAP)), "r2": 1 - float((resid ** 2).sum()) / syy if syy > 0 else np.nan,
                          "n": len(g)})

    fine = h.groupby(["year", "season", "level"]).apply(fit, include_groups=False)
    coarse = h.groupby(["year", "season"]).apply(fit, include_groups=False)
    # Map back to 15-min intervals: bin of the hour the interval belongs to; fall back to the coarse bin.
    hour = gen.index.floor("h")
    keys = h.reindex(hour)[["year", "season", "level"]]
    keys = keys.ffill().bfill()
    mi = pd.MultiIndex.from_frame(keys.astype({"year": int}))
    mef = pd.Series(fine["mef"].reindex(mi).to_numpy(), index=gen.index)
    coarse_vals = coarse["mef"].reindex(pd.MultiIndex.from_frame(keys[["year", "season"]].astype({"year": int}))).to_numpy()
    mef = mef.fillna(pd.Series(coarse_vals, index=gen.index))
    # Slivers (e.g. the first local hours of a new year) fall back to the season over all years, then to all data.
    by_season = h.groupby("season").apply(fit, include_groups=False)["mef"]
    mef = mef.fillna(pd.Series(keys["season"].map(by_season).to_numpy(), index=gen.index))
    mef = mef.fillna(fit(h)["mef"])
    table = fine.reset_index().assign(neighbour=neighbour)
    return mef, table


# ---------------------------------------------------------------------------- derive
def derive(df: pd.DataFrame, fac: Factors, marginal: bool = True) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Additive series at 15-minute resolution (MW, or MW*g/kWh for em_*), the MEF fit table, and the
    endogenous Swiss storage factors per year. marginal=False skips the marginal view (merit order and the
    statistical regressions), which the scenario export does not need and which takes most of the time."""
    out = pd.DataFrame(index=df.index)
    D, T, E, I = df["D"], df["T"], df["E"], df["I"]
    share_cons = np.where(T > 0, D / T.where(T > 0, 1), 0)
    out["D"], out["T"], out["E"], out["I"] = D, T, E, I
    prod_cols, prod_cats = _cols(df, "prod__")
    out["prod"] = df[prod_cols].sum(axis=1)
    out["dom_consumed"] = out["prod"] * share_cons
    out["imp_consumed"] = I * share_cons
    out["imp_reexported"] = I * (1 - share_cons)
    out["transit_swissgrid"] = np.minimum(I, E)
    nbs = [nb for nb in config.SWISS_NEIGHBOURS if f"imp__{nb}" in df]
    for nb in nbs:
        out[f"imp_cons__{nb}"] = df[f"imp__{nb}"] * share_cons
        out[f"imp_reexp__{nb}"] = df[f"imp__{nb}"] * (1 - share_cons)
        out[f"exp__{nb}"] = df[f"exp__{nb}"]
    cons_cols = [c for c in df if c.startswith("cons__")]
    for o in ORIGINS:
        cols = [c for c in cons_cols if c.startswith(f"cons__{o}__")]
        out[f"cons_origin__{o}"] = df[cols].sum(axis=1) if cols else 0.0
    for g, cats in TECH_GROUPS.items():
        cols = [c for c in cons_cols if c.split("__")[2] in cats]
        out[f"cons_tech__{g}"] = df[cols].sum(axis=1) if cols else 0.0

    tables, storage_rows = [], []
    year = df.index.tz_convert("Europe/Zurich").year
    for s in SETS:
        # Swiss storage output without a published Swiss factor is computed endogenously (see below).
        endo = {c for c in config.CATEGORIES if config.CAT_TO_MODE[c] in config.STORAGE_MODES
                and not fac.has(s, "CH", config.CAT_TO_MODE[c])}

        def fvec(cols, country):
            return np.array([0.0 if (country == "CH" and c.split("__")[-1] in endo) else fac(s, country, c.split("__")[-1])
                             for c in cols])
        em_cons = np.zeros(len(df))
        for o in ORIGINS:
            cols = [c for c in cons_cols if c.startswith(f"cons__{o}__")]
            if o == "OTHER" and f"em_other__{s}" in df:
                em_o = df[f"em_other__{s}"].to_numpy(dtype=float)      # each country with its own factors
            else:
                em_o = df[cols].to_numpy() @ fvec(cols, o) if cols else np.zeros(len(df))
            out[f"em_origin__{o}__{s}"] = em_o
            em_cons += em_o
        out[f"em_prod__{s}"] = df[prod_cols].to_numpy() @ fvec(prod_cols, "CH")
        # Electricity Maps method for storage: output carries the zone's mean intensity of the stored power.
        # Without a Swiss value, use this model's annual mean Swiss consumption intensity (fixed point).
        e_cons = df[[f"cons__CH__{c}" for c in endo if f"cons__CH__{c}" in df]].sum(axis=1).to_numpy()
        e_prod = df[[f"prod__{c}" for c in endo if f"prod__{c}" in df]].sum(axis=1).to_numpy()
        if e_cons.any():
            # Fixed point per year: f = (E_other + e*f) / D  ->  f = E_other / (D - e)
            tot = pd.DataFrame({"em": em_cons, "D": D.to_numpy(), "e": e_cons, "y": year}).groupby("y").sum()
            f_year = tot["em"] / (tot["D"] - tot["e"]).where(tot["D"] - tot["e"] > 0)
            fy = f_year.reindex(year).fillna(0).to_numpy()
            em_cons = em_cons + e_cons * fy
            out[f"em_origin__CH__{s}"] = out[f"em_origin__CH__{s}"] + e_cons * fy
            out[f"em_prod__{s}"] = out[f"em_prod__{s}"] + e_prod * fy
            big = tot["D"] > 0.01 * tot["D"].max()            # skip slivers at the edges of local years
            storage_rows += [{"set": s, "year": int(y), "value": float(v)} for y, v in f_year[big].items()]
        out[f"em_cons__{s}"] = em_cons
        if not marginal:
            continue
        em_marg = out[f"em_prod__{s}"].to_numpy().copy()
        em_stat = em_marg.copy()
        em_pool_check = em_marg.copy()
        for nb in nbs:
            pcols = [c for c in df if c.startswith(f"nbpool__{nb}__")]
            g = df[pcols].to_numpy()
            gtot = g.sum(axis=1)
            pooled = np.where(gtot > 0, (g @ fvec(pcols, nb)) / np.where(gtot > 0, gtot, 1), 0)
            mcat = df[f"mcat__{nb}"].to_numpy().astype(int)
            fv = fac.vector(s, nb)
            merit = np.where(mcat >= 0, fv[np.clip(mcat, 0, None)], pooled)
            gcols = [c for c in df if c.startswith(f"nbgen__{nb}__")]
            if gcols:
                gen = df[gcols].copy()
                gen.columns = [c.split("__")[-1] for c in gcols]
                mef, tbl = statistical_mef(gen, fvec(gcols, nb), nb)
                stat = mef.fillna(pd.Series(pooled, index=df.index)).to_numpy()
                tables.append(tbl.assign(set=s))
            else:
                stat = pooled
            imp = df[f"imp__{nb}"].to_numpy()
            em_marg += imp * merit
            em_stat += imp * stat
            em_pool_check += imp * pooled
            out[f"nb_pooled__{nb}__{s}"] = pooled
            out[f"nb_merit__{nb}__{s}"] = merit
            out[f"nb_stat__{nb}__{s}"] = stat
        out[f"em_marg__{s}"] = em_marg              # merit-order proxy, per unit of T
        out[f"em_stat__{s}"] = em_stat              # statistical MEF, per unit of T
        out[f"em_poolcheck__{s}"] = em_pool_check   # = em_cons * T / D if the re-export rule holds
    mef_table = pd.concat(tables) if tables else pd.DataFrame()
    return out, mef_table, pd.DataFrame(storage_rows)


def aggregate(d: pd.DataFrame, rule: str | None) -> pd.DataFrame:
    """Sum additive columns over periods (rule: '15min', 'h', 'D', 'MS', 'YS' or None for total)."""
    local = d.copy()
    local.index = local.index.tz_convert("Europe/Zurich")
    add = [c for c in local if not c.startswith("nb_")]
    if rule is None:
        a = local[add].sum().to_frame().T
    elif rule == "15min":
        a = local[add]
    else:
        a = local[add].resample(rule).sum(min_count=1).dropna(how="all")
    return add_ratios(a)


def add_ratios(a: pd.DataFrame) -> pd.DataFrame:
    a = a.copy()
    for s in SETS:
        a[f"int_cons__{s}"] = a[f"em_cons__{s}"] / a["D"].where(a["D"] > 0)
        a[f"int_prod__{s}"] = a[f"em_prod__{s}"] / a["prod"].where(a["prod"] > 0)
        a[f"int_marg__{s}"] = a[f"em_marg__{s}"] / a["T"].where(a["T"] > 0)
        a[f"int_stat__{s}"] = a[f"em_stat__{s}"] / a["T"].where(a["T"] > 0)
    return a


def origin_emissions(origin: pd.DataFrame, fac: Factors, season: str, storage: pd.DataFrame | None = None) -> pd.DataFrame:
    o = origin.copy()
    if season == "winter":
        o = o[(o.month >= 10) | (o.month <= 3)]
    elif season == "summer":
        o = o[(o.month >= 4) & (o.month <= 9)]
    for s in SETS:
        f = np.array([fac(s, z, c) for z, c in zip(o["origin"], o["cat"])])
        # Swiss storage without a Swiss factor: the endogenous annual value (see derive)
        if storage is not None and not storage.empty:
            sf = storage[storage["set"] == s].set_index("year")["value"]
            endo = (o["origin"] == "CH") & o["cat"].map(config.CAT_TO_MODE).isin(config.STORAGE_MODES).to_numpy()
            endo &= ~o["cat"].map(lambda c: fac.has(s, "CH", config.CAT_TO_MODE[c])).to_numpy()
            f = np.where(endo, o["year"].map(sf).fillna(0).to_numpy(), f)
        o[f"kt__{s}"] = o["mwh"].to_numpy() * f / 1e6       # MWh * g/kWh = kg -> kt
    o["group"] = o["cat"].map(CAT_TO_GROUP)
    return o


def winter_label(ts: pd.DatetimeIndex) -> pd.Index:
    y, m = ts.year, ts.month
    start = np.where(m >= 10, y, y - 1)
    return pd.Index([f"{a}/{str(a + 1)[2:]}" for a in start])
