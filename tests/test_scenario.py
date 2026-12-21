import numpy as np
import pandas as pd
import pytest

from tracer import analysis as A
from tracer import scenario as S
from tracer.prepare import CAT_IDX


@pytest.fixture(scope="module")
def demo(tmp_path_factory):
    from tracer.demo import write_demo
    from tracer.pipeline import compute_year
    d = tmp_path_factory.mktemp("demo")
    write_demo(d, years=(2024,))
    compute_year(d, 2024)
    return d


def _zones(path):
    z = pd.read_parquet(path)
    return z.groupby("zone")[["cons_mwh", "gen_mwh", "em_cons_lifecycle_t", "em_gen_lifecycle_t"]].sum()


def test_water_fill_respects_cap_and_energy():
    p, short = S.water_fill(1000.0, np.array([1, 1, 2, 4.0]), cap_mw=1500)
    assert np.isclose(p.sum() * 0.25, 1000) and p.max() <= 1500 + 1e-9 and short == 0
    p, short = S.water_fill(1000.0, np.ones(4), cap_mw=500)
    assert np.isclose(p.sum() * 0.25, 500) and np.isclose(short, 500)


def test_flat_dispatch_is_flat_within_each_winter(demo):
    base = A.load(demo, [2024])
    H, summary = S.dispatch(base, S.Settings())
    winter, _, key = S._season_keys(base.index)
    assert (H[~winter] == 0).all()
    for k in np.unique(key[winter]):
        hw = H[winter & (key == k)]
        assert np.allclose(hw, hw.iloc[0]) and 400 < hw.iloc[0] < 500       # 2 TWh / ~4,370 h
    assert np.isclose(H.sum() * 0.25 / 1e6, summary["target_twh"].sum(), rtol=1e-6)


def test_merit_redispatch_cuts_the_most_expensive_first():
    g = np.zeros((1, len(CAT_IDX)))
    g[0, CAT_IDX["lignite"]], g[0, CAT_IDX["gas"]], g[0, CAT_IDX["nuclear"]] = 1000, 300, 5000
    new = S.redispatch(g, np.array([500.0]), "merit")
    assert new[0, CAT_IDX["gas"]] == 0 and new[0, CAT_IDX["lignite"]] == 800 and new[0, CAT_IDX["nuclear"]] == 5000
    avg = S.redispatch(g, np.array([630.0]), "average")
    assert np.isclose(avg.sum(), g.sum() - 630) and np.isclose(avg[0, CAT_IDX["gas"]], 300 * (1 - 630 / 6300))


@pytest.mark.parametrize("settings", [S.Settings(dispersion="net_imports", cap_mw=3000),
                                      S.Settings(redispatch="average", summer_shift=0.3)])
def test_full_retrace_keeps_every_demand_and_lowers_europe(demo, settings):
    out = S.run(demo, [2024], settings)
    zb = _zones(demo / "results" / "zones_monthly_2024.parquet")
    zs = _zones(out / "results" / "zones_monthly_2024.parquet")
    # every country's demand is unchanged: the neighbours re-dispatch their own generation
    assert np.allclose(zs["cons_mwh"], zb["cons_mwh"], rtol=1e-5)
    # emissions are conserved across Europe: consumption-based total = generation-based total
    assert np.isclose(zs["em_cons_lifecycle_t"].sum(), zs["em_gen_lifecycle_t"].sum(), rtol=1e-6)
    # Europe emits less, and the neighbours' consumption mixes get cleaner too
    assert zs["em_gen_lifecycle_t"].sum() < zb["em_gen_lifecycle_t"].sum()
    # the change in Europe's emissions equals the sum of all countries' changes in attributed emissions
    d_cons = zs["em_cons_lifecycle_t"] - zb["em_cons_lifecycle_t"]
    d_gen = zs["em_gen_lifecycle_t"] - zb["em_gen_lifecycle_t"]
    assert np.isclose(d_cons.sum(), d_gen.sum(), rtol=1e-4)
    if settings.summer_shift == 0:
        assert d_cons["CH"] < 0 and d_cons["FR"] < 0 and d_cons["IT"] < 0     # cleaner Swiss exports / FR margin
        # Germany's generation falls (marginal gas) even if its attributed footprint may rise: the power it no longer
        # exports used to leave with its (dirtier) average pool mix
        assert d_gen["DE"] < 0
    ch = pd.read_parquet(out / "results" / "changes_2024.parquet")
    dI = sum(ch[c] for c in ch if c.startswith("dI__"))
    dE = sum(ch[c] for c in ch if c.startswith("dE__"))
    dG = sum(ch[c] for c in ch if c.startswith("dG__"))
    assert np.allclose(ch["H"], -dI + dE + ch["displaced_ch"], atol=1e-3)    # every Swiss MWh accounted for
    assert np.allclose(dG, dI - dE, atol=1e-2)                               # neighbours balance it exactly
    base = A.load(demo, [2024])
    scen = A.load(out, [2024])
    assert np.allclose(scen["D"], base["D"], rtol=1e-5, atol=0.5)            # Swiss demand unchanged
    assert "verified" in (out / "results" / "notes_2024.txt").read_text()


