#!/usr/bin/env python3
"""MQR 5.8 lane D (2027-01-02): optional stopping and FDR on an exact binomial lattice.

Question: for m = 2 independent Bernoulli streams (null p = 1/2; one new observation per
stream per look; N = 20 looks; alpha = 1/20; one-sided exact binomial p-values) does BH
re-applied at every look, stopping at the first rejection, control the FDR, and does e-BH
applied to per-stream e-processes at a stopping time keep it? Protocol fixed before the
numbers: BH rejects the smaller p at p_(1) <= alpha/2 and both at p_(2) <= alpha; the
e-process is the equal mixture of likelihood ratios for p in {3/5, 3/4, 9/10},
e_n(s) = (1/3) sum_p (2p)^s (2(1-p))^(n-s); e-BH sorts descending and rejects the top k*
with k* = max{k: e_(k) >= m/(k alpha)}. Falsifier: an exact global-null FDR (there equal to
FWER) above alpha for a procedure claimed valid. Every probability below is an exact
Fraction from a lattice DP or path counting; no sampling.
"""
from __future__ import annotations

import json
from collections import defaultdict
from fractions import Fraction
from math import comb

M = 2
LOOKS = 20
ALPHA = Fraction(1, 20)
P0 = Fraction(1, 2)
P1 = Fraction(4, 5)
ALTS = (Fraction(3, 5), Fraction(3, 4), Fraction(9, 10))


def pval(n, s):
    """Exact one-sided binomial p-value P(Bin(n, 1/2) >= s)."""
    if n < 1 or not (0 <= s <= n):
        raise ValueError("need n >= 1 and 0 <= s <= n")
    return Fraction(sum(comb(n, k) for k in range(s, n + 1)), 2 ** n)


def bh_reject(p1, p2, alpha=ALPHA):
    """BH for m = 2 on two p-values: (reject_1, reject_2)."""
    if not (0 < alpha < 1):
        raise ValueError("alpha must lie in (0, 1)")
    lo, hi = sorted((p1, p2))
    if hi <= alpha:
        return (True, True)
    if lo <= alpha / 2:
        return (p1 <= alpha / 2, p2 <= alpha / 2)
    return (False, False)


def e_value(n, s):
    """The e_n(s) likelihood-ratio mixture (e_0(0) = 1); exact E0[e_n] = 1."""
    if n < 0 or not (0 <= s <= n):
        raise ValueError("need n >= 0 and 0 <= s <= n")
    total = sum((2 * pa) ** s * (2 * (1 - pa)) ** (n - s) for pa in ALTS)
    return total / len(ALTS)


def ebh_reject(e1, e2, alpha=ALPHA):
    """Base e-BH (Wang-Ramdas) for m = 2: k* = max{k: e_(k) >= m/(k alpha)}."""
    if not (0 < alpha < 1):
        raise ValueError("alpha must lie in (0, 1)")
    ordered = sorted((e1, e2), reverse=True)
    kstar = max((k for k in range(1, M + 1) if ordered[k - 1] >= M / (k * alpha)), default=0)
    if kstar == 0:
        return (False, False)
    threshold = M / (kstar * alpha)
    return (e1 >= threshold, e2 >= threshold)


def lattice_run(rule, p1, p2, looks=LOOKS):
    """Exact (P(any rejection), E[1{stream 2 rejected}/R at first rejection]) via DP.

    rule(n, a, b) -> (r1, r2). Stream 1 has success probability p1, stream 2 p2; stream 2
    is the null stream in the FDR accumulator. Paths stop at the first look with a rejection.
    """
    alive = {(0, 0): Fraction(1)}
    ever, fdr = Fraction(0), Fraction(0)
    for n in range(1, looks + 1):
        nxt = {}
        for (a, b), prob in alive.items():
            for x in (0, 1):
                for y in (0, 1):
                    w = prob * (p1 if x else 1 - p1) * (p2 if y else 1 - p2)
                    r1, r2 = rule(n, a + x, b + y)
                    if r1 or r2:
                        ever += w
                        if r2:
                            fdr += w / (int(r1) + int(r2))
                    else:
                        key = (a + x, b + y)
                        nxt[key] = nxt.get(key, Fraction(0)) + w
        alive = nxt
    return ever, fdr


