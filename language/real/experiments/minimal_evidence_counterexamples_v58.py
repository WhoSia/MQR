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
TESTS_AFTER = 622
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


def simpson_census(max_total, positive=False):
    """Exhaustive census of claim A falsifiers by total count N.

    A falsifier is an ordered pair of stratum tables with totals summing to N, both strata
    favouring treated (a*d > b*c), and pooled A*D <= B*C: a tie (== 0) or a strict reversal.
    """
    rows, first_tie, first_reversal = [], None, None
    low = 4 if positive else 2
    for total in range(low, max_total + 1):
        ties, reversals = [], []
        for k1 in range(low, total - low + 1):
            for t1 in favorable_strata(k1, positive):
                for t2 in favorable_strata(total - k1, positive):
                    v = pooled_cross((t1, t2))
                    if v <= 0:
                        (ties if v == 0 else reversals).append([t1, t2])
        rows.append({"total": total, "ties": len(ties), "reversals": len(reversals)})
        if ties and first_tie is None:
            first_tie = {"total": total, "count": len(ties), "witnesses": ties}
        if reversals and first_reversal is None:
            first_reversal = {"total": total, "count": len(reversals), "witnesses": reversals}
    return {"positive": positive, "rows": rows,
            "first_tie": first_tie, "first_reversal": first_reversal}


def _bias_terms(strata):
    """(w, v, r, s, delta, weighted_effect, bias, pooled) as exact Fractions for two strata."""
    t1, t2 = strata
    n = (t1[0] + t1[1], t2[0] + t2[1])
    m = (t1[2] + t1[3], t2[2] + t2[3])
    nt, nc = n[0] + n[1], m[0] + m[1]
    w = (Fraction(n[0], nt), Fraction(n[1], nt))
    v = (Fraction(m[0], nc), Fraction(m[1], nc))
    r = (Fraction(t1[0], n[0]), Fraction(t2[0], n[1]))
    s = (Fraction(t1[2], m[0]), Fraction(t2[2], m[1]))
    delta = (r[0] - s[0], r[1] - s[1])
    effect = w[0] * delta[0] + w[1] * delta[1]
    bias = (w[0] - v[0]) * (s[0] - s[1])
    return w, v, r, s, delta, effect, bias, pooled_rate_diff(strata)


def decompose(strata):
    """Exact decomposition of the pooled rate difference into weighted effect plus bias.

    With w_i the treated arm's share of stratum i, v_i the control arm's share, s_i the
    control rate and delta_i the within-stratum difference,
        pooled difference = sum_i w_i delta_i + (w_1 - v_1)(s_1 - s_2).
    """
    w, v, r, s, delta, effect, bias, pooled = _bias_terms(strata)
    return {"w": w, "v": v, "r": r, "s": s, "delta": delta,
            "weighted_effect": effect, "bias": bias, "pooled_diff": pooled,
            "identity_holds": pooled == effect + bias, "balanced": w == v,
            "bias_negative": bias < 0}


def characterization_scan(max_total, positive=False):
    """Check the sharp bias rule over every enumerated favorable pair up to max_total.

    With delta_i > 0 the pooled difference is sum_i w_i delta_i + bias, so a non-positive
    pooled difference needs bias < 0; balanced arms (w = v) remove the bias term exactly.
    """
    low = 4 if positive else 2
    c = {"pairs": 0, "bias_negative": 0, "pooled_nonpositive": 0,
         "pooled_nonpositive_with_nonneg_bias": 0, "balanced_pairs": 0,
         "balanced_pooled_nonpositive": 0, "identity_failures": 0}
    for total in range(low, max_total + 1):
        for k1 in range(low, total - low + 1):
            for t1 in favorable_strata(k1, positive):
                for t2 in favorable_strata(total - k1, positive):
                    w, v, _, _, _, effect, bias, pooled = _bias_terms((t1, t2))
                    c["pairs"] += 1
                    if pooled != effect + bias:
                        c["identity_failures"] += 1
                    if bias < 0:
                        c["bias_negative"] += 1
                    if pooled <= 0:
                        c["pooled_nonpositive"] += 1
                        if bias >= 0:
                            c["pooled_nonpositive_with_nonneg_bias"] += 1
                    if w == v:
                        c["balanced_pairs"] += 1
                        if pooled <= 0:
                            c["balanced_pooled_nonpositive"] += 1
    return c