def test_pipeline_uses_computed_swiss_storage_factor_not_the_default(demo):
    from tracer import config
    sf = pd.read_parquet(demo / "results" / "storage_factors_2024.parquet")
    ch = sf[sf.zone == "CH"].set_index("set")["value"]
    default = config.factor("lifecycle", "XX", "hydro_pumped")
    assert 0 < ch["lifecycle"] < 0.5 * default                      # far below the 380 g/kWh fallback
    _, _, dash = A.derive(A.load(demo, [2024]), A.Factors(A.default_factor_table()))
    d24 = dash[(dash.set == "lifecycle") & (dash.year == 2024)]["value"].iloc[0]
    assert abs(d24 - ch["lifecycle"]) < 1.0                          # dashboard and pipeline agree


def test_price_fill_uses_dearest_quarter_hours_first():
    from tracer.scenario import price_fill
    prices = np.array([50.0, 90.0, np.nan, 120.0, 80.0])
    p, rest = price_fill(1000 * 0.25 * 2.5, prices, 1000)         # 2.5 quarter-hours at full power
    assert rest == 0
    assert list(p) == [0, 1000, 0, 1000, 500]


def test_price_guided_scenario_runs(demo):
    from tracer import scenario as S
    base = A.load(demo, [2024])
    H, summ = S.dispatch(base, S.Settings(dispersion="price"), S.load_prices(demo, base.index))
    w = H[H > 0]
    assert abs(summ.loc[summ.kind == "winter", "placed_twh"].sum() - summ.loc[summ.kind == "winter", "target_twh"].sum()) < 1e-6
    pr = S.load_prices(demo, base.index)
    assert pr[w.index].mean() > pr[base.index.month.isin([1, 2, 3, 10, 11, 12])].mean()   # dearer than average


def test_delta_retrace_equals_full_retrace(demo, tmp_path):
    """Re-tracing only the changed quarter-hours gives the same results as re-tracing the whole year."""
    from tracer.pipeline import compute_year
    s = S.Settings(dispersion="price")
    base = A.load(demo, [2024])
    H, _ = S.dispatch(base, s, S.load_prices(demo, base.index))
    a, b = tmp_path / "delta", tmp_path / "full"
    compute_year(demo, 2024, scenario=s, H=H, out_dir=a)
    compute_year(demo, 2024, scenario=s, H=H, out_dir=b, delta=False)
    da, db = pd.read_parquet(a / "ch_2024.parquet"), pd.read_parquet(b / "ch_2024.parquet")
    cols = [c for c in db if c in da and db[c].abs().max() > 0]
    assert np.allclose(da[cols].to_numpy(float), db[cols].to_numpy(float), rtol=1e-4, atol=0.05)
    za = pd.read_parquet(a / "zones_monthly_2024.parquet").set_index(["year", "month", "zone"]).sort_index()
    zb = pd.read_parquet(b / "zones_monthly_2024.parquet").set_index(["year", "month", "zone"]).sort_index()
    num = ["cons_mwh", "em_cons_lifecycle_t", "em_gen_lifecycle_t"]
    j = za[num].join(zb[num], rsuffix="_f", how="outer").fillna(0)
    for c in num:
        assert np.allclose(j[c], j[c + "_f"], rtol=1e-5, atol=0.5)
    oa = pd.read_parquet(a / "origin_monthly_2024.parquet").groupby(["origin"])["mwh"].sum()
    ob = pd.read_parquet(b / "origin_monthly_2024.parquet").groupby(["origin"])["mwh"].sum()
    assert np.allclose(oa.reindex(ob.index).fillna(0), ob, rtol=1e-5, atol=1.0)


def test_headroom_limits_dispatch(demo):
    base = A.load(demo, [2024])
    s = S.Settings(dispersion="price")
    H, _ = S.dispatch(base, s, S.load_prices(demo, base.index))
    used = base.get("prod__hydro_reservoir", 0) + base.get("prod__hydro_pumped", 0)
    assert (H + used <= s.cap_mw + 1e-3).all()


def test_reserve_fixed_amount_in_dearest_quarter_hours():
    import numpy as np
    import pandas as pd
    from tracer import scenario as S
    idx = pd.date_range("2024-10-01", "2025-04-01", freq="15min", tz="Europe/Zurich", inclusive="left").tz_convert("UTC")
    base = pd.DataFrame({"I": 1000.0, "E": 0.0}, index=idx)
    prices = pd.Series(np.arange(len(idx), dtype=float), index=idx)          # dearest at the end
    s = S.Settings(twh_per_winter=0.0, reserve="fixed", reserve_twh=0.5)
    R = S.reserve_dispatch(base, s, prices)
    assert abs(R.sum() * 0.25 / 1e6 - 0.5) < 1e-6                           # 0.5 TWh in a full winter
    assert R.max() <= S.RESERVE_MW + 1e-9
    assert R.iloc[-1] == S.RESERVE_MW and R.iloc[0] == 0                    # dearest first
    clear = S.reserve_dispatch(base, S.Settings(reserve="clearing"), prices.clip(upper=100))
    assert clear.sum() == 0                                                  # price never at the maximum


def test_reserve_keeps_old_keys_and_grid_size():
    from tracer import scenario as S
    assert S.Settings().key() == "7e58f3992d"          # unchanged key of the default variant (cached results)
    g = S.web_grid()
    assert len(g) == 224 + 108                           # 14x4x2x2 + (1+4+4)x2x2x3 fixed amounts
    assert len({s.key() for s in g}) == len(g)
