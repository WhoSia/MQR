#!/usr/bin/env python3
"""MQR 5.8 lane C (2027-01-02): binary MNAR odds-ratio sensitivity bounds and the pooled-table breach.

Question: under the stratum-conditional marginal sensitivity model MSM(Lambda) of Tan (2006)
and Zhao, Small & Bhattacharya (2019), the selection odds ratio
    OR_x = [P(R=1|Y=1,X=x)/P(R=0|Y=1,X=x)] / [P(R=1|Y=0,X=x)/P(R=0|Y=0,X=x)]
lies in [1/Lambda, Lambda] within every covariate stratum x. What is the sharp interval for
the marginal prevalence theta = P(Y=1), and is the pooled two-by-two shortcut -- plugging the
marginal missingness pi_bar and complete-case rate q_bar into the binary sharp-bound formula
with the same Lambda -- a valid bound? And when is an observed complete-case ranking of two
arms robust to MSM(Lambda) (dominance breakdown Lambda*)?

Protocol (fixed before the numbers): covariate X in {0, 1} with known P(X=1) = rho. In stratum
x the observed data give pi_x = P(R=1|X=x) and q_x = P(Y=1|R=1,X=x); write u_x = P(Y=1,R=0|X=x)
in [0, 1-pi_x]. Then theta_x = pi_x q_x + u_x and OR_x = q_x (1-pi_x-u_x)/((1-q_x) u_x). Both
MSM inequalities are linear in u_x and give
    u_x in [ q_x(1-pi_x)/(Lambda(1-q_x)+q_x),  Lambda q_x(1-pi_x)/(Lambda q_x+1-q_x) ],
so the stratum sharp bounds are theta_x^- = pi_x q_x + u_x^- and theta_x^+ = pi_x q_x + u_x^+,
and the marginal sharp interval is the rho-weighted average of the stratum intervals (attained
at the extremal laws). Headline design: rho = 1/3, (pi_0, q_0) = (1/10, 1/10),
(pi_1, q_1) = (9/10, 9/10), Lambda = 2. Every number is an exact Fraction; no sampling.
"""
from __future__ import annotations

import json
from fractions import Fraction
from itertools import product
from math import isqrt, lcm

RHO = Fraction(1, 3)
HEAD_STRATA = ((Fraction(1, 10), Fraction(1, 10)), (Fraction(9, 10), Fraction(9, 10)))
LAMBDA = Fraction(2)
GRID = tuple(Fraction(k, 10) for k in range(1, 10))
LAMBDAS = (Fraction(1), Fraction(2), Fraction(3), Fraction(5), Fraction(10), Fraction(100))
SCAN_RHO = Fraction(1, 2)
QUARTER = (Fraction(1, 4), Fraction(1, 2), Fraction(3, 4))
ARM_A = (Fraction(1, 4), Fraction(3, 4))
ARM_B = (Fraction(1, 4), Fraction(1, 4))
TESTS_BEFORE = 589
TESTS_AFTER = 605
SKIPPED = 5


def odds(p):
    """Odds p/(1-p) for a probability strictly inside (0, 1)."""
    if not 0 < p < 1:
        raise ValueError("odds needs a probability in (0, 1)")
    return p / (1 - p)


def theta_bounds(lam, pi, q):
    """Sharp stratum bounds (theta^-, theta^+) for a binary outcome under MSM(lam).

    With observed pi = P(R=1) and q = P(Y=1|R=1), the unobserved mass u = P(Y=1,R=0) lies in
    [u^-, u^+] (see missing_bounds) and theta = pi*q + u.
    """
    if lam < 1:
        raise ValueError("Lambda must be >= 1")
    if not (0 < pi < 1 and 0 < q < 1):
        raise ValueError("pi and q must lie strictly inside (0, 1)")
    lo = pi * q + q * (1 - pi) / (lam * (1 - q) + q)
    hi = pi * q + lam * q * (1 - pi) / (lam * q + 1 - q)
    return lo, hi


def missing_bounds(lam, pi, q):
    """The MSM(lam) interval [u^-, u^+] for u = P(Y=1,R=0): OR = lam at u^- and 1/lam at u^+."""
    if lam < 1:
        raise ValueError("Lambda must be >= 1")
    if not (0 < pi < 1 and 0 < q < 1):
        raise ValueError("pi and q must lie strictly inside (0, 1)")
    return (q * (1 - pi) / (lam * (1 - q) + q),
            lam * q * (1 - pi) / (lam * q + 1 - q))


