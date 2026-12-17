import numpy as np

from tracer.prepare import CAT_IDX
from tracer.tracing import trace

C = len(CAT_IDX)
COAL, HYDRO, NUC = CAT_IDX["hard_coal"], CAT_IDX["hydro_ror"], CAT_IDX["nuclear"]


def _net(n):
    return np.zeros((1, n, C)), np.zeros((1, n, n)), np.zeros((1, n), bool)


def test_chain_matches_hand_calculation():
    # A(100 coal) -> 60 -> B(50 hydro) -> 40 -> C(10 nuclear)
    G, F, miss = _net(3)
    G[0, 0, COAL], G[0, 1, HYDRO], G[0, 2, NUC] = 100, 50, 10
    F[0, 0, 1], F[0, 1, 2] = 60, 40
    r = trace(G, F, miss, target=2)
    comp = r["comp"][0]
    assert np.isclose(comp[2, NUC], 10)
    assert np.isclose(comp[0, COAL], 40 * 60 / 110)
    assert np.isclose(comp[1, HYDRO], 40 * 50 / 110)
    assert np.isclose(comp.sum(), r["T"][0, 2])


def test_loop_flow_against_fixed_point_iteration():
    rng = np.random.default_rng(1)
    n = 6
    G, F, miss = _net(n)
    G[0] = rng.uniform(0, 100, (n, C)) * (rng.uniform(size=(n, C)) < 0.3)
    for i in range(n):
        F[0, i, (i + 1) % n] = rng.uniform(0, 40)          # ring: loop flows
    F[0, 0, 3] = 25
    r = trace(G, F, miss, target=3, ef_matrix=np.ones((C, 1)))
    T = G[0].sum(1) + F[0].sum(0)
    X = G[0].copy()
    for _ in range(500):                                       # X_n = G_n + sum_m F_mn X_m / T_m
        X = G[0] + F[0].T @ (X / T[:, None])
    assert np.allclose(r["comp"][0].sum(0), X[3], rtol=1e-8)
    assert np.isclose(r["comp"][0].sum(), T[3])
    assert np.allclose(r["cons_int"][0, :, 0], 1.0)           # unit factors -> intensity 1 everywhere


def test_exports_carry_sender_intensity_and_mix_proportionally_in_third_country():
    # A (100 coal) exports 60 to B. B (50 hydro) re-exports 40 to C. C produces 10 nuclear.
    G, F, miss = _net(3)
    G[0, 0, COAL], G[0, 1, HYDRO], G[0, 2, NUC] = 100, 50, 10
    F[0, 0, 1], F[0, 1, 2] = 60, 40
    ef = np.zeros((C, 1)); ef[COAL], ef[HYDRO], ef[NUC] = 1000, 20, 10
    r = trace(G, F, miss, target=2, ef_matrix=ef)
    i_A = 1000.0                                         # A has no imports: its pooled mix = its production
    i_B = (50 * 20 + 60 * i_A) / (50 + 60)               # B: own production + import from A, proportionally
    i_C = (10 * 10 + 40 * i_B) / (10 + 40)               # C: own production + re-export from B at B's intensity
    assert np.allclose(r["cons_int"][0, :, 0], [i_A, i_B, i_C])
    assert r["rule_residual"] < 1e-9


def test_zone_without_data_passes_imports_on():
    # B has no data. It receives 50 from A (coal) and sends 30 to C: the 30 must be A's coal, not "unknown".
    from tracer.tracing import pool_by_technology
    G, F, miss = _net(3)
    G[0, 0, COAL], G[0, 2, NUC] = 100, 10
    F[0, 0, 1], F[0, 1, 2] = 50, 30
    miss[0, 1] = True                                     # own production = max(0, 30 - 50) = 0
    r = trace(G, F, miss, target=2)
    comp = r["comp"][0]
    assert np.isclose(comp[0, COAL], 30)
    assert np.isclose(comp[:, CAT_IDX["unknown"]].sum(), 0)
    pools = pool_by_technology(G, F, [1, 2])[0]
    assert np.isclose(pools[0, COAL], 50) and np.isclose(pools[1].sum(), 40)


def test_rule_holds_everywhere_on_a_random_meshed_network():
    rng = np.random.default_rng(3)
    n, t = 12, 20
    G = rng.uniform(0, 500, (t, n, C)) * (rng.uniform(size=(t, n, C)) < 0.25)
    F = np.zeros((t, n, n))
    for _ in range(30):
        i, j = rng.choice(n, 2, replace=False)
        F[:, i, j] = rng.uniform(0, 300, t)
    ef = rng.uniform(0, 1000, (C, 2))
    r = trace(G, F, np.zeros((t, n), bool), target=4, ef_matrix=ef)
    own = G @ ef
    imports = np.einsum("tmn,tms->tns", F, r["cons_int"])      # each import at its sender's pooled intensity
    T = G.sum(2) + F.sum(1)
    assert np.allclose(r["cons_int"] * T[:, :, None], own + imports, rtol=1e-9)


def test_marginal_category_prefers_most_expensive_running_fossil():
    import pandas as pd
    from tracer.merit import marginal_category
    idx = pd.date_range("2024-01-01", periods=96 * 30, freq="15min", tz="UTC")
    g = np.zeros((len(idx), C))
    g[:, NUC] = 40000
    g[:, CAT_IDX["hydro_reservoir"]] = 3000
    g[: 96 * 15, CAT_IDX["gas"]] = 5000          # gas runs in the first half only
    g[:, CAT_IDX["lignite"]] = 8000
    m = marginal_category(g, idx)
    assert (m[: 96 * 15] == CAT_IDX["gas"]).all()
    assert (m[96 * 16:] == CAT_IDX["lignite"]).all()
    g[:, CAT_IDX["lignite"]] = 0
    m = marginal_category(g, idx)
    assert (m[96 * 16:] == CAT_IDX["hydro_reservoir"]).all()   # no fossil -> flexible hydro


def test_hourly_values_hold_for_their_quarter_hours():
    import pandas as pd
    from tracer.prepare import _to_grid
    grid = pd.date_range("2024-01-01", periods=8, freq="15min", tz="UTC")
    df = pd.DataFrame({"x": [10.0, 20.0]}, index=pd.date_range("2024-01-01", periods=2, freq="h", tz="UTC"))
    out = _to_grid(df, grid)["x"].tolist()
    assert out == [10, 10, 10, 10, 20, 20, 20, 20]
