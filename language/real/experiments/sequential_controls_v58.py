#!/usr/bin/env python3
"""Controls and checks for sequential_challenge_v58 (Test E, 2026-12-31).

Negative control: the unadjusted one-sided exact level-1/20 binomial test re-run after every
label (stop preserve at the first n whose critical value is met, retire at the cap otherwise).
Also the exact worst-case E_p[N] over p = j/100, the smallest qualifying caps of the Wald band,
and the sequential Bayes-risk DP checked against the fixed-horizon Bayes risk (costless
sequential stopping cannot lower the minimax error at a given cap).
"""
from __future__ import annotations

import json
from fractions import Fraction
from math import comb

from sequential_challenge_v58 import A, ALPHA, CAP, F, P0, P1, band, lattice, majority, terminal


def naive(nmax):
    """Critical value of the exact upper tail P_0(K_n >= k) <= 1/20 for every n; no adjustment."""
    crit = {}
    for n in range(1, nmax + 1):
        for k in range(n + 1):
            if sum(F(comb(n, j)) * P0**j * (1 - P0) ** (n - j) for j in range(k, n + 1)) <= ALPHA:
                crit[n] = k
                break
    def act(n, k):
        return "preserve" if n and k >= crit[n] else "continue"
    return act, crit[nmax]


def worst_p_grid(nmax, c):
    """Exact argmax of E_p[N] over the rational grid p = j/100, j = 0..100."""
    e, j = max(((lattice(nmax, F(j, 100), band(c))[3], j) for j in range(101)), key=lambda t: t[0])
    return e, j


def bayes_fixed(M, lam):
    return sum(min(lam * F(comb(M, k)) * P0**k * (1 - P0) ** (M - k),
                   (1 - lam) * F(comb(M, k)) * P1**k * (1 - P1) ** (M - k)) for k in range(M + 1))


def bayes_seq(M, lam):
    """Exact finite-horizon sequential Bayes-risk DP (sampling is free)."""
    h = None
    for n in range(M, -1, -1):
        row = []
        for k in range(n + 1):
            lo = F(comb(n, k)) * P0**k * (1 - P0) ** (n - k)
            hi = F(comb(n, k)) * P1**k * (1 - P1) ** (n - k)
            q = lam * lo / (lam * lo + (1 - lam) * hi)
            if n == M:
                row.append(min(q, 1 - q))
            else:
                r = q * P0 + (1 - q) * P1
                row.append(min(q, 1 - q, r * h[k + 1] + (1 - r) * h[k]))
        h = row
    return h[0]


def cap_search():
    caps = {}
    for M in range(2, 200):
        if "opt" not in caps:
            mm, jm, gm, _, _, em0, em1 = terminal(M)
            if mm <= ALPHA:
                caps["opt"] = {"cap": M, "minimax_float": float(mm), "j": jm, "E0_float": float(em0), "E1_float": float(em1)}
        if "maj" not in caps:
            am, bm, em0, em1 = majority(M)
            if am <= ALPHA and bm <= ALPHA:
                caps["maj"] = {"cap": M, "alpha_float": float(am), "beta_float": float(bm), "E0_float": float(em0), "E1_float": float(em1)}
        if len(caps) == 2:
            break
    return caps


def build_results():
    act, kcap = naive(CAP)
    ep0, er0, w0, e0 = lattice(CAP, P0, act)
    _, er1, w1, e1 = lattice(CAP, P1, act)
    a = ep0 + sum(w0[kcap:])
    b = er1 + sum(w1[:kcap])
    grids = {}
    for name, M, c in (("cap49_band19", 49, A), ("cap49_c52", 49, F(52)), ("cap61_band19", 61, A), ("cap62_band19", 62, A)):
        e, j = worst_p_grid(M, c)
        grids[name] = {"E_float": float(e), "p": f"{j}/100"}
    cases = ((10, F(1, 3)), (10, F(1, 2)), (10, F(7, 10)), (49, F(1, 2)))
    return {
        "naive_peeking": {"nominal": str(ALPHA), "type1_float": float(a), "type2_float": float(b), "type1_exact": str(a), "inflation_ratio": float(a) / 0.05, "E0_float": float(e0), "E1_float": float(e1), "exceeds": a > ALPHA},
        "worst_E_p_grid_exact": grids,
        "min_qualifying_caps_wald_band": cap_search(),
        "seq_bayes_equals_fixed": {"cases": [[M, str(l)] for M, l in cases], "all_equal": all(bayes_seq(M, l) == bayes_fixed(M, l) for M, l in cases)},
    }


if __name__ == "__main__":
    print(json.dumps(build_results(), indent=2))
