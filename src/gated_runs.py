"""One realization of the Fig. 3(a) ER sweep, with a choice of Laplacian.

The model calls come from third_party/gnc_core.py (MIT, Gated-Network-Credence
@ e9c458d). The realization loop mirrors run_trends.py at the same commit so the
seeds and the paired design match the authors' run; sample_tau_delta_shared is
copied from that file under its MIT license.

Prints one JSON object on stdout.
"""

import argparse
import json
import os
import sys
import time

import numpy as np
import scipy.sparse as sp

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "third_party"))

from gnc_core import (  # noqa: E402
    apply_prestige_bias,
    build_A_IN,
    count_cabals,
    degree_biased_seeding,
    erdos_renyi_undirected,
    gated_laplacian,
    mean_belief_weights,
    net_trust_uncertainty,
    potential_relationships,
)

POINTS = {"E": (0.2, 0.8), "F": (-0.8, 0.0)}
RHO_VALUES = [-1.0, -0.7, -0.4, -0.01]
PS_VALUES = [0.05, 0.10, 0.40, 0.60, 0.80, 1.00]
X_VALUES = [0.05, 0.10, 0.15, 0.20]
SIGMA = 0.05
B_MAX = 5.0
BASE_SEED = 20260819
SETTLED_TOL = 1e-6
HORIZON = {"unnormalized": 10.0, "row": 40.0}
HUB_FRACTION = 0.20


def sample_tau_delta_shared(tau_base, rho, sigma, rng):
    tau = np.asarray(tau_base, dtype=float)
    mu = rho * (tau - 0.5) + 0.5
    delta = np.empty(tau.size)
    pending = np.arange(tau.size)
    while pending.size:
        cand = mu[pending] + rng.normal(0.0, sigma, pending.size)
        ok = (cand >= 0.0) & (cand <= 1.0)
        delta[pending[ok]] = cand[ok]
        pending = pending[~ok]
    return tau, delta


def row_normalized_laplacian(A_IN):
    """L = I - D_row^{-1} A_IN on rows with at least one admitted source; zero rows stay zero."""
    k_row = np.asarray(A_IN.sum(axis=1)).ravel()
    has = k_row > 0
    inv = np.zeros_like(k_row)
    inv[has] = 1.0 / k_row[has]
    return (sp.diags(has.astype(float)) - sp.diags(inv) @ A_IN).tocsr()


def laplacian(A_IN, kind):
    if kind == "unnormalized":
        return gated_laplacian(A_IN)
    if kind == "row":
        return row_normalized_laplacian(A_IN)
    raise ValueError(kind)


def run(rid, points, kinds, rho_keep, n_nodes=5000, p_edge=0.01):
    t0 = time.time()
    ss = np.random.SeedSequence([BASE_SEED, rid])
    ss_graph, ss_beliefs, ss_trust, ss_prestige = ss.spawn(4)
    u, v, deg = erdos_renyi_undirected(n_nodes, p_edge, np.random.default_rng(ss_graph))
    recv, src, indptr = potential_relationships(u, v, n_nodes)
    n_pairs = recv.size

    b_init = np.random.default_rng(ss_beliefs).uniform(-B_MAX, B_MAX, n_nodes)
    b0 = {x: degree_biased_seeding(b_init, deg, x) for x in X_VALUES}

    rng_t = np.random.default_rng(ss_trust)
    tau_base = rng_t.uniform(0.0, 1.0, n_pairs)
    rng_p = np.random.default_rng(ss_prestige)
    eta = rng_p.random(n_pairs)
    tiebreak = rng_p.random(n_pairs)

    hub_cut = np.quantile(deg, 1.0 - HUB_FRACTION)
    is_hub = deg >= hub_cut
    hub_src = is_hub[src]

    cells = []
    for rho in RHO_VALUES:
        # every rho is drawn in the authors' order so the rejection stream matches theirs
        tau, delta = sample_tau_delta_shared(tau_base, rho, SIGMA, rng_t)
        if rho not in rho_keep:
            continue
        for ps in PS_VALUES:
            t, d = apply_prestige_bias(tau, delta, src, indptr, deg, ps, eta, tiebreak, norm_mode="rank")
            T, U = net_trust_uncertainty(t, d)
            for point in points:
                TT, UT = POINTS[point]
                admitted = (T >= TT) & (U <= UT)
                A_IN = build_A_IN(recv, src, T, U, TT, UT, n_nodes)
                K = count_cabals(A_IN)
                hub_admit = float(admitted[hub_src].mean())
                other_admit = float(admitted[~hub_src].mean())
                for kind in kinds:
                    L = laplacian(A_IN, kind)
                    horizon = HORIZON[kind]
                    w, w2 = mean_belief_weights(L, horizon, also_at=2.0 * horizon)
                    b_star, drift = {}, 0.0
                    for x in X_VALUES:
                        m1 = float(w @ b0[x]) / n_nodes
                        b_star[f"{x:g}"] = m1
                        drift = max(drift, abs(float(w2 @ b0[x]) / n_nodes - m1))
                    cells.append({
                        "point": point, "laplacian": kind, "rho": rho, "ps": ps,
                        "b_star": b_star, "K": int(K), "settled": bool(drift < SETTLED_TOL),
                        "drift": drift, "n_admitted": int(A_IN.nnz),
                        "hub_weight_share": float(w[is_hub].sum() / w.sum()),
                        "hub_source_admit_rate": hub_admit,
                        "other_source_admit_rate": other_admit,
                    })
    return {"realization_id": rid, "N": n_nodes, "p_edge": p_edge, "hub_fraction": HUB_FRACTION,
            "seconds": round(time.time() - t0, 2), "cells": cells}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--rid", type=int, required=True)
    ap.add_argument("--points", default="E,F")
    ap.add_argument("--laplacians", default="unnormalized")
    ap.add_argument("--rho", default="-0.4")
    ap.add_argument("--n", type=int, default=5000)
    ap.add_argument("--p", type=float, default=0.01)
    a = ap.parse_args(argv)
    out = run(a.rid, a.points.split(","), a.laplacians.split(","),
              [float(r) for r in a.rho.split(",")], a.n, a.p)
    json.dump(out, sys.stdout)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
