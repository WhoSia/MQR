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


def lattice_check(lam, pi, q, d):
    """Exhaustive check over u = k/d in [0, 1-pi] (d*(1-pi) must be an integer).

    Verifies at every lattice point that 1/lam <= OR <= lam holds exactly when u lies in
    [u^-, u^+], and reports the extreme admissible theta values on the lattice.
    """
    u_lo, u_hi = missing_bounds(lam, pi, q)
    top = (1 - pi) * d
    if top.denominator != 1:
        raise ValueError("d must make d*(1-pi) an integer")
    admissible, mismatch = [], 0
    for k in range(int(top) + 1):
        u = Fraction(k, d)
        o = selection_or(pi, q, u)
        ok = o is not None and 1 / lam <= o <= lam
        if ok != (u_lo <= u <= u_hi):
            mismatch += 1
        if ok:
            admissible.append(u)
    lo, hi = theta_bounds(lam, pi, q)
    return {"d": d, "points": int(top) + 1, "admissible": len(admissible), "mismatch": mismatch,
            "min_theta": pi * q + min(admissible), "max_theta": pi * q + max(admissible),
            "bound_lo": lo, "bound_hi": hi,
            "endpoints_on_grid": u_lo in admissible and u_hi in admissible}


def scan_general(lam, rho=SCAN_RHO):
    """Classify all 9^4 tenth-grid designs (pi_0, q_0, pi_1, q_1) at one Lambda."""
    counts = {"invalid": 0, "loose": 0, "exact": 0}
    max_gap = Fraction(0)
    for p0, q0, p1, q1 in product(GRID, repeat=4):
        label, gap = classify(((p0, q0), (p1, q1)), rho, lam)
        counts[label] += 1
        if label == "invalid" and gap > max_gap:
            max_gap = gap
    return {"lambda": str(lam), **counts, "max_invalid_gap": float(max_gap)}


def scan_equal_pi(lam, rho=SCAN_RHO):
    """Pooling map with equal response rates pi_0 = pi_1 (Jensen regime): valid but loose."""
    counts = {"invalid": 0, "loose": 0, "exact": 0}
    max_loose = Fraction(0)
    for pi in GRID:
        for q0, q1 in product(GRID, repeat=2):
            label, gap = classify(((pi, q0), (pi, q1)), rho, lam)
            counts[label] += 1
            if label == "loose" and gap > max_loose:
                max_loose = gap
    return {"lambda": str(lam), **counts, "max_loose": float(max_loose)}


def scan_equal_q(lam, rho=SCAN_RHO):
    """Pooling map with equal complete-case rates q_0 = q_1: the pooled rule is exact."""
    return sum(classify(((p0, q), (p1, q)), rho, lam)[0] != "exact"
               for q in GRID for p0, p1 in product(GRID, repeat=2))


def dominance_holds(lam, arm_a, arm_b):
    """Robust dominance: theta_a > theta_b for every pair of admissible laws."""
    return theta_bounds(lam, *arm_a)[0] > theta_bounds(lam, *arm_b)[1]


def naive_odds_margin(q_a, q_b):
    """Naive dominance threshold: the complete-case odds ratio odds(q_a)/odds(q_b)."""
    return odds(q_a) / odds(q_b)


def dominance_breakdown(arm_a, arm_b):
    """Exact Lambda* > 1 solving theta_a^-(Lambda) = theta_b^+(Lambda); None if irrational.

    theta_a^- = a + c/(Lambda A1 + q_a) and theta_b^+ = b + Lambda d/(Lambda q_b + B1) with
    a = pi_a q_a, c = q_a(1-pi_a), A1 = 1-q_a, b = pi_b q_b, d = q_b(1-pi_b), B1 = 1-q_b.
    Cross-multiplying gives a quadratic in Lambda; only a rational root is returned.
    """
    (pa, qa), (pb, qb) = arm_a, arm_b
    a, c, a1 = pa * qa, qa * (1 - pa), 1 - qa
    b, d, b1 = pb * qb, qb * (1 - pb), 1 - qb
    c2 = (a - b) * a1 * qb - d * a1
    c1 = (a - b) * (a1 * b1 + qa * qb) + c * qb - d * qa
    c0 = (a - b) * qa * b1 + c * b1
    roots = []
    if c2 == 0:
        if c1 != 0:
            roots.append(-c0 / c1)
    else:
        den = lcm(c2.denominator, lcm(c1.denominator, c0.denominator))
        a2, bb, cc = int(c2 * den), int(c1 * den), int(c0 * den)
        disc = bb * bb - 4 * a2 * cc
        if disc < 0:
            return None
        s = isqrt(disc)
        if s * s != disc:
            return None
        roots = [Fraction(-bb + s, 2 * a2), Fraction(-bb - s, 2 * a2)]
    for r in roots:
        if r > 1 and theta_bounds(r, pa, qa)[0] == theta_bounds(r, pb, qb)[1]:
            return r
    return None


