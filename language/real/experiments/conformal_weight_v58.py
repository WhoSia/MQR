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


def tv_gap(ratio, q=Q, r=R):
    """TV(Q, Q~) where Q~ is P reweighted by (1, ratio): |r - Q~(X=1)|, exact."""
    mass = q * ratio + (1 - q)
    return abs(r - q * ratio / mass)


def clip_ratio(cap):
    """Weight cap: weights (min(1/3, cap), min(3, cap)) -> ratio."""
    return min(Fraction(3), cap) / min(Fraction(1, 3), cap)


def mixture_ratio(lam):
    """Shrinkage w~ = (1 - lam) + lam * w: Q~ = (1 - lam) P + lam Q, TV gap (1 - lam)/2."""
    return (1 - lam + 3 * lam) / (1 - lam + lam / 3)


def target_ratio(t, q=Q):
    """Weight ratio whose reweighted covariate law has P~ (X=1) = t."""
    return t * (1 - q) / (q * (1 - t))


def jeffreys(k, m):
    """Jeffreys-smoothed binomial proportion (never 0 or 1)."""
    return Fraction(2 * k + 1, 2 * (m + 1))


def pilot_ratio(kq, n2, kr, m):
    """Plug-in ratio from pilot counts kq ~ Bin(n2, q) and kr ~ Bin(m, r)."""
    qh, rh = jeffreys(kq, n2), jeffreys(kr, m)
    return rh * (1 - qh) / (qh * (1 - rh))


def plug_in_split(n2, m=None, alpha=ALPHA, q=Q, r=R):
    """Exact coverage of sample-split plug-in weights (pilot n2 from P, m from Q)."""
    m = n2 if m is None else m
    pq = [Fraction(comb(n2, k)) * q ** k * (1 - q) ** (n2 - k) for k in range(n2 + 1)]
    pr = [Fraction(comb(m, k)) * r ** k * (1 - r) ** (m - k) for k in range(m + 1)]
    tot = Fraction(0)
    for kq in range(n2 + 1):
        for kr in range(m + 1):
            w = pq[kq] * pr[kr]
            if w:
                tot += w * coverage(pilot_ratio(kq, n2, kr, m), alpha, q, r)
    return tot


def plug_in_insample(m, alpha=ALPHA, q=Q, r=R):
    """In-sample plug-in: q~ from the calibration X's themselves (n1), r~ from a pilot m."""
    pk = [Fraction(comb(m, k)) * r ** k * (1 - r) ** (m - k) for k in range(m + 1)]
    tot = Fraction(0)
    for n1 in range(N + 1):
        pn1 = Fraction(comb(N, n1)) * q ** n1 * (1 - q) ** (N - n1)
        qh = jeffreys(n1, N)
        for kr in range(m + 1):
            if pk[kr]:
                rh = jeffreys(kr, m)
                ratio = rh * (1 - qh) / (qh * (1 - rh))
                tot += pn1 * pk[kr] * coverage(ratio, alpha, q, r, n1=n1)
    return tot


def tv_ball(alpha=ALPHA, den=48):
    """Sweep every target law on the grid t = i/den: worst coverage at each TV gap."""
    rows = []
    for i in range(1, den):
        t = Fraction(i, den)
        cov = coverage(target_ratio(t), alpha)
        d = abs(R - t)
        rows.append({"t": str(t), "delta": float(d), "coverage": float(cov),
                     "slack": float(cov - (1 - alpha - d))})
    breach = [row for row in rows if row["coverage"] < float(1 - alpha)]
    return {"rows": rows,
            "delta_star": min((row["delta"] for row in breach), default=None),
            "min_coverage": min(row["coverage"] for row in rows),
            "min_bound_slack": min(row["slack"] for row in rows)}


