#!/usr/bin/env python3
"""MQR 5.8 side-control (2027-01-01): leakage-free e-process over the gap statistic Q.

Question: with z_i = R_i / sqrt(dt_i * sigma2_i) and sigma2_i the unbiased sample variance of
the pre-gap returns only, does the fixed mixture

    e_n = mean_j exp(lam_j * Q_n) * (1 - 2 * lam_j)^(n / 2),  Q_n = sum_{i<=n} z_i^2,

satisfy E0[exp(lam z^2) * sqrt(1 - 2 lam)] = 1 under the null z_i ~ N(0, 1) i.i.d. (a nonnegative
martingale, so Ville gives P0(sup_n e_n >= 1/alpha) <= alpha), and do dt <= 0, sigma2 <= 0,
NaN/Inf and lam outside (0, 1/2) fail closed? Falsifier: a boundary input returning a finite
value, a lam whose one-step expectation is not 1, or a prefix changed by later observations.
Scope: arithmetic and the causality invariant only; no data and no empirical claim.
"""
from __future__ import annotations

import json
from math import exp, fsum, isfinite, sqrt

# Fixed a priori (not tuned): under the null each lam gives E0[exp(lam z^2) sqrt(1 - 2 lam)] = 1.
LAMBDAS = (0.0625, 0.125, 0.25, 0.375)
MAX_LOG = 709.0  # exp overflows above ~709.78; e = +inf is still a valid extended e-value


def _finite(*xs):
    if not all(isfinite(x) for x in xs):
        raise ValueError("non-finite input")


def pre_window_var(returns, index, window):
    """Unbiased variance of the `window` returns strictly before `index` (never at/after it)."""
    if window < 2:
        raise ValueError("window must be >= 2")
    past = list(returns[max(0, index - window):index])
    if len(past) < 2:
        raise ValueError("fewer than two pre-gap returns")
    _finite(*past)
    mu = fsum(past) / len(past)
    var = fsum((x - mu) ** 2 for x in past) / (len(past) - 1)
    if not var > 0:
        raise ValueError("sigma2_hat = 0: z is undefined, abstain")
    return var


def gap_z(r, dt, sigma2):
    """z = R / sqrt(dt * sigma2); dt <= 0 or sigma2 <= 0 or any non-finite input raises."""
    _finite(r, dt, sigma2)
    if not (dt > 0 and sigma2 > 0):
        raise ValueError("dt <= 0 or sigma2 <= 0: the gap statistic is undefined")
    return r / sqrt(dt * sigma2)


def e_process(z2s, lambdas=LAMBDAS):
    """Prefix e-values e_0..e_n (e_0 = 1); each e_k uses z2s[:k] only, so later values leak 0."""
    for lam in lambdas:
        if not (0.0 < lam < 0.5):
            raise ValueError("lambda outside (0, 1/2): the Gaussian moment does not exist")
    w = 1.0 / len(lambdas)
    q, out = 0.0, [1.0]
    for k, z2 in enumerate(z2s, 1):
        if not isfinite(z2) or z2 < 0:
            raise ValueError("z^2 must be finite and non-negative")
        q += z2
        out.append(fsum(w * (exp(lam * q) if lam * q < MAX_LOG else float("inf"))
                        * (1 - 2 * lam) ** (k / 2) for lam in lambdas))
    return out


def build_results():
    z2 = [1.0, 0.25, 4.0, 0.0, 2.25]
    returns = [0.01, -0.02, 0.015, 0.005, 0.03]
    refused = {}
    for name, call in {
        "dt_zero": lambda: gap_z(1.0, 0.0, 1.0), "dt_negative": lambda: gap_z(1.0, -3.0, 1.0),
        "sigma2_zero": lambda: gap_z(1.0, 2.0, 0.0), "r_nan": lambda: gap_z(float("nan"), 2.0, 1.0),
        "sigma2_inf": lambda: gap_z(1.0, 2.0, float("inf")), "z2_negative": lambda: e_process([-1.0]),
        "z2_nan": lambda: e_process([float("nan")]), "lam_half": lambda: e_process([1.0], (0.5,)),
        "flat_window": lambda: pre_window_var([0.1, 0.1, 0.2], 2, 5),
        "one_return": lambda: pre_window_var([0.2, 0.3], 1, 5),
    }.items():
        try:
            call()
            refused[name] = False
        except ValueError:
            refused[name] = True
    return {"lambdas": list(LAMBDAS), "z2_sequence": z2, "e_process": e_process(z2),
            "pre_window_var_index3_window4": pre_window_var(returns, 3, 4),
            "refused_by_ValueError": refused}


if __name__ == "__main__":
    print(json.dumps(build_results(), indent=2))