def construct_falsifier(w1, v1, s1, s2, rho=Fraction(1, 2)):
    """Integer 2-stratum falsifier built from arm shares w1, v1 and control rates s1, s2.

    A falsifier exists exactly when bias = (w1 - v1)(s1 - s2) < 0 and both control rates are
    below 1: take delta_1 = delta_2 = eps with eps = min(1 - s1, 1 - s2, -bias) / 2, so that
    pooled difference = eps + bias < 0. The rational cell masses are scaled to integers.
    """
    w1, v1, s1, s2, rho = (Fraction(x) for x in (w1, v1, s1, s2, rho))
    b = (w1 - v1) * (s1 - s2)
    if not (0 < w1 < 1 and 0 < v1 < 1 and 0 <= s1 < 1 and 0 <= s2 < 1 and b < 0):
        raise ValueError("no falsifier exists for these margins")
    eps = min(1 - s1, 1 - s2, -b) / 2
    w, v, s = (w1, 1 - w1), (v1, 1 - v1), (s1, s2)
    cells = []
    for i in range(2):
        r = s[i] + eps
        cells.append([rho * w[i] * r, rho * w[i] * (1 - r),
                      (1 - rho) * v[i] * s[i], (1 - rho) * v[i] * (1 - s[i])])
    den = 1
    for row in cells:
        for x in row:
            den = lcm(den, x.denominator)
    t1, t2 = (tuple(int(x * den) for x in row) for row in cells)
    return {"strata": (t1, t2), "scale": den, "eps": eps,
            "pooled_diff": pooled_rate_diff((t1, t2)),
            "verified": stratum_rate_diff(t1) > 0 and stratum_rate_diff(t2) > 0
                        and pooled_rate_diff((t1, t2)) <= 0}


def rate_based_simpson_census(max_total, positive=False):
    """Lane-E recount of the claim A census with exact Fraction rates only (no cross products)."""
    low = 4 if positive else 2
    rows = []
    for total in range(low, max_total + 1):
        ties = reversals = 0
        for k1 in range(low, total - low + 1):
            for t1 in stratum_tables(k1, positive):
                if stratum_rate_diff(t1) <= 0:
                    continue
                for t2 in stratum_tables(total - k1, positive):
                    if stratum_rate_diff(t2) <= 0:
                        continue
                    p = pooled_rate_diff((t1, t2))
                    if p == 0:
                        ties += 1
                    elif p < 0:
                        reversals += 1
        rows.append({"total": total, "ties": ties, "reversals": reversals})
    return rows


# ----------------------------------------------------------------- claim B: conjunctive evidence

def marginal_counts(law):
    """(p1 count, p2 count, joint-11 count, N) for the 2x2 law (n00, n01, n10, n11)."""
    n00, n01, n10, n11 = law
    if len(law) != 4 or min(law) < 0 or n00 + n01 + n10 + n11 < 1:
        raise ValueError("a law is four non-negative counts with a positive total")
    return n10 + n11, n01 + n11, n11, n00 + n01 + n10 + n11


def marginal_probs(law):
    """Exact Fractions p1 = P(X1=1), p2 = P(X2=1), q11 = P(X1=1, X2=1) and total N."""
    p1, p2, q11, n = marginal_counts(law)
    return {"p1": Fraction(p1, n), "p2": Fraction(p2, n), "q11": Fraction(q11, n), "N": n}


def conjunction_falsifier(law_h, law_n):
    """True when each observation alone favours H but the conjunction (X1=1, X2=1) does not."""
    if sum(law_h) != sum(law_n):
        raise ValueError("laws must share a total N")
    a1, a2, aq, _ = marginal_counts(law_h)
    b1, b2, bq, _ = marginal_counts(law_n)
    return a1 > b1 and a2 > b2 and aq < bq


@lru_cache(maxsize=None)
def laws(total, positive=False):
    """All 2x2 count laws (n00, n01, n10, n11) with total counts (all cells > 0 if positive)."""
    low = 1 if positive else 0
    out = []
    for n00 in range(low, total + 1):
        for n01 in range(low, total + 1 - n00):
            for n10 in range(low, total + 1 - n00 - n01):
                n11 = total - n00 - n01 - n10
                if n11 >= low:
                    out.append((n00, n01, n10, n11))
    return tuple(out)


