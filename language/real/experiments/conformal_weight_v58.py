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


def coverage(ratio, alpha=ALPHA, q=Q, r=R, p0=P0, p1=P1, n=N, n1=None):
    """Exact weighted split conformal coverage with weights (1, ratio); score = label y.

    Sums over multinomial counts in integers over one common denominator. With n1 given,
    conditions on the number of calibration points with X = 1. alpha <= 0 means the set
    is everything (coverage 1).
    """
    if ratio <= 0:
        raise ValueError("ratio must be positive")
    if alpha <= 0:
        return Fraction(1)
    if alpha >= 1:
        raise ValueError("alpha must lie in (0, 1)")
    p0, p1 = tuple(p0), tuple(p1)
    kk = len(p0)
    D = 1
    for f in (q, *p0, *p1):
        D = lcm(D, f.denominator)
    qn = int(q * D)
    b = ([int(x * D) for x in p0], [int(x * D) for x in p1])
    surv = ([0] * (kk + 1), [0] * (kk + 1))
    for x in (0, 1):
        for y in range(kk - 1, -1, -1):
            surv[x][y] = surv[x][y + 1] + b[x][y]
    Pn, Qr = ratio.numerator, ratio.denominator
    A, B = alpha.numerator, alpha.denominator
    n1s = range(n + 1) if n1 is None else (n1,)
    total = Fraction(0)
    for x in (0, 1):
        tx = r if x == 1 else 1 - r
        wx = Pn if x == 1 else Qr
        for y in range(kk):
            if b[x][y] == 0:
                continue
            g0, g1 = surv[0][y], surv[1][y]
            acc = 0
            for nn1 in n1s:
                pn1 = comb(n, nn1) * qn ** nn1 * (D - qn) ** (n - nn1)
                if pn1 == 0:
                    continue
                row1, _ = _binom_row(nn1, g1, D)
                _, suf0 = _binom_row(n - nn1, g0, D)
                rhs = A * (Pn * nn1 + Qr * (n - nn1) + wx)
                inner = 0
                for a in range(nn1 + 1):
                    if row1[a] == 0:
                        continue
                    rem = rhs - B * (Pn * a + wx)
                    cmin = rem // (B * Qr) + 1
                    if cmin <= 0:
                        inner += row1[a] * suf0[0]
                    elif cmin <= n - nn1:
                        inner += row1[a] * suf0[cmin]
                acc += pn1 * inner if n1 is None else inner
            den = D ** (2 * n) if n1 is None else D ** n
            total += tx * Fraction(b[x][y], D) * Fraction(acc, den)
    return total