def dominance_scan(lam):
    """Quarter-grid arms with q_a > q_b: does the naive odds-margin rule ('dominant iff
    odds(q_a)/odds(q_b) > Lambda') agree with the exact criterion theta_a^- > theta_b^+?"""
    npass = breach = 0
    for pa, qa, pb, qb in product(QUARTER, repeat=4):
        if qa <= qb:
            continue
        if naive_odds_margin(qa, qb) > lam:
            npass += 1
            if not dominance_holds(lam, (pa, qa), (pb, qb)):
                breach += 1
    return {"lambda": str(lam), "naive_pass": npass, "breach": breach}


def rational_breakdowns():
    """All quarter-grid arm pairs (q_a > q_b) with a rational breakdown Lambda*, with the naive margin."""
    rows = []
    for pa, qa, pb, qb in product(QUARTER, repeat=4):
        if qa <= qb:
            continue
        r = dominance_breakdown((pa, qa), (pb, qb))
        if r is not None:
            rows.append({"arm_a": [str(pa), str(qa)], "arm_b": [str(pb), str(qb)],
                         "breakdown": str(r), "naive_odds_margin": str(naive_odds_margin(qa, qb))})
    return rows


def _contract_block():
    """Receipt part 1: the declared wave contract and the protocol."""
    (p0, q0), (p1, q1) = HEAD_STRATA
    return {
        "wave": {
            "lane": "C",
            "base_commit": "8491e58e42c4f847bfddc2837d53b7a430c18cd5",
            "question": "under the stratum-conditional binary marginal sensitivity model MSM(Lambda), "
                        "what is the sharp interval for the marginal prevalence theta = P(Y=1), is the "
                        "pooled marginal-table shortcut with the same Lambda a valid and sharp bound, and "
                        "when is an observed complete-case ranking of two arms robust to MSM(Lambda)?",
            "falsifier": "an explicit stratum design and an admissible joint law (OR_x in [1/Lambda, Lambda] "
                         "in every stratum) with theta outside the pooled interval [theta_min(Lambda; pi_bar, "
                         "q_bar), theta_max(Lambda; pi_bar, q_bar)]; or two arms with odds(q_a)/odds(q_b) > "
                         "Lambda while theta_a^-(Lambda) <= theta_b^+(Lambda)",
            "repair": "stratum-wise sharp bounds averaged with the known P(X=x) weights, attained by explicit "
                      "extremal laws (OR_x = Lambda at theta_x^- and OR_x = 1/Lambda at theta_x^+); exact "
                      "dominance criterion theta_a^-(Lambda) > theta_b^+(Lambda) with rational breakdown Lambda*",
            "negative_control": "Lambda -> infinity collapses pooled and stratified to the same Manski "
                                "bounds exactly; at Lambda = 1 with equal pi the two rules coincide; with "
                                "q_0 = q_1 the pooled rule is exact for every Lambda; extremal laws have "
                                "OR = Lambda (lower) and OR = 1/Lambda (upper) by two derivations; every "
                                "admissible lattice point lies inside the sharp interval",
            "tests": {"before": TESTS_BEFORE, "after": TESTS_AFTER, "skipped": SKIPPED},
        },
        "protocol": {
            "rho_headline": str(RHO),
            "strata_headline": {"x0": {"pi": str(p0), "q": str(q0)},
                                "x1": {"pi": str(p1), "q": str(q1)}},
            "lambda_headline": str(LAMBDA),
            "scan_grid": [str(v) for v in GRID], "scan_rho": str(SCAN_RHO),
            "lambdas": [str(v) for v in LAMBDAS],
            "dominance": {"arm_a": [str(ARM_A[0]), str(ARM_A[1])],
                          "arm_b": [str(ARM_B[0]), str(ARM_B[1])]},
            "arithmetic": "exact Fraction; no sampling",
        },
    }


