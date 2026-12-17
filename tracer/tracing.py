"""Consumption-based flow tracing (pooled / proportional sharing) for the European network.

For every 15-minute interval and every zone n:
    throughput  T_n = G_n + sum_m F_{m->n}          (own generation + physical imports)
    composition X_n = G_n + sum_m F_{m->n} * X_m / T_m
i.e. each zone is a well-mixed pool: everything that leaves it (exports, consumption) has the
same mix. In matrix form  (I - F^T diag(1/T)) X = G.  Swiss consumption D = T_CH - exports.

Only the Swiss row of the inverse is needed for the origin breakdown, so per interval we solve
A^T y = e_CH once and get  X_CH[origin n, technology c] = y_n * G[n, c].

The rule holds for every zone without exception: what a zone exports carries its pooled mix
(own production + all imports, proportionally), and every receiving zone mixes that again with
its own production. Zones without generation data in an interval (and non-ENTSO-E boundary zones)
follow the same rule; their unknown own production is set to the minimum consistent with their
flows, max(0, exports - imports), and carries the "unknown" technology. If a zone with data reports
exports larger than generation + imports, the gap is also filled with "unknown", so that
consumption is never negative.
"""
from __future__ import annotations

import numpy as np

from . import config
from .prepare import CAT_IDX, YearData

UNK = CAT_IDX["unknown"]


def build_network(yd: YearData, sl: slice):
    """Return G (t,N,C) float64, Fdir (t,N,N) with Fdir[t,i,j] = flow i->j >= 0, and the deficit fill."""
    gen = yd.gen[sl].astype(np.float64)
    t, N, C = gen.shape
    net = yd.net[sl].astype(np.float64)
    F = np.zeros((t, N, N))
    i, j = yd.border_ij[:, 0], yd.border_ij[:, 1]
    F[:, i, j] = np.clip(net, 0, None)
    F[:, j, i] = np.clip(-net, 0, None)

    missing = np.isnan(gen[:, :, 0])
    missing[:, yd.n_data:] = True
    gen = np.nan_to_num(gen, nan=0.0)
    inflow = F.sum(axis=1)
    outflow = F.sum(axis=2)
    # Missing/boundary zones: own production unknown; take the minimum consistent with the flows.
    # Their imports still mix into their exports like everywhere else.
    gen[missing] = 0.0
    gen[:, :, UNK] += np.where(missing, np.clip(outflow - inflow, 0, None), 0.0)
    # Data zones whose exports exceed generation + imports: fill the gap with "unknown".
    supply = gen.sum(axis=2) + inflow
    deficit = np.where(missing, 0.0, np.clip(outflow - supply, 0, None))
    gen[:, :, UNK] += deficit
    return gen, F, missing, deficit


def _solve(A: np.ndarray, B: np.ndarray) -> np.ndarray:
    try:
        return np.linalg.solve(A, B)
    except np.linalg.LinAlgError:
        out = np.empty(B.shape)
        for k in range(A.shape[0]):
            out[k] = np.linalg.lstsq(A[k], B[k], rcond=None)[0]
        return out


def trace(G: np.ndarray, F: np.ndarray, missing: np.ndarray, target: int,
          ef_matrix: np.ndarray | None = None, emissions: np.ndarray | None = None) -> dict:
    """Flow tracing for a chunk.

    G (t,N,C) generation incl. unknown, F (t,N,N) directed flows, missing (t,N) bool (kept for the
    caller's bookkeeping; every zone is traced the same way), target = index of the zone to decompose
    (CH). ef_matrix (C,S) gives zone intensities for S factor sets.
    """
    t, N, C = G.shape
    Fin = np.transpose(F, (0, 2, 1))             # Fin[t,n,m] = flow m -> n
    gtot = G.sum(axis=2)
    T = gtot + Fin.sum(axis=2)
    Tsafe = np.where(T > 1e-9, T, 1.0)
    A = np.eye(N)[None] - Fin / Tsafe[:, None, :]

    e = np.zeros((t, N, 1))
    e[:, target, 0] = 1.0
    y = _solve(np.transpose(A, (0, 2, 1)), e)[:, :, 0]          # (t,N)
    comp = y[:, :, None] * G                                      # (t,N,C) MW in the Swiss pool, by origin/tech

    out = {"T": T, "y": y, "comp": comp, "gtot": gtot}
    if ef_matrix is not None or emissions is not None:
        E = emissions if emissions is not None else G @ ef_matrix  # (t,N,S) emission flow (MW * g/kWh)
        X = _solve(A, E)                                          # emissions embodied in each pool
        out["cons_int"] = X / Tsafe[:, :, None]                   # g/kWh of each zone's consumption mix
        out["prod_int"] = E / np.where(gtot > 1e-9, gtot, np.nan)[:, :, None]
        # Check of the rule in every zone and interval:
        #   intensity_n * (own production_n + imports_n) = own emissions_n + sum_m import_mn * intensity_m
        lhs = out["cons_int"] * T[:, :, None]
        rhs = E + np.einsum("tnm,tms->tns", Fin, out["cons_int"])
        scale = np.maximum(np.abs(lhs), 1.0)
        out["rule_residual"] = float(np.max(np.abs(lhs - rhs) / scale)) if lhs.size else 0.0
    return out


def pool_by_technology(G: np.ndarray, F: np.ndarray, targets: list[int]) -> np.ndarray:
    """Technology mix of the pools of several zones (t,K,C) in MW; sums to each zone's throughput.

    This is what the zone exports and consumes: own production plus all imports, each import
    carrying the pooled mix of the zone it came from.
    """
    t, N, C = G.shape
    Fin = np.transpose(F, (0, 2, 1))
    T = G.sum(axis=2) + Fin.sum(axis=2)
    A = np.eye(N)[None] - Fin / np.where(T > 1e-9, T, 1.0)[:, None, :]
    e = np.zeros((t, N, len(targets)))
    for k, n in enumerate(targets):
        e[:, n, k] = 1.0
    Y = _solve(np.transpose(A, (0, 2, 1)), e)          # (t,N,K)
    return np.einsum("tnk,tnc->tkc", Y, G)
