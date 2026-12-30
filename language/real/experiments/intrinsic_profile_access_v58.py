#!/usr/bin/env python3
"""MQR 5.8 — intrinsic-profile freedom and the limits of waveform access (2026-12-25).

Extends research/mqr_58_waveform_cumulant_access_20261225.md (the L1–L4 access
ladder and the third-moment counterexample) on the open question it states:
when every intrinsic cumulant is a free function of frequency, does any finite
list of profile moments identify the propagation parameter A, and what does a
bounded-cumulant condition buy instead?

Model (same constructed one as the preceding file):
    x(f) = (81 MHz / f)^2,  W = A x^2,
    Drake (1971) p.76 kernel h(t) = (2t/W^2) exp(-sqrt(2) t / W),
    i.e. u = sqrt(2) t / W ~ Gamma(2,1) with density u exp(-u),
    observed waveform = intrinsic profile P_f  *  D(W_f).
Cumulants add under convolution:
    kappa_n^obs(f) = kappa_n^I(f) + a_n A^n x(f)^{2n},   n >= 1.
a_n is re-derived here from E[t^k] = (W/sqrt(2))^k (k+1)! and checked by quadrature.
The printed Eq. (1) is u = sqrt(2) t / W (square root over 2 only), not
sqrt(2t/W); the 2026-12-25 sqrt(2t/W) reading is superseded (see
research/mqr_58_eq1_kernel_correction_20261226.md).

Tests (precommit: data/mqr_58_intrinsic_profile_nonidentifiability_plan_20261225.json):
  T1 convolution-swap counterexample (A vs A' give an identical observed waveform);
  T2 bounded-cumulant partial-identification interval and its tight adversarial pair;
  T3 any single frequency-invariant cumulant order recovers A;
  T4 negative-control tolerances.

Standard library only. Prints one JSON receipt to stdout.
"""
from fractions import Fraction as Q
import json
import math
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))

from mqr_kernels import simpson_accumulate  # noqa: E402  (stdlib ctypes loader, crates/mqr-kernels)

FREQS_FULL = (Q(161, 2), Q(163, 2), Q(60), Q(40))    # 80.5, 81.5, 60, 40 MHz
FREQ_LABELS = {Q(161, 2): 80.5, Q(163, 2): 81.5, Q(60): 60.0, Q(40): 40.0,
               Q(160): 160.0, Q(120): 120.0}
A_TRUE = Q(1, 10)
A_RIVAL = Q(1, 20)
PAIRS = ((Q(161, 2), Q(163, 2)), (Q(60), Q(163, 2)), (Q(40), Q(163, 2)),
         (Q(40), Q(160)), (Q(60), Q(160)), (Q(40), Q(120)))

TOL_MOMENT = 1e-9
TOL_RECOVER = 1e-10


class QSqrt2:
    """Exact number a + b*sqrt(2) with Fraction a, b (odd kernel cumulant orders)."""
    __slots__ = ("a", "b")

    def __init__(self, a=0, b=0):
        self.a = a if isinstance(a, Q) else Q(a)
        self.b = b if isinstance(b, Q) else Q(b)

    @staticmethod
    def _coerce(other):
        if isinstance(other, QSqrt2):
            return other
        if isinstance(other, Q):
            return QSqrt2(other)
        return QSqrt2(Q(other))

    def __add__(self, other):
        other = self._coerce(other)
        return QSqrt2(self.a + other.a, self.b + other.b)

    __radd__ = __add__

    def __neg__(self):
        return QSqrt2(-self.a, -self.b)

    def __sub__(self, other):
        other = self._coerce(other)
        return QSqrt2(self.a - other.a, self.b - other.b)

    def __rsub__(self, other):
        return self._coerce(other) - self

    def __mul__(self, other):
        other = self._coerce(other)
        return QSqrt2(self.a * other.a + 2 * self.b * other.b,
                      self.a * other.b + self.b * other.a)

    __rmul__ = __mul__

    def __truediv__(self, other):
        other = self._coerce(other)
        den = other.a * other.a - 2 * other.b * other.b
        return QSqrt2((self.a * other.a - 2 * self.b * other.b) / den,
                      (self.b * other.a - self.a * other.b) / den)

    def __rtruediv__(self, other):
        return self._coerce(other) / self

    def __pow__(self, n):
        result = QSqrt2(1)
        base = self if n >= 0 else QSqrt2(1) / self
        for _ in range(abs(n)):
            result = result * base
        return result

    def __float__(self):
        return float(self.a) + float(self.b) * math.sqrt(2.0)

    def __abs__(self):
        return abs(float(self))

    def __lt__(self, other):
        return float(self) < float(other)

    def __le__(self, other):
        return float(self) <= float(other)

    def __gt__(self, other):
        return float(self) > float(other)

    def __ge__(self, other):
        return float(self) >= float(other)

    def __eq__(self, other):
        other = self._coerce(other)
        return self.a == other.a and self.b == other.b

    def __str__(self):
        if self.b == 0:
            return str(self.a)
        if self.a == 0:
            if self.b == 1:
                return "sqrt(2)"
            if self.b == -1:
                return "-sqrt(2)"
            return f"{self.b}*sqrt(2)"
        sign = "+" if self.b > 0 else "-"
        return f"{self.a}{sign}{abs(self.b)}*sqrt(2)"


