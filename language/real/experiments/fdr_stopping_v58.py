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


def sup_e_pmf(looks=LOOKS):
    """Exact law of max_{1<=n<=looks} e_n(S_n) under the null p = 1/2 (single stream)."""
    dist = {(0, Fraction(1)): Fraction(1)}
    for n in range(1, looks + 1):
        nxt = defaultdict(Fraction)
        for (s, top), prob in dist.items():
            for x in (0, 1):
                ev = e_value(n, s + x)
                nxt[(s + x, top if top >= ev else ev)] += prob * P0
        dist = nxt
    pmf = defaultdict(Fraction)
    for (_, top), prob in dist.items():
        pmf[top] += prob
    return dict(pmf)


def ebh_on_max_fwer():
    """Exact global-null e-BH FWER when each e-value is replaced by its running maximum."""
    pmf = sup_e_pmf()
    p40 = sum(p for top, p in pmf.items() if top >= 40)
    p20 = sum(p for top, p in pmf.items() if top >= 20)
    return 2 * p40 - 2 * p40 * p20 + p20 * p20


def staggered_ever(looks, alpha=ALPHA):
    """Exact P(stopped e-BH rejects at some look <= looks) in the d = 1 staggered model.

    U_1..U_{looks+1} iid +-1; stream 1 sees U_1..U_n, stream 2 sees U_2..U_{n+1} (each an
    iid Rademacher(1/2) stream under the null), M_n = prod (1 + U/2) = 3^heads / 2^n. The
    local e-processes are valid locally but not on the joint filtration.
    """
    alive = {(0, 0): 1, (1, 1): 1}  # after U_1: (heads, U_1 is head) -> prefix count
    hit = 0
    for n in range(1, looks + 1):
        nxt = {}
        for (h, u1), cnt in alive.items():
            for step in (0, 1):
                e1 = Fraction(3 ** h, 2 ** n)
                e2 = Fraction(3 ** (h - u1 + step), 2 ** n)
                r1, r2 = ebh_reject(e1, e2, alpha)
                if r1 or r2:
                    hit += cnt * 2 ** (looks - n)
                else:
                    key = (h + step, u1)
                    nxt[key] = nxt.get(key, 0) + cnt
        alive = nxt
    return Fraction(hit, 2 ** (looks + 1))


def staggered_tau_means(looks):
    """Exact E[M_1(tau_N)] = 2 - (3/4)^(N-1) and E[M_2(tau_N)] = 1 on the staggered model.

    tau_N = min{n <= N: Y2_n = -1}, or N if none: a stopping time of the joint filtration
    and of stream 2's own filtration, but not of stream 1's. Closed form checked against
    path enumeration in the controls.
    """
    return 2 - Fraction(3, 4) ** (looks - 1), Fraction(1)


def staggered_tau_tail(threshold, looks):
    """Exact P(M_1(tau_N) >= threshold) on the staggered model."""
    tail = Fraction(0)
    for n in range(1, looks):
        for u1 in (0, 1):
            if Fraction(3 ** (u1 + n - 1), 2 ** n) >= threshold:
                tail += Fraction(1, 2 ** (n + 1))
    for u1 in (0, 1):
        if Fraction(3 ** (u1 + looks - 1), 2 ** looks) >= threshold:
            tail += Fraction(1, 2 ** looks)
    return tail


def build_results():
    rules = {
        "fixed_bh": lambda n, a, b: bh_reject(pval(n, a), pval(n, b)) if n == LOOKS else (False, False),
        "peeking_bh": lambda n, a, b: bh_reject(pval(n, a), pval(n, b)),
        "fixed_ebh": lambda n, a, b: ebh_reject(e_value(n, a), e_value(n, b)) if n == LOOKS else (False, False),
        "peeking_ebh": lambda n, a, b: ebh_reject(e_value(n, a), e_value(n, b)),
    }
    global_null, partial_null, reach = {}, {}, {}
    for name, rule in rules.items():
        g, _ = lattice_run(rule, P0, P0)
        r, f = lattice_run(rule, P1, P0)
        global_null[name], partial_null[name], reach[name] = float(g), float(f), float(r)
    pmf = sup_e_pmf()
    e_sup = sum(top * p for top, p in pmf.items())
    tau1, tau2 = staggered_tau_means(LOOKS)
    return {
        "wave": {"lane": "D", "base_commit": "e8e9c946cef97d415ccacf769c61df5cdabf9b0c",
                 "question": "does BH re-applied every look and stopped at the first rejection keep FDR <= alpha, "
                             "and does stopped e-BH on per-stream e-processes keep it?",
                 "falsifier": "exact global-null FDR (= FWER) above alpha = 0.05 for a procedure claimed valid",
                 "repair": "e-BH on e-processes at a stopping time of the joint filtration",
                 "negative_control": "fixed-look BH and e-BH stay <= alpha; E0[e_n] = 1 exactly",
                 "tests": {"before": 563, "after": 575, "skipped": 5}},
        "protocol": {"m": M, "looks": LOOKS, "alpha": float(ALPHA), "null_p": float(P0),
                     "alt_p": float(P1), "e_mixture": [float(a) for a in ALTS],
                     "p_value": "one-sided exact binomial upper tail",
                     "e_value": "equal likelihood-ratio mixture",
                     "arithmetic": "exact Fraction lattice DP and path counting"},
        "global_null_fwer": global_null,
        "partial_null_fdr": partial_null,
        "alternative_ever_reject": reach,
        "running_max": {"E_sup_e_null": float(e_sup),
                        "P_sup_ge_10_20_40": [float(sum(p for t, p in pmf.items() if t >= x)) for x in (10, 20, 40)],
                        "ebh_on_max_global_null_fwer": float(ebh_on_max_fwer()),
                        "alpha_times_E_sup": float(ALPHA * e_sup)},
        "staggered": {"E_M1_tau": float(tau1), "E_M2_tau": float(tau2),
                      "P_M1_tau_ge_20": float(staggered_tau_tail(20, LOOKS)),
                      "ever_reject_N20": float(staggered_ever(LOOKS)),
                      "ever_reject_N300": float(staggered_ever(300))},
    }


if __name__ == "__main__":
    print(json.dumps(build_results(), indent=2))
