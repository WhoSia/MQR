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


def simulate_hit(nu, design, b=SIM_B, seed=SIM_SEED):
    """Seeded Monte Carlo hit rates P0(sup_{n<=k} e_n >= 1/20) at CHECKPOINTS for a t_nu null.

    design='disjoint': each gap is preceded by its own w = nu + 1 returns (i.i.d. increments).
    design='rolling': a gap at every index along one return path (dependent increments).
    """
    if design not in ("disjoint", "rolling"):
        raise ValueError("design must be disjoint or rolling")
    rng = np.random.default_rng(seed)
    w, n_max = nu + 1, max(CHECKPOINTS)
    lam, scale = np.asarray(LAMBDAS), np.sqrt(1.0 - 2.0 * np.asarray(LAMBDAS))
    rolling = rng.standard_normal((b, w + n_max)) if design == "rolling" else None
    q, hit, out = np.zeros(b), np.zeros(b, dtype=bool), {}
    for n in range(1, n_max + 1):
        if rolling is None:
            win, gap = rng.standard_normal((b, w)), rng.standard_normal(b)
        else:
            win, gap = rolling[:, n - 1:n - 1 + w], rolling[:, n - 1 + w]
        q += gap * gap / win.var(axis=1, ddof=1)
        with np.errstate(over="ignore"):
            e = np.mean(np.exp(q[:, None] * lam) * scale ** n, axis=1)
        hit |= e >= LEVEL
        if n in CHECKPOINTS:
            out[n] = float(hit.mean())
    return out


def repair_hit_rate(nu=4, b=SIM_B, seed=SIM_SEED):
    """Seeded MC of the capped-F e-process under i.i.d. F_{1,nu}: P0(sup_{n<=100} e_n >= 20)."""
    from studentized_gap_v58 import capped_f_moment, one_step_threshold

    cap, n_max = one_step_threshold(ALPHA), max(CHECKPOINTS)
    ms = np.asarray([capped_f_moment(lam, nu, cap) for lam in LAMBDAS])
    z = np.minimum(np.random.default_rng(seed).f(1, nu, size=(b, n_max)), cap)
    q, e = np.cumsum(z, axis=1), np.zeros((b, n_max))
    for j, lam in enumerate(LAMBDAS):
        with np.errstate(over="ignore"):
            e += np.exp(q * lam) / ms[j] ** np.arange(1, n_max + 1) / len(LAMBDAS)
    return float((e >= LEVEL).any(axis=1).mean())


def build_results():
    """Receipt: exact N <= 3 quadrature, seeded MC at CHECKPOINTS, capped-F repair hit rate."""
    exact = {str(nu): [exact_sup_hit(nu, n) for n in EXACT_N] for nu in EXACT_NUS}
    sim = {}
    for design in ("disjoint", "rolling"):
        sim[design] = {}
        for nu in SIM_NUS:
            rates = simulate_hit(nu, design)
            sim[design][str(nu)] = [rates[k] for k in CHECKPOINTS]
    return {
        "alpha": ALPHA, "exact_nus": list(EXACT_NUS), "sim_nus": list(SIM_NUS),
        "checkpoints": list(CHECKPOINTS), "sim_b": SIM_B, "sim_seed": SIM_SEED,
        "mc_se_rule": "sqrt(p * (1 - p) / sim_b)",
        "exact_sup_hit_by_nu_n1_n2_n3": exact,
        "sim_sup_hit_by_design_nu": sim,
        "repair_capped_f_nu4_hit_rate_n100": repair_hit_rate(),
    }


def format_receipt(results):
    """JSON text with numeric arrays kept on one line (the committed receipt layout)."""
    text = json.dumps(results, indent=2)
    return re.sub(r"\[\s*([0-9eE.+\-,\s]+?)\s*\]",
                  lambda m: "[" + ", ".join(x.strip() for x in m.group(1).split(",")) + "]", text)


if __name__ == "__main__":
    print(format_receipt(build_results()))