def x_of(f):
    return (Q(81) / Q(f)) ** 2


def drake_raw_moments_at_W1(kmax):
    """E[t^k] for the Drake kernel at W=1, exact: (k+1)! / 2^(k/2)."""
    out = [Q(1)]
    for k in range(1, kmax + 1):
        f = Q(math.factorial(k + 1))
        if k % 2 == 0:
            out.append(QSqrt2(f / 2 ** (k // 2), 0))
        else:
            out.append(QSqrt2(0, f / 2 ** ((k + 1) // 2)))
    return out


def cumulants_from_moments(moments):
    """moments[0]=1; returns cumulants[1..K] for a centred-at-zero formula
    kappa_n = m_n - sum_{j=1}^{n-1} C(n-1, j-1) kappa_j m_{n-j} (valid for
    raw moments since kappa_1 = m_1)."""
    K = len(moments) - 1
    kappa = [Q(0)] * (K + 1)
    for n in range(1, K + 1):
        s = moments[n]
        for j in range(1, n):
            s -= Q(math.comb(n - 1, j - 1)) * kappa[j] * moments[n - j]
        kappa[n] = s
    return kappa


def drake_coefficients(kmax):
    raw = drake_raw_moments_at_W1(kmax)
    kappa = cumulants_from_moments(raw)
    return raw, kappa


def _drake_moments_quad(W_float, kmax, n=100000):
    """Composite Simpson in u = sqrt(2) t / W over [0, 80] for E[t^k] of the Drake kernel at W.

    The accumulator loop is mqr_kernels.simpson_accumulate: the std-only Rust
    kernel in crates/mqr-kernels when built, otherwise the same pure-Python
    loop (mqr_kernels.simpson_accumulate_py; MQR_KERNELS=0 forces it). The final
    scaling v * (h / 3) is unchanged from the Python original.
    """
    hi = 80.0
    h = hi / n
    acc = simpson_accumulate(W_float, n, kmax, hi)
    h3 = h / 3.0
    return [v * h3 for v in acc]


def swap_witness(coeffs):
    """T1: P_f = Q_f * D(A', f) and P'_f = Q_f * D(A, f) give identical observations."""
    kmax = 4
    rows = []
    worst_rel = 0.0
    worst_mass = 0.0
    for f in FREQS_FULL:
        x = x_of(f)
        W_a = float(A_TRUE) * float(x) ** 2
        W_r = float(A_RIVAL) * float(x) ** 2
        ma = _drake_moments_quad(W_a, kmax)
        mr = _drake_moments_quad(W_r, kmax)
        worst_mass = max(worst_mass, abs(ma[0] - 1.0), abs(mr[0] - 1.0))
        # Observed = D(A) * D(A'): raw moments of a sum of two independent variables.
        obs_num = []
        for k in range(kmax + 1):
            s = 0.0
            for j in range(k + 1):
                s += math.comb(k, j) * ma[j] * mr[k - j]
            obs_num.append(s)
        obs_num_cum = [float(v) for v in cumulants_from_moments([Q(v) for v in obs_num])]
        obs_exact_cum = [None]
        row = {"f_MHz": FREQ_LABELS[f], "x": float(x), "W_A": W_a, "W_Aprime": W_r,
               "cumulants_observed": {}, "cumulants_Q_delta0": {},
               "max_relative_error": 0.0}
        for n in range(1, kmax + 1):
            exact = coeffs[n] * (A_TRUE ** n + A_RIVAL ** n) * x ** (2 * n)
            rel = abs(obs_num_cum[n] - float(exact)) / abs(float(exact))
            row["cumulants_observed"][str(n)] = obs_num_cum[n]
            row["cumulants_Q_delta0"][str(n)] = float(exact)
            row["max_relative_error"] = max(row["max_relative_error"], rel)
        # Q = symmetric zero-mean two-point core, variance q = 0.25.
        q = 0.25
        q_mom = [1.0, 0.0, q, 0.0, q * q]  # moments of X in { -0.5, +0.5 } with p = 1/2
        obs_q_num = []
        for k in range(kmax + 1):
            s = 0.0
            for j in range(k + 1):
                s += math.comb(k, j) * q_mom[j] * obs_num[k - j]
            obs_q_num.append(s)
        obs_q_cum = [float(v) for v in cumulants_from_moments([Q(v) for v in obs_q_num])]
        q_cumulants_exact = [0.0, 0.0, q, 0.0, -2 * q * q]
        row["cumulants_with_two_point_core"] = {}
        row["two_point_core_expected"] = {}
        for n in range(1, kmax + 1):
            exact = float(coeffs[n] * (A_TRUE ** n + A_RIVAL ** n) * x ** (2 * n)) + q_cumulants_exact[n]
            rel = abs(obs_q_cum[n] - exact) / max(abs(exact), 1e-300)
            row["cumulants_with_two_point_core"][str(n)] = obs_q_cum[n]
            row["two_point_core_expected"][str(n)] = exact
            row["max_relative_error"] = max(row["max_relative_error"], rel)
        worst_rel = max(worst_rel, row["max_relative_error"])
        rows.append(row)
    return {"A": float(A_TRUE), "A_prime": float(A_RIVAL), "rows": rows,
            "max_quadrature_mass_error": worst_mass,
            "max_relative_error": worst_rel,
            "within_tolerance": worst_rel <= TOL_MOMENT and worst_mass <= TOL_MOMENT,
            "intrinsic_profiles": "true P_f = D(A' x^2), rival P'_f = D(A x^2); both proper "
                                  "densities on [0, inf) with unit mass and positive variance; "
                                  "they differ at every frequency because A != A'."}


def bounded_table(coeffs):
    """T2: contrasts, interval lengths and separation thresholds for A vs A'=0.1 vs 0.05."""
    rows = []
    for f1, f2 in PAIRS:
        x1, x2 = x_of(f1), x_of(f2)
        for n in (2, 3, 4):
            delta = x1 ** (2 * n) - x2 ** (2 * n)
            sens = float(coeffs[n] * delta)
            gap_an = float(abs(A_TRUE ** n - A_RIVAL ** n))
            total_len_power_per_W = 2.0 / sens          # length of A^n interval per unit W_n
            threshold_W = sens * gap_an / 2.0           # W_n* to separate the two A values
            len_A_at_A = total_len_power_per_W / (n * float(A_TRUE) ** (n - 1))
            rows.append({
                "pair_MHz": [FREQ_LABELS[f1], FREQ_LABELS[f2]], "order_n": n,
                "a_n": float(coeffs[n]), "Delta_n": float(delta), "sensitivity_a_n_Delta_n": sens,
                "interval_length_of_A_power_per_unit_W_n": total_len_power_per_W,
                "threshold_W_n_to_separate_A0.1_from_A0.05": threshold_W,
                "A_interval_length_at_A0.1_per_unit_W_n": len_A_at_A,
            })
    return rows


def adversarial_variance_pair(coeffs):
    """T2 witness, order n=2: true (A=0.10, v=[M,0]) vs rival (A'=0.11, v=[0,M']) match the
    observed variance contrast at 80.5 and 81.5 MHz with every intrinsic variance in [0, M]."""
    f1, f2 = Q(161, 2), Q(163, 2)
    x1, x2 = x_of(f1), x_of(f2)
    A, Ap = Q(1, 10), Q(11, 100)
    delta = x1 ** 4 - x2 ** 4
    a2 = coeffs[2]
    M = a2 * delta * (Ap ** 2 - A ** 2) / 2
    contrast_true = M + a2 * A ** 2 * delta
    contrast_rival = -M + a2 * Ap ** 2 * delta
    diff = abs(contrast_true - contrast_rival)
    D = contrast_true
    lo = (D - M) / (a2 * delta)
    hi = (D + M) / (a2 * delta)
    return {
        "pair_MHz": [80.5, 81.5], "A": float(A), "A_prime": float(Ap), "W_2_diameter_M": float(M),
        "true_intrinsic_variances": [float(M), 0.0], "rival_intrinsic_variances": [0.0, float(M)],
        "observed_variance_contrast_true": float(contrast_true),
        "observed_variance_contrast_rival": float(contrast_rival),
        "absolute_difference": float(diff),
        "feasible_A_squared_interval": [float(lo), float(hi)],
        "feasible_A_interval": [math.sqrt(float(lo)), math.sqrt(float(hi))],
        "interval_length_A_squared": float(hi - lo),
        "formula_2M_over_a2Delta": float(2 * M / (a2 * delta)),
        "rival_A_squared_equals_upper_endpoint": abs(float(Ap ** 2) - float(hi)) < 1e-12,
        "within_tolerance": float(diff) <= TOL_MOMENT,
        "note": "Intrinsic variance 0 is realized by a point-mass profile; M by any profile of "
                "variance M (e.g. zero-mean Gaussian). The centroid is absorbed by the free "
                "intrinsic arrival time at each frequency. Only the variance (K=2) is observed.",
    }


def invariant_order_recovery(coeffs):
    """T3: one frequency-invariant intrinsic cumulant order, other orders free.
    Observed kappa_n at frequency f depends only on the intrinsic cumulant of the
    same order n (additivity of cumulants), so free cumulants of other orders do
    not enter; the test uses only the order-n difference at 80.5 and 81.5 MHz."""
    A = A_TRUE
    freqs = FREQS_FULL
    rows = []
    for n, const_n in ((2, Q(1)), (3, Q(2, 5)), (4, Q(1, 5))):
        k_obs = [const_n + coeffs[n] * A ** n * x_of(f) ** (2 * n) for f in freqs]
        x1, x2 = x_of(freqs[0]), x_of(freqs[1])
        delta = x1 ** (2 * n) - x2 ** (2 * n)
        ratio = (k_obs[0] - k_obs[1]) / (coeffs[n] * delta)
        recovered = float(ratio) ** (1.0 / n)   # ratio == A^n > 0 exactly
        rows.append({
            "invariant_order_n": n, "constant_intrinsic_cumulant": float(const_n),
            "other_intrinsic_cumulant_orders": "free functions of frequency (unused)",
            "observed_kappa_n_per_frequency": [float(v) for v in k_obs],
            "recovered_A_from_two_frequencies": recovered,
            "relative_error": abs(recovered - float(A)) / float(A),
        })
    # Single-frequency recovery when the intrinsic third cumulant is zero (symmetry).
    single = []
    for f in FREQS_FULL:
        x = x_of(f)
        k3 = coeffs[3] * A ** 3 * x ** 6
        rec = float(k3 / (coeffs[3] * x ** 6)) ** (1.0 / 3.0)
        single.append({"f_MHz": FREQ_LABELS[f], "recovered_A": rec,
                       "relative_error": abs(rec - float(A)) / float(A)})
    worst = max([r["relative_error"] for r in rows] + [r["relative_error"] for r in single])
    return {"two_frequency_rows": rows, "single_frequency_symmetric_intrinsic": single,
            "max_relative_error": worst, "within_tolerance": worst <= TOL_RECOVER}


def main():
    raw, coeffs = drake_coefficients(6)
    # Independent quadrature check of the exact coefficients at W = 1.
    quad = _drake_moments_quad(1.0, 4)
    quad_cum = [float(v) for v in cumulants_from_moments([Q(v) for v in quad])]
    coeff_rel = {str(n): abs(quad_cum[n] - float(coeffs[n])) / abs(float(coeffs[n]))
                 for n in range(1, 5)}
    receipt = {
        "date": "2026-12-25",
        "corrected": "2026-12-26 — Drake (1971) Eq. (1) x = sqrt(2) Delta t / W (not sqrt(2t/W)); see research/mqr_58_eq1_kernel_correction_20261226.md",
        "phase": "MQR 5.8",
        "plan": "data/mqr_58_intrinsic_profile_nonidentifiability_plan_20261225.json",
        "model": "x=(81/f)^2; W=A x^2; Drake kernel cumulants kappa_n = a_n W^n; "
                 "kappa_n^obs(f)=kappa_n^I(f)+a_n A^n x^{2n}",
        "drake_coefficients_exact": {str(n): str(coeffs[n]) for n in range(1, 7)},
        "drake_coefficients_float": {str(n): float(coeffs[n]) for n in range(1, 7)},
        "drake_raw_moments_W1_exact": {str(k): str(raw[k]) for k in range(1, 7)},
        "coefficient_quadrature_check_W1": {"cumulants": quad_cum,
                                            "relative_error": coeff_rel,
                                            "within_tolerance": max(coeff_rel.values()) <= TOL_MOMENT},
        "swap_counterexample_T1": swap_witness(coeffs),
        "bounded_cumulant_table_T2": bounded_table(coeffs),
        "adversarial_variance_pair_T2": adversarial_variance_pair(coeffs),
        "invariant_order_recovery_T3": invariant_order_recovery(coeffs),
        "tolerances": {"moment": TOL_MOMENT, "recovery": TOL_RECOVER},
    }
    json.dump(receipt, sys.stdout, indent=2, ensure_ascii=False)
    print()


if __name__ == "__main__":
    main()