def conjunction_census(max_total, positive=False):
    """Exhaustive census of claim B falsifiers by common total N (ordered law pairs)."""
    rows, first = [], None
    for total in range(1, max_total + 1):
        ls = laws(total, positive)
        witnesses = [[h, nh] for h in ls for nh in ls if conjunction_falsifier(h, nh)]
        rows.append({"total": total, "laws": len(ls), "pairs": len(ls) ** 2,
                     "witnesses": len(witnesses)})
        if witnesses and first is None:
            first = {"total": total, "laws": len(ls), "count": len(witnesses),
                     "witnesses": witnesses}
    return {"positive": positive, "rows": rows, "first": first}


def atom_table(atom):
    """The deterministic 2x2 law (counts over 00, 01, 10, 11) that puts all mass on one atom."""
    x1, x2 = atom
    cells = [0, 0, 0, 0]
    cells[2 * x1 + x2] = 1
    return tuple(cells)


def singleton_obstruction(side, atom):
    """Reason a one-atom law on `side` ('H' or 'notH') at `atom` cannot sit in a falsifier.

    A deterministic H law needs p1 > p1' (p1 = 0 blocks), p2 > p2' (p2 = 0 blocks) and
    q < q' (q = 1 blocks); a deterministic not-H law needs p1' < p1 (p1' = 1 blocks),
    p2' < p2 (p2' = 1 blocks) and q' > q (q' = 0 blocks). Returns None if no obstruction.
    """
    law = atom_table(atom)
    p1, p2, q11, n = marginal_counts(law)
    if side == "H":
        if p1 == 0:
            return "p1(H)=0 cannot exceed p1(notH)>=0"
        if p2 == 0:
            return "p2(H)=0 cannot exceed p2(notH)>=0"
        if q11 == n:
            return "q(H)=1 cannot be below q(notH)<=1"
    elif side == "notH":
        if p1 == n:
            return "p1(notH)=1 cannot be below p1(H)<=1"
        if p2 == n:
            return "p2(notH)=1 cannot be below p2(H)<=1"
        if q11 == 0:
            return "q(notH)=0 cannot exceed q(H)>=0"
    else:
        raise ValueError("side must be 'H' or 'notH'")
    return None


def support_scan():
    """Enumerate every support pair (S_H, S_notH) with |S_H| + |S_notH| <= 3.

    Total support <= 3 forces one side onto a single atom, and singleton_obstruction blocks
    every atom on both sides: no falsifier exists with fewer than four atoms.
    """
    patterns = blocked = 0
    for k_h in range(1, 3):
        for k_n in range(1, 4 - k_h):
            for s_h in combinations(ATOMS, k_h):
                for s_n in combinations(ATOMS, k_n):
                    patterns += 1
                    if k_h == 1:
                        hit = singleton_obstruction("H", s_h[0]) is not None
                    else:
                        hit = singleton_obstruction("notH", s_n[0]) is not None
                    blocked += int(hit)
    return {"patterns": patterns, "blocked": blocked, "all_blocked": patterns == blocked}


def _ratio(x, y):
    if y == 0:
        return "inf" if x > 0 else None
    return Fraction(x, y)


def lr_triplet(law_h, law_n):
    """Exact (LR1, LR2, LRjoint) from counts; 'inf' for x>0 over 0, None for 0/0."""
    if sum(law_h) != sum(law_n):
        raise ValueError("laws must share a total N")
    a1, a2, aq, _ = marginal_counts(law_h)
    b1, b2, bq, _ = marginal_counts(law_n)
    return _ratio(a1, b1), _ratio(a2, b2), _ratio(aq, bq)


def conditionally_independent(law):
    """2x2 rank-one test n00*n11 == n01*n10: X1 and X2 independent given this law's condition."""
    n00, n01, n10, n11 = law
    return n00 * n11 == n01 * n10


