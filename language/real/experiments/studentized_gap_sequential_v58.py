#!/usr/bin/env python3
"""MQR 5.8 (2027-01-02): sequential hit rate of the 2027-01-01 gap e-process under a t_nu null.

Question: under i.i.d. t_nu increments (z_i^2 ~ F_{1, nu}, e.g. disjoint pre-gap windows),
does e_n = mean_j exp(lam_j Q_n) (1 - 2 lam_j)^(n/2) still satisfy P0(sup_{n<=N} e_n >= 1/alpha)
<= alpha at alpha = 1/20? Falsifier: a hit probability above 1/20 for some N. It is violated
from N = 1 for nu <= 2 and from N = 3 for nu = 4 (exact quadrature), and reaches 0.89 by
N = 100 for nu = 4 (seeded Monte Carlo). Exact adaptive quadrature for N <= 3; seeded numpy
Monte Carlo for larger N; two designs: disjoint blocks (w = nu + 1 returns precede each gap,
so increments are i.i.d.) and rolling (a gap at every index, so the window of gap i + 1
contains the gap-i return). Scope: the declared Gaussian return null only; the Monte Carlo
columns are simulation estimates, not exact values.
"""
from __future__ import annotations

import json
import math
import re

import numpy as np
from scipy import integrate, stats

from eprocess_gap_v58 import LAMBDAS

ALPHA = 0.05
LEVEL = 1.0 / ALPHA
EXACT_NUS = (1, 2, 4, 9, 19)
EXACT_N = (1, 2, 3)
SIM_NUS = (1, 2, 4, 9, 19, 49)
CHECKPOINTS = (1, 2, 3, 5, 25, 100)
SIM_B = 20000
SIM_SEED = 20270102


def e_at(q, n, lambdas=LAMBDAS):
    """The 2027-01-01 e_n at Q_n = q after n looks: mean_j exp(lam_j q) (1 - 2 lam_j)^(n/2)."""
    return sum(math.exp(lam * q) * (1.0 - 2.0 * lam) ** (n / 2.0) for lam in lambdas) / len(lambdas)


def q_star(n, level=LEVEL):
    """Q_n where e_n equals `level` (e_n increases in q): bisection to float precision."""
    lo, hi = 0.0, 1.0
    while e_at(hi, n) < level:
        hi *= 2.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if e_at(mid, n) < level:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def _root_pdf(t, nu):
    """density of sqrt(Z) for Z ~ F_{1, nu} at t > 0: 2 g (1 + t^2 / nu)^(-(nu + 1) / 2)."""
    g = math.gamma((nu + 1) / 2.0) / (math.sqrt(nu * math.pi) * math.gamma(nu / 2.0))
    return 2.0 * g * (1.0 + t * t / nu) ** (-(nu + 1) / 2.0)


def _sf(z, nu):
    return 0.0 if z <= 0.0 else float(stats.f.sf(z, 1, nu))


def exact_sup_hit(nu, n_max):
    """Exact P0(sup_{n<=n_max} e_n >= 1/20) for i.i.d. F_{1,nu} increments, n_max in {1,2,3}.

    e_n >= 1/20 iff Q_n >= q_star(n). Integrate over t_i = sqrt(z_i) so the z^-1/2 endpoint
    singularity of the F_{1,nu} density disappears; the no-earlier-hit region is direct.
    """
    if n_max not in EXACT_N:
        raise ValueError("n_max must be 1, 2 or 3")
    q1, q2, q3 = (q_star(n) for n in EXACT_N)
    t1_max = math.sqrt(q1)
    p1 = _sf(q1, nu)
    if n_max == 1:
        return p1
    p2 = integrate.quad(lambda t1: _root_pdf(t1, nu) * _sf(q2 - t1 * t1, nu), 0.0, t1_max,
                        epsabs=1e-13, epsrel=1e-12, limit=200)[0]
    if n_max == 2:
        return p1 + p2
    p3 = integrate.quad(lambda t1: _root_pdf(t1, nu) * integrate.quad(
        lambda t2: _root_pdf(t2, nu) * _sf(q3 - t1 * t1 - t2 * t2, nu), 0.0,
        math.sqrt(q2 - t1 * t1), epsabs=1e-12, epsrel=1e-11, limit=200)[0], 0.0, t1_max,
        epsabs=1e-10, epsrel=1e-9, limit=100)[0]
    return p1 + p2 + p3
