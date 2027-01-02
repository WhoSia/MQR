#!/usr/bin/env python3
"""MQR 5.8 lane F (2027-01-02): minimal exact counterexamples to two evidence-combination claims.

Claim A (pooling, Simpson 1951). A 2x2x2 table has two strata; in stratum i the treated arm
shows a successes in a+b trials and the control arm c successes in c+d trials. Claim: if the
treated rate is strictly higher in every stratum, it is strictly higher in the pooled table.
A stratum favours treated iff a*d > b*c, and the pooled table ties or reverses the claim when
A*D <= B*C for the summed counts A = a1+a2, B = b1+b2, C = c1+c2, D = d1+d2.

Claim B (conjunctive evidence). Two binary observations X1, X2 and a hypothesis H. Each
observation confirms H when its likelihood ratio exceeds one, P(X_i=1|H) > P(X_i=1|not-H).
Claim: the conjunction (X1=1, X2=1) then also has likelihood ratio > 1 -- what the product
rule LR(X1,X2) = LR(X1) LR(X2) gives under conditional independence given H and not-H.

Protocol fixed before the numbers: exact integer counts and exact Fractions, no sampling.
A stratum table is (a, b, c, d) = treated successes, treated failures, control successes,
control failures; totals are scanned exhaustively from the smallest upward, with and without
the requirement that all four cells are strictly positive. A conditional law of (X1, X2) is
the 2x2 count tuple (n00, n01, n10, n11) under a common total N for H and not-H; p1 = P(X1=1),
p2 = P(X2=1), q = P(X1=1, X2=1). A falsifier of claim B has p1(H) > p1(not-H),
p2(H) > p2(not-H) and q(H) < q(not-H); a zero denominator with a positive numerator counts as
an infinite likelihood ratio (still > 1).
"""
from __future__ import annotations

import json
from fractions import Fraction
from functools import lru_cache
from itertools import combinations
from math import lcm

BASE_COMMIT = "7c50e3fa281740f8c50e6052719fc0d4831faadb"
TESTS_BEFORE = 605
TESTS_AFTER = 0
SKIPPED = 5

# Headline minimal witnesses: stratum tables are (a, b, c, d); laws are (n00, n01, n10, n11).
A_TIE_MIN = ((1, 0, 2, 1), (1, 2, 0, 1))
A_REVERSAL_MIN = ((1, 0, 2, 1), (1, 3, 0, 1))
A_POS_TIE_MIN = ((2, 1, 3, 2), (2, 3, 1, 2))
A_POS_REVERSAL_MIN = ((2, 1, 3, 2), (2, 5, 1, 3))
B_SUPPORT_MIN = ((0, 2, 2, 0), (3, 0, 0, 1))
B_POSITIVE_MIN = ((1, 3, 3, 1), (4, 1, 1, 2))
ATOMS = ((0, 0), (0, 1), (1, 0), (1, 1))


# --------------------------------------------------------------------------- claim A: pooling

@lru_cache(maxsize=None)
def stratum_tables(total, positive=False):
    """All (a, b, c, d) with total counts, both arms non-empty (all cells > 0 if positive)."""
    low = 1 if positive else 0
    out = []
    for a in range(low, total + 1):
        for b in range(low, total + 1 - a):
            for c in range(low, total + 1 - a - b):
                d = total - a - b - c
                if d >= low and a + b >= 1 and c + d >= 1:
                    out.append((a, b, c, d))
    return tuple(out)


def stratum_rate_diff(table):
    """Treated rate minus control rate in one stratum as an exact Fraction."""
    a, b, c, d = table
    if a < 0 or b < 0 or c < 0 or d < 0 or a + b < 1 or c + d < 1:
        raise ValueError("stratum table needs non-negative counts and two non-empty arms")
    return Fraction(a * d - b * c, (a + b) * (c + d))


@lru_cache(maxsize=None)
def favorable_strata(total, positive=False):
    """Stratum tables of the given total in which the treated rate is strictly higher."""
    return tuple(t for t in stratum_tables(total, positive) if t[0] * t[3] - t[1] * t[2] > 0)


def pool(tables):
    """Sum stratum tables cell by cell (the pooled 2x2 table)."""
    return tuple(sum(t[i] for t in tables) for i in range(4))


def pooled_rate_diff(tables):
    """Treated minus control rate in the pooled table."""
    return stratum_rate_diff(pool(tables))


def pooled_cross(strata):
    """Sign carrier of the pooled rate difference: A*D - B*C for the summed table."""
    t1, t2 = strata
    return (t1[0] + t2[0]) * (t1[3] + t2[3]) - (t1[1] + t2[1]) * (t1[2] + t2[2])