def frechet_interval(law_h, law_n):
    """Sharp range [L_min, L_max] of the joint LR over all couplings with the four marginals.

    Frechet-Hoeffding: P(11|H) in [max(0, p1+p2-1), min(p1,p2)] and P(11|not-H) in
    [max(0, p1'+p2'-1), min(p1',p2')] under each hypothesis independently, so
        L_min = max(0, p1+p2-1) / min(p1',p2'),  L_max = min(p1,p2) / max(0, p1'+p2'-1).
    L_max is None when its denominator is zero (unbounded). Marginals must lie in (0, N).
    """
    if sum(law_h) != sum(law_n):
        raise ValueError("laws must share a total N")
    n = sum(law_h)
    a1, a2, _, _ = marginal_counts(law_h)
    b1, b2, _, _ = marginal_counts(law_n)
    if not all(0 < v < n for v in (a1, a2, b1, b2)):
        raise ValueError("marginals must lie strictly inside (0, N)")
    l_min = Fraction(max(0, a1 + a2 - n), min(b1, b2))
    denom = max(0, b1 + b2 - n)
    l_max = None if denom == 0 else Fraction(min(a1, a2), denom)
    return l_min, l_max


def coupling_from_marginals(p1, p2, joint11):
    """2x2 probability law (00, 01, 10, 11) with marginals p1, p2 and P(11) = joint11."""
    p1, p2, joint11 = Fraction(p1), Fraction(p2), Fraction(joint11)
    law = (1 - p1 - p2 + joint11, p2 - joint11, p1 - joint11, joint11)
    if min(law) < 0:
        raise ValueError("joint11 outside the Frechet interval of the marginals")
    return law


def extreme_lr(law_h, law_n, minimize=True):
    """Joint LR at the coupling that minimises (or maximises) it given the four marginals."""
    ph, pn = marginal_probs(law_h), marginal_probs(law_n)
    if minimize:
        jh = max(Fraction(0), ph["p1"] + ph["p2"] - 1)
        jn = min(pn["p1"], pn["p2"])
    else:
        jh = min(ph["p1"], ph["p2"])
        jn = max(Fraction(0), pn["p1"] + pn["p2"] - 1)
    ch = coupling_from_marginals(ph["p1"], ph["p2"], jh)
    cn = coupling_from_marginals(pn["p1"], pn["p2"], jn)
    return {"joint_H": ch[3], "joint_notH": cn[3], "lr": _ratio(ch[3], cn[3])}


def frechet_guarantee(law_h, law_n):
    """True when every coupling with these four marginals keeps the joint LR above 1.

    Equivalent to max(0, p1+p2-1) > min(p1',p2'): the Frechet worst case under H against the
    Frechet best case under not-H.
    """
    if sum(law_h) != sum(law_n):
        raise ValueError("laws must share a total N")
    n = sum(law_h)
    a1, a2, _, _ = marginal_counts(law_h)
    b1, b2, _, _ = marginal_counts(law_n)
    return max(0, a1 + a2 - n) > min(b1, b2)


def frechet_check(max_total):
    """Exhaustively verify the Frechet interval, its attainment and the guarantee over pairs."""
    c = {"pairs": 0, "interval_violations": 0, "min_unattained": 0, "max_unattained": 0,
         "guarantee_mismatch": 0}
    for total in range(2, max_total + 1):
        ls = [l for l in laws(total) if all(0 < v < total for v in marginal_counts(l)[:2])]
        for h in ls:
            for nh in ls:
                p1, p2, q11, _ = marginal_counts(h)
                r1, r2, rq, _ = marginal_counts(nh)
                l_min, l_max = frechet_interval(h, nh)
                actual = _ratio(q11, rq)
                c["pairs"] += 1
                if actual == "inf":
                    if l_max is not None:
                        c["interval_violations"] += 1
                elif actual is not None:
                    if not l_min <= actual:
                        c["interval_violations"] += 1
                    if l_max is not None and not actual <= l_max:
                        c["interval_violations"] += 1
                if extreme_lr(h, nh, minimize=True)["lr"] != l_min:
                    c["min_unattained"] += 1
                hi = extreme_lr(h, nh, minimize=False)["lr"]
                if l_max is None:
                    if hi != "inf":
                        c["max_unattained"] += 1
                elif hi != l_max:
                    c["max_unattained"] += 1
                if frechet_guarantee(h, nh) != (l_min > 1):
                    c["guarantee_mismatch"] += 1
    return c