def selection_or(pi, q, u):
    """Odds ratio of the stratum two-by-two table (cells 11, 10, 01, 00); None if degenerate."""
    if u < 0 or u > 1 - pi:
        raise ValueError("u must lie in [0, 1-pi]")
    p11, p10, p00 = pi * q, pi * (1 - q), 1 - pi - u
    if u == 0 or p10 == 0:
        return None
    return (p11 * p00) / (p10 * u)


def selection_or_bayes(pi, q, u):
    """Independent re-derivation: odds(P(R=1|Y=1)) / odds(P(R=1|Y=0)) by Bayes' rule."""
    theta = pi * q + u
    if u == 0 or theta == 0 or theta == 1:
        return None
    return odds(pi * q / theta) / odds(pi * (1 - q) / (1 - theta))


def extremal_law(lam, pi, q, upper):
    """The two-by-two stratum law attaining theta^+ (upper=True) or theta^- (upper=False)."""
    u_lo, u_hi = missing_bounds(lam, pi, q)
    u = u_hi if upper else u_lo
    return {"u": u, "theta": pi * q + u, "or": selection_or(pi, q, u),
            "or_bayes": selection_or_bayes(pi, q, u),
            "cells": {"11": pi * q, "10": pi * (1 - q), "01": u, "00": 1 - pi - u}}


def marginals(strata, rho):
    """Pooled (pi_bar, q_bar) of the marginal two-by-two table when X has P(X=1) = rho."""
    (p0, q0), (p1, q1) = strata
    pi_bar = (1 - rho) * p0 + rho * p1
    return pi_bar, ((1 - rho) * p0 * q0 + rho * p1 * q1) / pi_bar


def stratified_bounds(strata, rho, lam):
    """Sharp marginal interval: the rho-weighted average of the stratum intervals."""
    (p0, q0), (p1, q1) = strata
    lo0, hi0 = theta_bounds(lam, p0, q0)
    lo1, hi1 = theta_bounds(lam, p1, q1)
    return (1 - rho) * lo0 + rho * lo1, (1 - rho) * hi0 + rho * hi1


def pooled_bounds(strata, rho, lam):
    """The pooled-table shortcut: theta_bounds(lam, pi_bar, q_bar) with the same Lambda."""
    pi_bar, q_bar = marginals(strata, rho)
    return theta_bounds(lam, pi_bar, q_bar)


def manski_bounds(strata, rho):
    """Worst-case (no selection assumption) bounds: the Lambda -> infinity limit of both rules."""
    (p0, q0), (p1, q1) = strata
    lo = (1 - rho) * p0 * q0 + rho * p1 * q1
    hi = (1 - rho) * (p0 * q0 + 1 - p0) + rho * (p1 * q1 + 1 - p1)
    return lo, hi


def classify(strata, rho, lam):
    """Compare the pooled shortcut with the sharp stratified interval.

    Returns ('invalid', gap) when the pooled interval misses admissible theta, ('loose', gap)
    when the pooled interval strictly contains the sharp interval, ('exact', 0) otherwise.
    """
    s = stratified_bounds(strata, rho, lam)
    p = pooled_bounds(strata, rho, lam)
    if s[1] > p[1] or s[0] < p[0]:
        return "invalid", max(s[1] - p[1], p[0] - s[0])
    if p[0] < s[0] or p[1] > s[1]:
        return "loose", max(s[0] - p[0], p[1] - s[1])
    return "exact", Fraction(0)


def envelope_bounds(strata, rho, lam):
    """Naive envelope [min_x theta_x^-, max_x theta_x^+]: valid, not attained by any mixture."""
    (p0, q0), (p1, q1) = strata
    lo = min(theta_bounds(lam, p0, q0)[0], theta_bounds(lam, p1, q1)[0])
    hi = max(theta_bounds(lam, p0, q0)[1], theta_bounds(lam, p1, q1)[1])
    return lo, hi


def implied_marginal_or(strata, rho, lam):
    """Range of the pooled-table odds ratio over admissible laws (min, max).

    The pooled table has P(Y=1,R=1) = A, P(Y=0,R=1) = B and P(Y=1,R=0) = W; OR = A(1-pi_bar-W)/(B W)
    decreases in W, so its extremes sit at W^- and W^+ (sums of the stratum u bounds).
    """
    (p0, q0), (p1, q1) = strata
    pi_bar, _ = marginals(strata, rho)
    a = (1 - rho) * p0 * q0 + rho * p1 * q1
    b = pi_bar - a
    u0 = missing_bounds(lam, p0, q0)
    u1 = missing_bounds(lam, p1, q1)
    w_lo = (1 - rho) * u0[0] + rho * u1[0]
    w_hi = (1 - rho) * u0[1] + rho * u1[1]
    return a * (1 - pi_bar - w_hi) / (b * w_hi), a * (1 - pi_bar - w_lo) / (b * w_lo)