@lru_cache(maxsize=None)
def cp_interval(k, m):
    """Exact Clopper-Pearson interval on the grid j/GRID at level 1 - BETA (rational)."""
    D = GRID
    denom = D ** m
    half = BETA / 2
    hd, hn = half.denominator, half.numerator
    pL, pU = 0, D
    found_u = False
    for j in range(D + 1):
        le = sum(comb(m, i) * j ** i * (D - j) ** (m - i) for i in range(k + 1))
        lt = le - comb(m, k) * j ** k * (D - j) ** (m - k)
        if not found_u and le * hd <= denom * hn:
            pU, found_u = j, True
        if k > 0 and lt * hd >= denom * (hd - hn):
            pL = j
    return Fraction(pL, D), Fraction(pU, D)


def delta_bound(kq, n2, kr, m):
    """Data-driven upper bound dbar on TV(Q, Q~) over the CP rectangle of (q, r)."""
    qh, rh = jeffreys(kq, n2), jeffreys(kr, m)
    ratio = rh * (1 - qh) / (qh * (1 - rh))
    qL, qU = cp_interval(kq, n2)
    rL, rU = cp_interval(kr, m)
    f = lambda qq: qq * ratio / (qq * ratio + (1 - qq))
    return max(abs(rr - f(qq)) for qq in (qL, qU) for rr in (rL, rU))


def data_driven_repair(n2, m=None, alpha=ALPHA, beta=BETA, q=Q, r=R):
    """Oracle-free TV inflation: level alpha - dbar(D) - beta; exact overall coverage."""
    m = n2 if m is None else m
    pq = [Fraction(comb(n2, k)) * q ** k * (1 - q) ** (n2 - k) for k in range(n2 + 1)]
    pr = [Fraction(comb(m, k)) * r ** k * (1 - r) ** (m - k) for k in range(m + 1)]
    total, vacuous = Fraction(0), Fraction(0)
    for kq in range(n2 + 1):
        for kr in range(m + 1):
            w = pq[kq] * pr[kr]
            if not w:
                continue
            a2 = alpha - delta_bound(kq, n2, kr, m) - beta
            if a2 <= 0:
                total += w
                vacuous += w
            else:
                total += w * coverage(pilot_ratio(kq, n2, kr, m), a2, q, r)
    return {"coverage": float(total), "vacuous_prob": float(vacuous),
            "guaranteed": float(total) >= float(1 - alpha)}


def _configs(n, c):
    """All count vectors of length c summing to n with multinomial coefficients."""
    if c == 1:
        yield (n,), 1
        return
    for first in range(n + 1):
        for rest, mult in _configs(n - first, c - 1):
            yield (first,) + rest, comb(n, first) * mult


def simultaneous_two_test_points(alpha=ALPHA):
    """Lane D cross-check: conditional coverage c(D) on a 3-level cell, n = 8, oracle weights.

    Returns (E[c(D)], E[c(D)^2]); E[c] is marginal coverage, E[c^2] = P(two independent
    test points on one calibration set are both covered).
    """
    kk, n = 3, 8
    p0 = (Fraction(1, 6), Fraction(1, 2), Fraction(1, 3))
    p1 = (Fraction(1), Fraction(0), Fraction(0))
    w = (Fraction(1), TRUE_RATIO)
    probs = [(1 - Q) * p0[y] for y in range(kk)] + [Q * p1[y] for y in range(kk)]
    e1 = e2 = Fraction(0)
    for cnt, mult in _configs(n, 2 * kk):
        pr = Fraction(mult)
        for c, pp in zip(cnt, probs):
            pr *= pp ** c
        if pr == 0:
            continue
        W = sum(w[x] * sum(cnt[x * kk:(x + 1) * kk]) for x in (0, 1))
        mass = [sum(w[0] * cnt[j] + w[1] * cnt[kk + j] for j in range(y, kk)) for y in range(kk)]
        tops = []
        for wx in w:
            m = -1
            for y in range(kk):
                if mass[y] + wx > alpha * (W + wx):
                    m = y
            tops.append(m)
        c0 = sum(p0[:tops[0] + 1]) if tops[0] >= 0 else Fraction(0)
        c1 = sum(p1[:tops[1] + 1]) if tops[1] >= 0 else Fraction(0)
        cd = (1 - R) * c0 + R * c1
        e1 += pr * cd
        e2 += pr * cd * cd
    return e1, e2