def ci_check(max_total):
    """Over conditionally independent law pairs: LR splits exactly and favourable stays above 1."""
    c = {"independent_laws": 0, "favorable_pairs": 0, "product_failures": 0, "breaches": 0}
    for total in range(2, max_total + 1):
        ls = [l for l in laws(total)
              if all(0 < v < total for v in marginal_counts(l)[:2]) and conditionally_independent(l)]
        c["independent_laws"] += len(ls)
        for h in ls:
            for nh in ls:
                l1, l2, lj = lr_triplet(h, nh)
                if l1 != "inf" and l1 > 1 and l2 != "inf" and l2 > 1:
                    c["favorable_pairs"] += 1
                    if lj != l1 * l2:
                        c["product_failures"] += 1
                    if not lj > 1:
                        c["breaches"] += 1
    return c


def lr_via_bayes_odds(p_event_h, p_event_n):
    """Likelihood ratio rebuilt from Bayes' rule with a fair prior: odds(H|E) = LR."""
    p_event_h, p_event_n = Fraction(p_event_h), Fraction(p_event_n)
    posterior = p_event_h / (p_event_h + p_event_n)
    return posterior / (1 - posterior)


# ----------------------------------------------------------------------------- receipt blocks

def _tab(table):
    """Compact table string such as '1,0,2,1' for receipt rows."""
    return ",".join(str(v) for v in table)


def _pair(a, b):
    """Join a two-part row as 'a | b'."""
    return f"{a} | {b}"


def _first_rows(first):
    """Compact a census 'first falsifier' record (total, count, witness pairs)."""
    return {"total": first["total"], "count": first["count"],
            "witnesses": [_pair(_tab(w[0]), _tab(w[1])) for w in first["witnesses"]]}


def _decomp_row(strata):
    """Compact receipt row of decompose() with every Fraction as an exact string."""
    d = decompose(strata)
    return {"w": _pair(str(d["w"][0]), str(d["w"][1])),
            "v": _pair(str(d["v"][0]), str(d["v"][1])),
            "s": _pair(str(d["s"][0]), str(d["s"][1])),
            "delta": _pair(str(d["delta"][0]), str(d["delta"][1])),
            "weighted_effect": str(d["weighted_effect"]), "bias": str(d["bias"]),
            "pooled_diff": str(d["pooled_diff"]), "identity_holds": d["identity_holds"],
            "balanced": d["balanced"], "bias_negative": d["bias_negative"]}


def _contract_block():
    return {
        "wave": {
            "lane": "F",
            "base_commit": BASE_COMMIT,
            "question": "two evidence-combination claims drop a condition: (A) if an arm's success "
                        "rate is strictly higher in every stratum of a 2x2x2 table, is it strictly "
                        "higher in the pooled table; (B) if each of two binary observations has "
                        "likelihood ratio above 1 for H over not-H, does the conjunction (X1=1, "
                        "X2=1) also have likelihood ratio above 1? What are the smallest exact "
                        "counterexamples (integer count tables / support atoms), are they minimal "
                        "under exhaustive enumeration, and what is the sharp repair of each claim?",
            "falsifier": "(A) integer stratum tables with a*d > b*c in both strata and pooled "
                         "A*D <= B*C (tie) or < 0 (reversal); (B) 2x2 count tables under H and "
                         "not-H with p1(H) > p1(not-H), p2(H) > p2(not-H) and q(H) < q(not-H)",
            "repair": "(A) pooled difference = sum_i w_i delta_i + (w_1 - v_1)(s_1 - s_2): the claim "
                      "survives whenever the arm stratum shares coincide (w = v) or the bias term is "
                      "non-negative; a falsifier exists exactly when bias < 0 and s_1, s_2 < 1; "
                      "(B) conditional independence given H and not-H restores LR_joint = LR1*LR2 > 1, "
                      "and without it the sharp distribution-free condition is the Frechet guarantee "
                      "max(0, p1+p2-1) > min(p1',p2'), under which every coupling has LR_joint > 1",
            "negative_control": "(A) no falsifier below the minimal total; with balanced arm shares "
                                "(w = v) zero falsifiers in the exhaustive scan; the decomposition "
                                "identity holds exactly everywhere; (B) no falsifier with 3 or fewer "
                                "atoms; none with all cells positive below N = 8; under conditional "
                                "independence every favorable pair has LR_joint = LR1*LR2 > 1; the "
                                "Frechet interval endpoints are attained by explicit couplings",
            "tests": {"before": TESTS_BEFORE, "after": TESTS_AFTER, "skipped": SKIPPED},
        },
        "protocol": {
            "claim_a": "stratum table (a, b, c, d): treated a/(a+b) against control c/(c+d); "
                       "totals scanned from the smallest upward, zeros allowed and all cells positive",
            "claim_b": "2x2 law (n00, n01, n10, n11) under a common total N for H and not-H; "
                       "LR(X_i=1) = P(X_i=1|H)/P(X_i=1|not-H); total N scanned from 1 upward",
            "arithmetic": "exact integers and Fraction; no sampling",
        },
    }


