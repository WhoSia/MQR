#!/usr/bin/env python3
"""Exact binomial enumeration of Test C in the MQR 5.8 visibility note (2026-12-31).

Two simple worlds: p_low = 1/20 (retire optimal), p_high = 1/5 (preserve optimal).
A deterministic monotone rule on n i.i.d. labels preserves iff K >= k. Enumerates
n = 1..50, k = 0..n+1 in integer arithmetic (denominators 20**n, 5**n), and
cross-checks the qualifying tails with the float recurrence P0=(1-p)**n,
P(j+1)/P(j)=(n-j)p/((j+1)(1-p)).
"""
from __future__ import annotations

import json
import math
from fractions import Fraction
from math import comb

F = Fraction
ALPHA = F(1, 20)
LOW = (1, 20)   # p_low = 1/20, retire is optimal
HIGH = (1, 5)   # p_high = 1/5, preserve is optimal
MAX_N = 50
RECURRENCE_TOL = 1.5e-16
# Literals printed in research/mqr_58_question_directed_access_20261129.md (2026-12-31)
RECORDED = {"false_preserve": 0.03777617298977728, "false_retire": 0.04802721937073352, "n_minus_1_best_worst_error": 0.05467174034060148}

def tail_numerator(n: int, k: int, world, upper: bool) -> int:
    """Exact numerator over b**n of P(K >= k) (upper) or P(K < k) with p = a/b."""
    a, b = world
    js = range(max(k, 0), n + 1) if upper else range(0, min(k, n + 1))
    return sum(comb(n, j) * a**j * (b - a) ** (n - j) for j in js)


def tails(n: int, k: int, world):
    """(P(K >= k), P(K < k)) as exact Fractions for one world (a, b)."""
    den = world[1] ** n
    return (F(tail_numerator(n, k, world, True), den),
            F(tail_numerator(n, k, world, False), den))


def search(max_n: int = MAX_N):
    """All qualifying (n, k), the best worst error at every n, and pairs evaluated."""
    qualifying, best, pairs = [], {}, 0
    for n in range(1, max_n + 1):
        best_k, best_err = None, None
        for k in range(0, n + 2):
            fp = tails(n, k, LOW)[0]    # false preserve in the low world
            fr = tails(n, k, HIGH)[1]   # false retire in the high world
            err = max(fp, fr)
            pairs += 1
            if best_err is None or err < best_err:
                best_k, best_err = k, err
            if fp <= ALPHA and fr <= ALPHA:
                qualifying.append((n, k, fp, fr))
        best[n] = (best_k, best_err)
    return qualifying, best, pairs

def recurrence_tails(n: int, p: float, k: int):
    """Float recurrence for the same two tails; returns (P(K >= k), P(K < k))."""
    probs = [0.0] * (n + 1)
    probs[0] = (1.0 - p) ** n
    for j in range(n):
        probs[j + 1] = probs[j] * (n - j) * p / ((j + 1) * (1.0 - p))
    return sum(probs[k:]), sum(probs[:k])

def build_results() -> dict:
    qualifying, best, pairs = search()
    n_smallest = qualifying[0][0]
    fp = tails(n_smallest, 6, LOW)[0]
    fr = tails(n_smallest, 6, HIGH)[1]
    diffs = {"p_low_upper_tail": abs(recurrence_tails(n_smallest, 0.05, 6)[0] - float(fp)),
             "p_high_lower_tail": abs(recurrence_tails(n_smallest, 0.20, 6)[1] - float(fr))}
    n_prev = n_smallest - 1
    prev_k, prev_err = best[n_prev]
    exact = {"false_preserve": fp, "false_retire": fr, "n_minus_1_best_worst_error": prev_err}
    return {
        "alpha": str(ALPHA),
        "search": {"n": [1, MAX_N], "k": "0..n+1", "rule": "preserve iff K >= k", "pairs_evaluated": pairs},
        "qualifying": [{"n": n, "k": k, "false_preserve_float": float(fp), "false_retire_float": float(fr),
                        "false_preserve_exact": str(fp), "false_retire_exact": str(fr)}
                       for n, k, fp, fr in qualifying],
        "smallest_n": n_smallest,
        "thresholds_at_smallest_n": [k for n, k, _, _ in qualifying if n == n_smallest],
        "no_rule_below": all(n >= n_smallest for n, _, _, _ in qualifying),
        "n_minus_1": {"n": n_prev, "best_k": prev_k, "best_worst_error_float": float(prev_err),
                      "false_preserve_float": float(tails(n_prev, prev_k, LOW)[0]),
                      "false_retire_float": float(tails(n_prev, prev_k, HIGH)[1])},
        "recorded_decimals": RECORDED,
        "correctly_rounded_floats": {key: float(value) for key, value in exact.items()},
        "recorded_equals_double_rounded": {key: RECORDED[key] == float(value.numerator) / float(value.denominator)
                                           for key, value in exact.items()},
        "ulp_gap_to_correctly_rounded": {key: round((RECORDED[key] - float(value)) / math.ulp(float(value)))
                                         for key, value in exact.items()},
        "recurrence_cross_check": {"max_abs_diff": max(diffs.values()), "diffs": diffs,
                                   "tolerance": RECURRENCE_TOL,
                                   "within_tolerance": max(diffs.values()) <= RECURRENCE_TOL},
    }


if __name__ == "__main__":
    print(json.dumps(build_results(), indent=2))
