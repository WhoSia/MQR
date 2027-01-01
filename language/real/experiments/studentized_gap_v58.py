#!/usr/bin/env python3
"""MQR 5.8 (2027-01-02): the studentized gap statistic has a t null, not a Gaussian one.

Question: the 2027-01-01 side-control (eprocess_gap_v58.py) declares that, under the null,
z_i = R_i / sqrt(dt_i * sigma2_hat_i) -- sigma2_hat_i the unbiased variance of the w returns
strictly before gap i -- is i.i.d. N(0, 1). With sigma2_hat_i estimated from a finite window,
(w - 1) sigma2_hat_i / sigma^2 ~ chi^2_{w-1} is independent of the gap return under i.i.d.
N(0, sigma^2) returns, so z_i ~ t_{w-1} (nu = w - 1) and z_i^2 ~ F_{1, nu}, not chi^2_1.
Falsifiers: a one-step tail P0(e_1 >= 1/alpha) above alpha at the 1/alpha threshold, a
divergent E0[exp(lam z^2)], or a sequential hit rate above alpha. All three hold.
Repair: cap z^2 at c and calibrate each factor to F_{1, nu} (capped_f_moment); under
i.i.d. F_{1, nu} increments the result is a nonnegative martingale with E0 = 1.
Scope: exact t/F laws and one-step tails under the declared Gaussian return null; no data,
no empirical claim; the 2027-01-01 arithmetic on a given z^2 sequence is unchanged.
"""
from __future__ import annotations

import json
import math

from scipy import integrate, stats

from eprocess_gap_v58 import LAMBDAS, e_process, gap_z, pre_window_var

ALPHAS = (0.05, 0.01)
NUS = (1, 2, 4, 9, 19, 49, 99)  # nu = w - 1 for a pre-gap window of w returns
CAP_NU = 4  # declared repair design: w = 5 pre-gap returns


def studentized_squared(returns, index, window, dt=1.0):
    """z^2 through the 2027-01-01 pipeline: gap_z(R, dt, pre_window_var(...)) squared."""
    z = gap_z(returns[index], dt, pre_window_var(returns, index, window))
    return z * z


def one_step_threshold(alpha):
    """z^2 at which the Gaussian-calibrated e_1(z^2) equals 1 / alpha (e_1 is increasing)."""
    if not (0.0 < alpha < 1.0):
        raise ValueError("alpha must lie in (0, 1)")
    level = 1.0 / alpha
    lo, hi = 0.0, 1.0
    while e_process([hi])[1] < level:
        hi *= 2.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if e_process([mid])[1] < level:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def f_tail(z2, nu):
    """P0(z^2 >= z2) for z ~ t_nu: the t_nu^2 = F_{1, nu} tail (double precision)."""
    if not (z2 > 0.0) or nu < 1:
        raise ValueError("z2 must be positive and nu >= 1")
    return float(stats.f.sf(z2, 1, nu))


def denominator_mass(lam, nu):
    """P(D <= 2 lam) for D = sigma2_hat / sigma^2 ~ chi^2_nu / nu; there E0[exp(lam z^2)|D] = +inf."""
    if not (0.0 < lam < 0.5) or nu < 1:
        raise ValueError("lam must lie in (0, 1/2) and nu >= 1")
    return float(stats.chi2.cdf(2.0 * lam * nu, nu))


def truncated_moment(lam, nu, zmax):
    """Integral of exp(lam z) f_{F_{1,nu}}(z) over z in [0, zmax]; it rises without bound."""
    if not (0.0 < lam < 0.5) or nu < 1 or not (zmax > 0.0):
        raise ValueError("bad lam, nu or zmax")

    def integrand(t):  # z = t^2 removes the z^-1/2 endpoint singularity
        z = t * t
        return 2.0 * t * math.exp(lam * z) * stats.f.pdf(z, 1, nu)

    return float(integrate.quad(integrand, 0.0, math.sqrt(zmax), epsabs=1e-9, epsrel=1e-12, limit=400)[0])


def capped_f_moment(lam, nu, cap):
    """E_{F_{1,nu}}[exp(lam * min(Z, cap))]: finite for every finite cap, the F-calibrated factor."""
    if not (0.0 < lam < 0.5) or nu < 1 or not (cap > 0.0):
        raise ValueError("bad lam, nu or cap")

    def integrand(t):
        z = t * t
        return 2.0 * t * math.exp(lam * z) * stats.f.pdf(z, 1, nu)

    body = integrate.quad(integrand, 0.0, math.sqrt(cap), epsabs=1e-14, epsrel=1e-13, limit=200)[0]
    return float(body + math.exp(lam * cap) * stats.f.sf(cap, 1, nu))


def capped_e_process(z2s, nu=CAP_NU, cap=None, lambdas=LAMBDAS):
    """e_0..e_n, e_k = mean_j prod_{i<=k} exp(lam_j * min(z_i^2, cap)) / M_j(nu, cap).

    Under i.i.d. F_{1, nu} increments each factor has mean 1, so e_k is a nonnegative
    martingale with E0[e_k] = 1 and Ville gives P0(sup_k e_k >= 1/alpha) <= alpha.
    cap=None takes the 1/alpha = 20 one-step threshold of the Gaussian calibration.
    """
    if cap is None:
        cap = one_step_threshold(0.05)
    ms = [capped_f_moment(lam, nu, cap) for lam in lambdas]
    prod = [1.0] * len(lambdas)
    out = [1.0]
    for z2 in z2s:
        if not math.isfinite(z2) or z2 < 0.0:
            raise ValueError("z^2 must be finite and non-negative")
        step = min(z2, cap)
        for j, (lam, m) in enumerate(zip(lambdas, ms)):
            expo = math.exp(lam * step) if lam * step <= 709.0 else float("inf")
            prod[j] = prod[j] * expo / m
        out.append(sum(prod) / len(lambdas))
    return out


def build_results():
    """Receipt: thresholds, one-step t tails, denominator mass, capped-F repair numbers."""
    th = {str(a): one_step_threshold(a) for a in ALPHAS}
    tails = {str(a): {str(nu): f_tail(th[str(a)], nu) for nu in NUS} for a in ALPHAS}
    exceed = {str(a): [nu for nu in NUS if tails[str(a)][str(nu)] > a] for a in ALPHAS}
    mass = {str(nu): denominator_mass(max(LAMBDAS), nu) for nu in NUS}
    growth = {str(z): truncated_moment(0.0625, CAP_NU, z) for z in (10, 100, 300, 1000, 3000)}
    cap = th["0.05"]
    moments = [capped_f_moment(lam, CAP_NU, cap) for lam in LAMBDAS]
    at_cap = [math.exp(lam * cap) / m for lam, m in zip(LAMBDAS, moments)]
    return {
        "alphas": list(ALPHAS), "nus": list(NUS), "lambdas": list(LAMBDAS),
        "one_step_threshold": th, "one_step_tail": tails,
        "one_step_tail_exceeds_alpha": exceed, "denominator_mass_le_2lam_max": mass,
        "truncated_moment_lam_1_16_nu_4": growth,
        "capped_f": {"nu": CAP_NU, "cap": cap, "moment_by_lambda": moments,
                     "step_factor_at_cap": at_cap, "mixture_at_cap": sum(at_cap) / len(at_cap)},
    }


if __name__ == "__main__":
    print(json.dumps(build_results(), indent=2))
