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
