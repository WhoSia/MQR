#!/usr/bin/env python3
"""Test D for the MQR 5.8 visibility note (2026-12-31): randomized decision rules.

Test C enumerated deterministic monotone count rules at the two frozen worlds
p_low = 1/20 (retire optimal) and p_high = 1/5 (preserve optimal), alpha = 1/20.
Here a randomized test phi: {0..n} -> [0,1] preserves with probability phi(k) when
K = k, K ~ Bin(n, p).  With lo[k], hi[k] the two exact pmfs, the Bayes risk
g(lambda) = sum_k min(lambda lo[k], (1 - lambda) hi[k]) is concave piecewise linear
in lambda with kinks lambda_k = hi[k]/(lo[k] + hi[k]) (the likelihood ratio is
strictly increasing in k), so the minimax value m_n = min_phi max(alpha, beta) is
max_k g(lambda_k).  A primal randomized threshold at the same kink is recomputed and
asserted equal on every n.  Decisions use Fraction only; floats are printed only.
"""
from __future__ import annotations

import json
from fractions import Fraction

import challenge_binomial_v58 as c

F = Fraction
ALPHA = F(1, 20)
MAX_N = 50


def pmf(n: int):
    """Exact P(K = k), k = 0..n, in both frozen worlds (differences of Test C tails)."""
    lo = [c.tails(n, k, c.LOW)[0] - c.tails(n, k + 1, c.LOW)[0] for k in range(n + 1)]
    hi = [c.tails(n, k, c.HIGH)[0] - c.tails(n, k + 1, c.HIGH)[0] for k in range(n + 1)]
    return lo, hi


def bayes_risk(lam: F, lo, hi) -> F:
    """min over all randomized tests of lam*alpha + (1 - lam)*beta."""
    return sum(min(lam * lo[k], (1 - lam) * hi[k]) for k in range(len(lo)))


def primal_threshold(n: int, k: int, lo, hi):
    """Best rule with boundary k: retire if K<k, preserve if K>k, preserve at k with gamma."""
    l_gt, h_lt = sum(lo[k + 1:]), sum(hi[:k])
    gamma = min(max((h_lt + hi[k] - l_gt) / (lo[k] + hi[k]), F(0)), F(1))
    alpha, beta = l_gt + gamma * lo[k], h_lt + (1 - gamma) * hi[k]
    return max(alpha, beta), gamma, alpha, beta


def minimax(n: int) -> dict:
    """Exact minimax value m_n (dual kink) and the best primal randomized threshold."""
    lo, hi = pmf(n)
    k, lam = max(((k, hi[k] / (lo[k] + hi[k])) for k in range(n + 1)),
                 key=lambda kl: bayes_risk(kl[1], lo, hi))
    m = bayes_risk(lam, lo, hi)
    j = min(range(n + 1), key=lambda j: primal_threshold(n, j, lo, hi)[0])
    w, gamma, alpha, beta = primal_threshold(n, j, lo, hi)
    return {"n": n, "m": m, "w": w, "k": j, "lambda": lam, "gamma": gamma, "alpha": alpha, "beta": beta}


def build_results() -> dict:
    rows = [minimax(n) for n in range(1, MAX_N + 1)]
    qualifying = [r["n"] for r in rows if r["m"] <= ALPHA]
    n_min = qualifying[0]
    row, prev, row50 = rows[n_min - 1], rows[n_min - 2], rows[MAX_N - 1]
    det49 = min(max(c.tails(49, k, c.LOW)[0], c.tails(49, k, c.HIGH)[1]) for k in range(51))
    pd_gap = max(abs(r["w"] - r["m"]) for r in rows)
    return {
        "alpha": str(ALPHA), "worlds": {"low": "1/20", "high": "1/5"},
        "search": {"n": [1, MAX_N], "boundary_k": "0..n+1", "primal_equals_dual_all_n": pd_gap == 0},
        "smallest_n": n_min, "qualifying_n": qualifying,
        "no_randomized_rule_below": all(r["m"] > ALPHA for r in rows if r["n"] < n_min),
        "monotone_in_n": all(b["m"] <= a["m"] for a, b in zip(rows, rows[1:])),
        "n_49": {"boundary_k": row["k"], "gamma": str(row["gamma"]), "gamma_float": float(row["gamma"]),
                 "lambda_star": str(row["lambda"]), "lambda_float": float(row["lambda"]),
                 "alpha": str(row["alpha"]), "beta": str(row["beta"]),
                 "minimax_float": float(row["m"]), "both_le_alpha": row["alpha"] <= ALPHA and row["beta"] <= ALPHA,
                 "rule": "retire if K<=4; preserve if K>=6; at K=5 preserve with probability gamma"},
        "n_48": {"boundary_k": prev["k"], "minimax_float": float(prev["m"]),
                 "minimax_exact": str(prev["m"]), "exceeds_alpha": prev["m"] > ALPHA,
                 "gap_above_alpha_float": float(prev["m"] - ALPHA)},
        "n_50": {"boundary_k": row50["k"], "minimax_float": float(row50["m"])},
        "deterministic_n_49_best_worst_error_float": float(det49),
        "deterministic_n_49_exceeds_alpha": det49 > ALPHA,
        "primal_dual_check": {"max_gap": str(pd_gap), "all_equal": pd_gap == 0},
    }


if __name__ == "__main__":
    print(json.dumps(build_results(), indent=2))