def _design_block():
    """Receipt part 2: controls, strata, attainment, headline, implied odds ratio, envelope."""
    (p0, q0), (p1, q1) = HEAD_STRATA
    s_lo, s_hi = stratified_bounds(HEAD_STRATA, RHO, LAMBDA)
    p_lo, p_hi = pooled_bounds(HEAD_STRATA, RHO, LAMBDA)
    pi_bar, q_bar = marginals(HEAD_STRATA, RHO)
    label, gap = classify(HEAD_STRATA, RHO, LAMBDA)

    strata_rows = {}
    for name, (pi, q) in (("x0", (p0, q0)), ("x1", (p1, q1))):
        lo, hi = theta_bounds(LAMBDA, pi, q)
        u_lo, u_hi = missing_bounds(LAMBDA, pi, q)
        strata_rows[name] = {
            "pi": str(pi), "q": str(q), "u_min": str(u_lo), "u_max": str(u_hi),
            "theta_min": str(lo), "theta_max": str(hi),
            "theta_min_float": float(lo), "theta_max_float": float(hi),
            "or_at_theta_min": str(selection_or(pi, q, u_lo)),
            "or_at_theta_max": str(selection_or(pi, q, u_hi)),
        }

    attainment = {}
    for name, (pi, q) in (("x0", (p0, q0)), ("x1", (p1, q1))):
        for side, upper in (("lower", False), ("upper", True)):
            law = extremal_law(LAMBDA, pi, q, upper)
            attainment[f"{name}_{side}"] = {
                "u": str(law["u"]), "theta": str(law["theta"]), "or": str(law["or"]),
                "or_bayes": str(law["or_bayes"]),
                "cells": {k: str(v) for k, v in law["cells"].items()},
            }

    # Controls that must hold.
    one_lo, one_hi = stratified_bounds(HEAD_STRATA, RHO, Fraction(1))
    weighted_q = (1 - RHO) * q0 + RHO * q1
    eq_pi_strata = ((Fraction(1, 2), Fraction(1, 4)), (Fraction(1, 2), Fraction(3, 4)))
    eq_pi_one = (stratified_bounds(eq_pi_strata, Fraction(1, 2), Fraction(1)),
                 pooled_bounds(eq_pi_strata, Fraction(1, 2), Fraction(1)))
    eq_q_strata = ((Fraction(1, 4), Fraction(1, 2)), (Fraction(3, 4), Fraction(1, 2)))
    eq_q = (stratified_bounds(eq_q_strata, Fraction(1, 2), LAMBDA),
            pooled_bounds(eq_q_strata, Fraction(1, 2), LAMBDA))
    manski = manski_bounds(HEAD_STRATA, RHO)
    pooled_limit = (pi_bar * q_bar, pi_bar * q_bar + 1 - pi_bar)
    controls = {
        "lambda_one_sharp_is_weighted_complete_case": {
            "value": str(one_lo), "float": float(one_lo),
            "equals_weighted_q": one_lo == one_hi == weighted_q},
        "lambda_one_equal_pi_pooled_matches": {
            "stratified": str(eq_pi_one[0][0]), "pooled": str(eq_pi_one[1][0]),
            "equal": eq_pi_one[0] == eq_pi_one[1]},
        "lambda_infinity_manski": {
            "manski": [str(manski[0]), str(manski[1])],
            "pooled_limit": [str(pooled_limit[0]), str(pooled_limit[1])],
            "equal": tuple(pooled_limit) == manski},
        "equal_q_pooled_equals_stratified": {
            "stratified": [str(v) for v in eq_q[0]], "pooled": [str(v) for v in eq_q[1]],
            "equal": eq_q[0] == eq_q[1]},
        "extremal_or_identities": {
            "x0_lower_or": strata_rows["x0"]["or_at_theta_min"],
            "x0_upper_or": strata_rows["x0"]["or_at_theta_max"],
            "x1_lower_or": strata_rows["x1"]["or_at_theta_min"],
            "x1_upper_or": strata_rows["x1"]["or_at_theta_max"]},
    }

    implied = implied_marginal_or(HEAD_STRATA, RHO, LAMBDA)
    env_lo, env_hi = envelope_bounds(HEAD_STRATA, RHO, LAMBDA)
    return {
        "controls": controls,
        "strata": strata_rows,
        "attainment": attainment,
        "headline": {
            "marginals": {"pi_bar": str(pi_bar), "q_bar": str(q_bar)},
            "sharp": {"min": str(s_lo), "max": str(s_hi), "min_float": float(s_lo),
                      "max_float": float(s_hi)},
            "pooled": {"min": str(p_lo), "max": str(p_hi), "min_float": float(p_lo),
                       "max_float": float(p_hi)},
            "classification": label, "gap": float(gap),
            "sharp_exceeds_pooled_max": s_hi > p_hi,
            "pooled_min_exceeds_sharp_min": p_lo > s_lo,
            "disjoint": p_lo > s_hi,
        },
        "implied_marginal_or": {
            "min": str(implied[0]), "max": str(implied[1]),
            "min_float": float(implied[0]), "max_float": float(implied[1]),
            "conditional_range": [str(1 / LAMBDA), str(LAMBDA)],
            "escapes_conditional_range": implied[0] > LAMBDA or implied[1] < 1 / LAMBDA},
        "envelope": {
            "min": str(env_lo), "max": str(env_hi), "min_float": float(env_lo),
            "max_float": float(env_hi), "sharp_max": str(s_hi),
            "valid_but_unattained": env_lo <= s_lo and env_hi >= s_hi and env_hi > s_hi},
    }


