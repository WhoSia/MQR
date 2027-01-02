#!/usr/bin/env python3
"""MQR 5.8 lane B (2027-01-02): weighted split conformal under estimated likelihood ratios.

Question: under covariate shift with a KNOWN likelihood ratio w(x) = dP_test/dP_cal(x),
weighted split conformal prediction (Tibshirani et al. 2019) covers at least 1 - alpha in
finite samples. What is the exact finite-sample coverage when the weights actually used
are w~ != w -- estimated from finite pilot samples, clipped, or shrunk toward uniform --
and which corrections restore a finite-sample guarantee?

Protocol (fixed before the numbers): binary covariate X in {0, 1} with P_cal(X=1) = 1/4
and P_test(X=1) = 3/4, so the true weight ratio is w(1)/w(0) = 9. The label Y in
{0, ..., 23} is the nonconformity score (higher = less conforming), Y|X=0 uniform on
{0, ..., 11}, Y|X=1 uniform on {12, ..., 23}, the same conditional law under test. With n
calibration points and weight ratio rho = w~(1)/w~(0) (weights only matter up to scale),
the weighted conformal set at x contains y iff
  (sum_i w~(X_i) 1{Y_i >= y} + w~(x)) / (sum_i w~(X_i) + w~(x)) > alpha,
with alpha = 1/4. Falsifier: an exact coverage below 1 - alpha = 3/4 for a rule with
w~ != w, or any cell violating the TV-gap bound coverage >= 1 - alpha - TV(Q, Q~).
Every probability is an exact Fraction summed over integer multinomial counts; no sampling.
"""
from __future__ import annotations

import json
from fractions import Fraction
from functools import lru_cache
from math import comb, lcm

Q = Fraction(1, 4)
R = Fraction(3, 4)
ALPHA = Fraction(1, 4)
N = 24
K = 24
P0 = tuple(Fraction(1, 12) for _ in range(12)) + (Fraction(0),) * 12
P1 = (Fraction(0),) * 12 + tuple(Fraction(1, 12) for _ in range(12))
TRUE_RATIO = Fraction(9)
CAPS = (Fraction(1, 3), Fraction(1, 2), Fraction(2, 3), Fraction(1),
        Fraction(4, 3), Fraction(3, 2), Fraction(2), Fraction(3))
MIXTURES = tuple(Fraction(i, 8) for i in range(9))
PILOTS = (2, 3, 4, 8, 16)
BETA = Fraction(1, 20)
GRID = 200


@lru_cache(maxsize=None)
def _binom_row(nn, g, D):
    """Integer numerators over D**nn of Bin(nn, g/D) and their suffix sums."""
    row = [comb(nn, k) * g ** k * (D - g) ** (nn - k) for k in range(nn + 1)]
    suffix = row + [0]
    for k in range(nn, -1, -1):
        suffix[k] += suffix[k + 1]
    return tuple(row), tuple(suffix)


