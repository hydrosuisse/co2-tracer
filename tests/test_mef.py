import numpy as np
import pandas as pd

from tracer.analysis import statistical_mef


def _gen(gas_ef, coal_ef):
    rng = np.random.default_rng(0)
    idx = pd.date_range("2024-01-01", "2025-01-01", freq="15min", tz="UTC", inclusive="left")
    demand = 50000 + 8000 * np.sin(np.arange(len(idx)) * 2 * np.pi / 96) + rng.normal(0, 500, len(idx)).cumsum() * 0.05
    wind = np.clip(8000 + rng.normal(0, 300, len(idx)).cumsum() * 0.2, 0, None)
    nuclear = np.full(len(idx), 30000.0)
    residual = demand - wind - nuclear
    coal = np.full(len(idx), 5000.0)                       # must-run: does not follow demand
    gas = np.clip(residual - coal, 0, None)                # gas follows demand -> marginal
    gen = pd.DataFrame({"nuclear": nuclear, "wind_onshore": wind, "hard_coal": coal, "gas": gas}, index=idx)
    f = np.array([0, 0, coal_ef, gas_ef])
    return gen, f


def test_mef_recovers_the_technology_that_follows_demand():
    gen, f = _gen(gas_ef=400, coal_ef=900)
    mef, table = statistical_mef(gen, f, "XX")
    # wind is excluded from the regressor, so the slope is the gas factor, not the coal or the average
    assert abs(mef.median() - 400) < 5
    assert set(table["season"]) == {"winter", "summer"} and set(table["level"]) == {"low", "mid", "high"}
    assert mef.notna().all()


def test_single_source_factors_country_first_then_default():
    from tracer.analysis import Factors, default_factor_table
    tab = default_factor_table()
    f = Factors(tab)
    de = tab[(tab.country == "DE") & (tab["mode"] == "coal") & (tab.set == "direct")].iloc[0]
    assert f("direct", "DE", "lignite") == de.value == f("direct", "DE", "hard_coal")   # one coal factor per country
    assert de.n > 1                                                                       # mean over several years
    dflt = tab[(tab.country == "DEFAULT") & (tab["mode"] == "nuclear") & (tab.set == "lifecycle")].iloc[0].value
    assert f("lifecycle", "MD", "nuclear") == dflt                                        # no country value -> default
    assert f("direct", "XX", "gas") == tab[(tab.country == "DEFAULT") & (tab["mode"] == "gas") & (tab.set == "direct")].iloc[0].value
    assert set(tab.country) >= {"DEFAULT", "CH", "DE", "FR", "AT", "IT"}


def test_endogenous_swiss_storage_factor_equals_annual_consumption_intensity():
    import pandas as pd
    from tracer.analysis import Factors, default_factor_table, derive
    idx = pd.date_range("2024-01-01", periods=96 * 10, freq="15min", tz="UTC")
    n = len(idx)
    df = pd.DataFrame({"T": 100.0, "D": 100.0, "E": 0.0, "I": 0.0, "prod__gas": 50.0, "prod__hydro_pumped": 50.0,
                       "cons__CH__gas": 50.0, "cons__CH__hydro_pumped": 50.0}, index=idx)
    out, _, storage = derive(df, Factors(default_factor_table()))
    for s in ("direct", "lifecycle"):
        f = storage[storage.set == s].value.iloc[0]
        intensity = out[f"em_cons__{s}"].sum() / out["D"].sum()
        assert abs(f - intensity) < 1e-6 * max(1, intensity)          # fixed point: stored power = mean intensity


def test_factor_table_roundtrip_and_edit():
    from tracer.analysis import Factors, default_factor_table, factors_long, factors_wide
    tab = default_factor_table()
    w = factors_wide(tab)
    back = factors_long(w)
    assert Factors(back).lookup == Factors(tab).lookup
    w.loc[(w.country == "DE") & (w["mode"] == "coal"), "direct"] = 999
    assert Factors(factors_long(w))("direct", "DE", "lignite") == 999


def test_switzerland_uses_eu_values_for_nuclear_hydro_wind():
    from tracer.analysis import Factors, default_factor_table
    f = Factors(default_factor_table())
    for cat in ("nuclear", "hydro_ror", "hydro_reservoir", "wind_onshore"):
        assert f("lifecycle", "CH", cat) == f("lifecycle", "DE", cat) == f("lifecycle", "FR", cat)
    assert f("lifecycle", "CH", "nuclear") < 6