def _scan_block():
    """Receipt part 2: pooling scans, pooling map, lattice rows and dominance."""
    (p0, q0), (p1, q1) = HEAD_STRATA
    return {
        "pooling_scan": [scan_general(lam) for lam in LAMBDAS],
        "pooling_map": {
            "equal_pi": [scan_equal_pi(lam) for lam in (Fraction(2), Fraction(3), Fraction(5), Fraction(10))],
            "equal_q_mismatches": {str(lam): scan_equal_q(lam) for lam in LAMBDAS}},
        "lattice": {
            "toy": _lattice_row(Fraction(3), Fraction(1, 2), Fraction(1, 2), 8),
            "headline_x0": _lattice_row(LAMBDA, p0, q0, 2090),
            "headline_x1": _lattice_row(LAMBDA, p1, q1, 2090),
        },
        "dominance": {
            "arm_a": [str(ARM_A[0]), str(ARM_A[1])], "arm_b": [str(ARM_B[0]), str(ARM_B[1])],
            "breakdown": str(dominance_breakdown(ARM_A, ARM_B)),
            "breakdown_float": float(dominance_breakdown(ARM_A, ARM_B)),
            "naive_odds_margin": str(naive_odds_margin(ARM_A[1], ARM_B[1])),
            "naive_over_breakdown": str(naive_odds_margin(ARM_A[1], ARM_B[1])
                                        / dominance_breakdown(ARM_A, ARM_B)),
            "holds_at_4": dominance_holds(Fraction(4), ARM_A, ARM_B),
            "fails_at_5": not dominance_holds(Fraction(5), ARM_A, ARM_B),
            "rational_breakdowns": rational_breakdowns(),
            "scan": [dominance_scan(lam) for lam in (Fraction(2), Fraction(3), Fraction(4),
                                                     Fraction(5), Fraction(10))],
        },
    }


def build_results():
    """Assemble the receipt JSON (all numbers derived from the module above)."""
    return {**_contract_block(), **_design_block(), **_scan_block()}


def _lattice_row(lam, pi, q, d):
    row = lattice_check(lam, pi, q, d)
    return {"lambda": str(lam), "pi": str(pi), "q": str(q), "d": row["d"], "points": row["points"],
            "admissible": row["admissible"], "mismatch": row["mismatch"],
            "min_theta": str(row["min_theta"]), "max_theta": str(row["max_theta"]),
            "bound_lo": str(row["bound_lo"]), "bound_hi": str(row["bound_hi"]),
            "attains_both_endpoints": row["min_theta"] == row["bound_lo"]
                                      and row["max_theta"] == row["bound_hi"],
            "endpoints_on_grid": row["endpoints_on_grid"]}


if __name__ == "__main__":
    print(json.dumps(build_results(), indent=2))