def build_results():
    clip = []
    for cap in CAPS:
        rho = clip_ratio(cap)
        cov, d = coverage(rho), tv_gap(rho)
        clip.append({"cap": str(cap), "ratio": str(rho), "delta": float(d), "coverage": float(cov),
                     "bound": float(1 - ALPHA - d), "breach": cov < 1 - ALPHA})
    mix = []
    for lam in MIXTURES:
        rho = mixture_ratio(lam)
        cov, d = coverage(rho), tv_gap(rho)
        mix.append({"lam": str(lam), "ratio": str(rho), "delta": float(d), "coverage": float(cov),
                    "bound": float(1 - ALPHA - d), "breach": cov < 1 - ALPHA})
    inflate = []
    for name, rho in (("clip_4/3", clip_ratio(Fraction(4, 3))), ("clip_3/2", clip_ratio(Fraction(3, 2))),
                      ("clip_2", clip_ratio(Fraction(2))), ("mix_5/8", mixture_ratio(Fraction(5, 8))),
                      ("mix_6/8", mixture_ratio(Fraction(6, 8))), ("mix_7/8", mixture_ratio(Fraction(7, 8)))):
        d = tv_gap(rho)
        a2 = ALPHA - d
        cov2 = coverage(rho, a2)
        inflate.append({"name": name, "ratio": str(rho), "delta": float(d), "alpha_prime": float(a2),
                        "coverage": float(cov2), "valid": cov2 >= 1 - ALPHA})
    q1, q2 = simultaneous_two_test_points(ALPHA)
    h1, h2 = simultaneous_two_test_points(ALPHA / 2)
    return {
        "wave": {"lane": "B", "base_commit": "cdf3bfcb94f19ea4f0d37115060c3f4b998e60d1",
                 "question": "what is the exact finite-sample coverage of weighted split conformal when the "
                             "likelihood-ratio weights are estimated, clipped or shrunk, and which finite-sample "
                             "corrections restore coverage >= 1 - alpha?",
                 "falsifier": "exact coverage below 1 - alpha = 0.75 for any w~ != w, or any cell violating "
                              "coverage >= 1 - alpha - TV(Q, Q~)",
                 "repair": "TV-inflated level alpha - delta with the exact delta = TV(Q, Q~) (oracle) or "
                           "alpha - dbar(D) - beta with a Clopper-Pearson upper bound dbar from pilot counts",
                 "negative_control": "no-shift split conformal (r = q, w = 1) and oracle weighted conformal stay "
                                     ">= 1 - alpha; the TV-gap bound holds in every cell",
                 "tests": {"before": 575, "after": None, "skipped": 5}},
        "protocol": {"q": str(Q), "r": str(R), "alpha": str(ALPHA), "n": N, "scores": K,
                     "p0": [str(x) for x in P0], "p1": [str(x) for x in P1],
                     "true_ratio": str(TRUE_RATIO), "arithmetic": "exact Fraction over integer multinomial sums"},
        "controls": {"oracle_shift": float(coverage(TRUE_RATIO)),
                     "no_shift_unweighted": float(coverage(Fraction(1), q=Q, r=Q)),
                     "unweighted_shift": float(coverage(Fraction(1)))},
        "clip_cap": clip,
        "mixture": mix,
        "tv_ball": tv_ball(),
        "plug_in": {"split": {str(s): float(plug_in_split(s)) for s in PILOTS},
                    "insample_pilot8": float(plug_in_insample(8))},
        "repair_tv_inflation": inflate,
        "repair_data_driven": {
            "alpha_quarter_pilot16": data_driven_repair(16),
            "alpha_half_pilot24": data_driven_repair(24, alpha=Fraction(1, 2)),
            "alpha_half_pilot32": data_driven_repair(32, alpha=Fraction(1, 2))},
        "cross_lane_two_test_points": {
            "alpha_quarter": {"marginal": float(q1), "simultaneous": float(q2)},
            "alpha_eighth_bonferroni": {"marginal": float(h1), "simultaneous": float(h2)}},
    }


if __name__ == "__main__":
    print(json.dumps(build_results(), indent=2))