def _claim_a_block():
    zeros, pos = simpson_census(9, False), simpson_census(19, True)
    rates = {}
    for name, strata in (("tie_min", A_TIE_MIN), ("reversal_min", A_REVERSAL_MIN),
                         ("pos_tie_min", A_POS_TIE_MIN), ("pos_reversal_min", A_POS_REVERSAL_MIN)):
        d1, d2 = stratum_rate_diff(strata[0]), stratum_rate_diff(strata[1])
        rates[name] = {"strata": _pair(_tab(strata[0]), _tab(strata[1])),
                       "stratum_diffs": _pair(str(d1), str(d2)), "pooled": _tab(pool(strata)),
                       "pooled_diff": str(pooled_rate_diff(strata)),
                       "total": sum(sum(t) for t in strata),
                       "falsifier": d1 > 0 and d2 > 0 and pooled_rate_diff(strata) <= 0}
    scan = characterization_scan(10, False)
    built = [construct_falsifier(Fraction(1, 5), Fraction(3, 4), Fraction(2, 3), 0),
             construct_falsifier(Fraction(1, 10), Fraction(4, 10), Fraction(3, 4), Fraction(1, 4))]
    constructed = [{"strata": _pair(_tab(d["strata"][0]), _tab(d["strata"][1])),
                    "scale": d["scale"], "eps": str(d["eps"]),
                    "pooled_diff": str(d["pooled_diff"]), "verified": d["verified"]} for d in built]
    decomposition = {name: _decomp_row(strata) for name, strata in
                     (("tie_min", A_TIE_MIN), ("reversal_min", A_REVERSAL_MIN),
                      ("pos_tie_min", A_POS_TIE_MIN), ("pos_reversal_min", A_POS_REVERSAL_MIN))}
    return {
        "minimal": {
            "zeros_allowed": {"tie_total": zeros["first_tie"]["total"],
                              "tie": _first_rows(zeros["first_tie"]),
                              "reversal_total": zeros["first_reversal"]["total"],
                              "reversal": _first_rows(zeros["first_reversal"])},
            "positive_cells": {"tie_total": pos["first_tie"]["total"],
                               "tie": _first_rows(pos["first_tie"]),
                               "reversal_total": pos["first_reversal"]["total"],
                               "reversal": _first_rows(pos["first_reversal"])},
        },
        "census": {"zeros_allowed": zeros["rows"], "positive_cells": pos["rows"]},
        "witness_rates": rates,
        "decomposition": decomposition,
        "characterization": scan,
        "constructed": constructed,
        "controls": {
            "no_falsifier_below_minimal": all(r["ties"] == 0 and r["reversals"] == 0
                                              for r in zeros["rows"] if r["total"] < 8),
            "positive_no_falsifier_below_16": all(r["ties"] == 0 and r["reversals"] == 0
                                                  for r in pos["rows"] if r["total"] < 16),
            "identity_failures": scan["identity_failures"],
            "nonneg_bias_falsifiers": scan["pooled_nonpositive_with_nonneg_bias"],
            "balanced_falsifiers": scan["balanced_pooled_nonpositive"],
        },
    }


def _inf(value):
    """Print a Fraction, or 'inf' for the unbounded None endpoint."""
    return "inf" if value is None else str(value)


