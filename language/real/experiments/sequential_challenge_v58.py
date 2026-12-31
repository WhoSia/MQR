#!/usr/bin/env python3
"""Test E (MQR 5.8 visibility note, 2026-12-31): sequential stopping at the two frozen worlds.

p_low = 1/20 (retire optimal), p_high = 1/5 (preserve optimal), alpha = 1/20 on both errors.
Exact Fractions on the state lattice (no Monte Carlo). Wald SPRT: stop at LR = 4^k (16/19)^(n-k)
>= 19 (preserve) or <= 1/19 (retire); majority (LR > 1) at the cap.
"""
from __future__ import annotations

import json
from fractions import Fraction
from math import log

F = Fraction
P0, P1, ALPHA, A, CAP = F(1, 20), F(1, 5), F(1, 20), F(19), 49


def lr(n, k):
    return F(4) ** k * F(16, 19) ** (n - k)


def lattice(nmax, p, act):
    """Exact states n < nmax: (early preserve, early retire, cap mass vector, E_p[N])."""
    w, pres, ret, e = [F(1)], F(0), F(0), F(0)
    for n in range(nmax):
        nxt = [F(0)] * (n + 2)
        for k, m in enumerate(w):
            if not m: continue
            a = act(n, k)
            if a == "preserve":
                pres += m
            elif a == "retire":
                ret += m
            else:
                nxt[k] += m * (1 - p)
                nxt[k + 1] += m * p
        e += sum(nxt)
        w = nxt
    return pres, ret, w, e


def band(c):
    """LR band: preserve at LR >= c, retire at LR <= 1/c, else continue."""
    inv = 1 / c
    def act(n, k):
        L = lr(n, k)
        return "preserve" if L >= c else "retire" if L <= inv else "continue"
    return act


def majority(nmax, c=A):
    """Wald band below the cap, majority at the cap: (alpha, beta, E0, E1)."""
    ep0, _, w0, e0 = lattice(nmax, P0, band(c))
    _, er1, w1, e1 = lattice(nmax, P1, band(c))
    k0 = sum(m for k, m in enumerate(w0) if lr(nmax, k) > 1)
    k1 = sum(m for k, m in enumerate(w1) if lr(nmax, k) > 1)
    return ep0 + k0, er1 + sum(w1) - k1, e0, e1


def terminal(nmax, c=A):
    """Wald band below the cap; at the cap preserve if k > j, retire if k < j, preserve at j with
    probability gamma: the cap rule minimising max(alpha, beta).
    Returns (m, j, gamma, alpha, beta, E0, E1)."""
    ep0, _, w0, e0 = lattice(nmax, P0, band(c))
    _, er1, w1, e1 = lattice(nmax, P1, band(c))
    best = None
    for j in range(nmax + 1):
        a0, b1 = ep0 + sum(w0[j + 1:]), er1 + sum(w1[:j])
        den = w0[j] + w1[j]
        g = min(max((b1 + w1[j] - a0) / den if den else F(0), F(0)), F(1))
        al, be = a0 + g * w0[j], b1 + (1 - g) * w1[j]
        if best is None or max(al, be) < best[0]:
            best = (max(al, be), j, g, al, be, e0, e1)
    return best

def wald_bounds():
    """Wald-Wolfowitz ASN lower bound at alpha = beta = 1/20 (transcendental, double precision)."""
    d0 = 0.05 * log(0.05 / 0.2) + 0.95 * log(0.95 / 0.8)
    d1 = 0.2 * log(0.2 / 0.05) + 0.8 * log(0.8 / 0.95)
    num = 0.05 * log(0.05 / 0.95) + 0.95 * log(0.95 / 0.05)
    return num / d0, num / d1

def build_results():
    a, b, e0, e1 = majority(800)
    lb0, lb1 = wald_bounds()
    a49, b49, e0_49, e1_49 = majority(CAP)
    m, j, g, al49, be49, _, _ = terminal(CAP)
    c_star = next(c for c in range(2, 200) if terminal(CAP, F(c))[0] <= ALPHA)
    mc, jc, gc, alc, bec, ec0, ec1 = terminal(CAP, F(c_star))
    return {
        "alpha": str(ALPHA), "worlds": {"low": "1/20", "high": "1/5"}, "fixed_test_d_n49": {"n": 49, "alpha_float": 0.047716273671712696, "beta_float": 0.047716273671712696},
        "wald_sprt_unbounded": {"cap": 800, "alpha_float": float(a), "beta_float": float(b), "E0_float": float(e0), "E1_float": float(e1), "both_le_alpha": a <= ALPHA and b <= ALPHA, "ww_bound_E0_float": lb0, "ww_bound_E1_float": lb1, "overshoot_E0_float": float(e0) - lb0, "overshoot_E1_float": float(e1) - lb1, "worst_E_p_float_scan": 44.20906480821152, "worst_E_p_at_float_scan": 0.10398331234731534},
        "cap49_majority": {"alpha_float": float(a49), "beta_float": float(b49), "E0_float": float(e0_49), "E1_float": float(e1_49), "qualifies": False},
        "cap49_optimal_terminal": {"minimax_float": float(m), "j": j, "gamma_exact": str(g), "gamma_float": float(g), "alpha_float": float(al49), "beta_float": float(be49), "qualifies": m <= ALPHA},
        "cap49_tuned": {"c": c_star, "minimax_float": float(mc), "j": jc, "gamma_exact": str(gc), "gamma_float": float(gc), "alpha_float": float(alc), "beta_float": float(bec), "E0_float": float(ec0), "E1_float": float(ec1), "qualifies": mc <= ALPHA, "equal_errors": alc == bec},
    }


if __name__ == "__main__":
    print(json.dumps(build_results(), indent=2))