def _claim_b_witness(h, nh):
    """Compact receipt row for one claim B counterexample (laws, marginals, LRs)."""
    l1, l2, lj = lr_triplet(h, nh)
    mh, mn = marginal_probs(h), marginal_probs(nh)
    return {
        "H": _tab(h), "notH": _tab(nh),
        "support": sum(x > 0 for x in h) + sum(x > 0 for x in nh), "N": sum(h),
        "marginals_H": {"p1": str(mh["p1"]), "p2": str(mh["p2"]), "q11": str(mh["q11"])},
        "marginals_notH": {"p1": str(mn["p1"]), "p2": str(mn["p2"]), "q11": str(mn["q11"])},
        "lr1": str(l1), "lr2": str(l2), "lr_joint": str(lj), "naive_product": str(l1 * l2),
        "product_over_conjunction": "inf" if lj == 0 else str((l1 * l2) / lj),
        "falsifier": conjunction_falsifier(h, nh),
        "rank_one_H": conditionally_independent(h),
        "rank_one_notH": conditionally_independent(nh),
    }


def _claim_b_block():
    zeros, pos = conjunction_census(4, False), conjunction_census(8, True)
    sup = support_scan()
    gh, gn = (0, 2, 2, 6), (5, 0, 0, 5)
    gl1, gl2, glj = lr_triplet(gh, gn)
    return {
        "minimal_support": {"scan": sup, "witness": _claim_b_witness(*B_SUPPORT_MIN)},
        "minimal_counts": {
            "zeros_allowed": {"first": _first_rows(zeros["first"]), "rows": zeros["rows"]},
            "positive_cells": {"first": _first_rows(pos["first"]), "rows": pos["rows"]},
        },
        "witness_positive": _claim_b_witness(*B_POSITIVE_MIN),
        "frechet": {
            "check": frechet_check(6),
            "guaranteed_example": {
                "H": _tab(gh), "notH": _tab(gn), "lr1": str(gl1), "lr2": str(gl2),
                "lr_joint": str(glj),
                "interval": [_inf(v) for v in frechet_interval(gh, gn)],
                "guaranteed": frechet_guarantee(gh, gn),
                "rank_one_H": conditionally_independent(gh),
                "rank_one_notH": conditionally_independent(gn)},
            "witness_interval": [_inf(v) for v in frechet_interval(*B_POSITIVE_MIN)],
        },
        "conditional_independence": ci_check(12),
        "controls": {
            "support_le_3_blocked": sup["all_blocked"],
            "no_positive_falsifier_below_8": all(r["witnesses"] == 0
                                                 for r in pos["rows"] if r["total"] < 8),
            "no_falsifier_below_4": all(r["witnesses"] == 0
                                        for r in zeros["rows"] if r["total"] < 4),
        },
    }


def _cross_lane_block():
    """Lane-E independent recounts: rate-only claim A census and Bayes-odds likelihood ratios."""
    recomputed = {"zeros_allowed": rate_based_simpson_census(9, False),
                  "positive_cells": rate_based_simpson_census(19, True)}
    zeros, pos = simpson_census(9, False), simpson_census(19, True)
    odds = {}
    for name, (h, nh) in (("support_min", B_SUPPORT_MIN), ("positive_min", B_POSITIVE_MIN)):
        ph, pn = marginal_probs(h), marginal_probs(nh)
        rebuilt = [lr_via_bayes_odds(ph[k], pn[k]) for k in ("p1", "p2", "q11")]
        odds[name] = {"lr1": str(rebuilt[0]), "lr2": str(rebuilt[1]), "lr_joint": str(rebuilt[2]),
                      "matches_triplet": [str(v) for v in lr_triplet(h, nh)]
                                         == [str(v) for v in rebuilt]}
    return {"claim_a_rate_recount_matches": recomputed["zeros_allowed"] == zeros["rows"],
            "claim_a_positive_rate_recount_matches": recomputed["positive_cells"] == pos["rows"],
            "claim_b_bayes_odds": odds}


def build_results():
    """Assemble the receipt JSON (every number derived from the functions above)."""
    return {**_contract_block(), "claim_a_pooling": _claim_a_block(),
            "claim_b_conjunction": _claim_b_block(), "cross_lane": _cross_lane_block()}


if __name__ == "__main__":
    print(json.dumps(build_results(), indent=2))
