#!/usr/bin/env python3
"""MQR 5.8 — waveform-cumulant access check and independent reproduction (2026-12-25).

1. Re-derives, with exact rational arithmetic where possible, the five-frequency
   design table, the 18 covariance cases, the 40-vs-60 MHz crossover and the
   same-chain-vs-calibration variance in
   research/mqr_58_frequency_access_noise_witness_20261224.md.
2. Re-derives the Drake (1971) p.76 delay kernel moments by independent
   quadrature and adds the third and fourth cumulants. The printed Eq. (1)
   is x = sqrt(2) Delta t / W (square root over 2 only), not sqrt(2t/W);
   the 2026-12-25 sqrt(2t/W) reading is superseded (see
   research/mqr_58_eq1_kernel_correction_20261226.md).
3. Tests whether the third central moment of the pulse profile separates the
   published two-moment counterexample, and constructs a three-moment
   counterexample when the intrinsic third cumulant is a free function of
   frequency.

Standard library only for the core (numpy only for the optional convolution
witness). Prints one JSON receipt to stdout.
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

NU1 = Q(161, 2)   # 80.5 MHz
NU2 = Q(163, 2)   # 81.5 MHz
FREQS = (81, 60, 120, 40, 160)

# Values printed in the 2026-12-25 result section (six significant figures).
PUBLISHED_DESIGN = {
    81: (-0.000152426, 26242.25, 8035.13),
    60: (0.676166, 199.98, 69.6797),
    120: (0.296316, 304.41, 105.319),
    40: (9.61301, 52.45, 18.4723),
    160: (0.553124, 221.45, 77.0487),
}
PUBLISHED_COVARIANCE = {
    "common": (18.4723, 18.4723, 18.4723, 18.4723, 18.4723, 18.4723),
    "new_channel_excess": (18.4723, 18.4726, 18.4752, 18.5016, 18.7629, 21.2000),
    "opposing_old_channel": (18.4723, 31.9945, 84.6488, 261.8838, 826.2931, 2612.3805),
}
LAMBDAS = (0, 1, 10, 100, 1000, 10000)
COV_DIRECTIONS = {
    "common": (1, 1, 1),
    "new_channel_excess": (0, 0, 1),
    "opposing_old_channel": (1, -1, 0),
}
PUBLISHED_CROSSOVER = 417141.7066


def x_of(nu):
    return (Q(81) / Q(nu)) ** 2


def design(f3):
    x1, x2, x3 = x_of(NU1), x_of(NU2), x_of(f3)
    k = (x3 - x1) * (x3 - x2)
    w1 = (x3 - x2) / (x1 - x2)
    w2 = 1 - w1
    threshold = 2 * (1 + abs(w1) + abs(w2)) / abs(k)
    variance_factor = (1 + w1 * w1 + w2 * w2) / (k * k)
    d = (-w1 / k, -w2 / k, 1 / k)
    return {
        "frequency_MHz": f3,
        "k": k,
        "w1": w1,
        "w2": w2,
        "threshold": threshold,
        "sd_factor": math.sqrt(float(variance_factor)),
        "d": d,
    }


def design_checks():
    rows = []
    worst_rel = 0.0
    for f3 in FREQS:
        z = design(f3)
        pk, pt, ps = PUBLISHED_DESIGN[f3]
        rel = {
            "k": abs(float(z["k"]) - pk) / abs(pk),
            "threshold": abs(float(z["threshold"]) - pt) / abs(pt),
            "sd_factor": abs(z["sd_factor"] - ps) / abs(ps),
        }
        worst_rel = max(worst_rel, *rel.values())
        rows.append({
            "frequency_MHz": f3,
            "k": float(z["k"]),
            "threshold": float(z["threshold"]),
            "sd_factor": z["sd_factor"],
            "relative_difference_from_published": rel,
        })
    return {"rows": rows, "max_relative_difference": worst_rel}


def covariance_checks(designs):
    out = {}
    worst_rel = 0.0
    reversals = []
    for name, v in COV_DIRECTIONS.items():
        vals = []
        for lam in LAMBDAS:
            best = None
            for f3 in FREQS:
                d = designs[f3]["d"]
                norm2 = float(d[0] * d[0] + d[1] * d[1] + d[2] * d[2])
                proj = float(d[0] * v[0] + d[1] * v[1] + d[2] * v[2])
                sd = math.sqrt(norm2 + lam * proj * proj)
                if best is None or sd < best[0]:
                    best = (sd, f3)
            vals.append({"lambda": lam, "winner_MHz": best[1], "winner_sd_factor": best[0]})
        pub = PUBLISHED_COVARIANCE[name]
        for rec, p in zip(vals, pub):
            rec["published_sd_factor"] = p
            rec["relative_difference"] = abs(rec["winner_sd_factor"] - p) / p
            worst_rel = max(worst_rel, rec["relative_difference"])
        winners = sorted({r["winner_MHz"] for r in vals})
        if winners != [40]:
            reversals.append({"direction": name, "winners": winners})
        out[name] = vals
    return {"cases": out, "max_relative_difference": worst_rel, "reversals_found": reversals}


def crossover_check(designs):
    sd40 = designs[40]["sd_factor"]
    sd60 = designs[60]["sd_factor"]
    k40 = float(designs[40]["k"])
    lam = (sd60 * sd60 - sd40 * sd40) / (1.0 / (k40 * k40))
    # The published expression multiplies by k^2: sd40^2 + lambda/k^2 = sd60^2.
    return {
        "lambda_crossover": lam,
        "published": PUBLISHED_CROSSOVER,
        "relative_difference": abs(lam - PUBLISHED_CROSSOVER) / PUBLISHED_CROSSOVER,
    }


def calibration_checks():
    pairs = [(1, 1), (10, 1), (100, 1), (10000, 1), (100, 10), (10000, 100),
             (100, 50), (1000, 100), (50, 10), (1, 100), (10000, 10000), (500, 7)]
    rows = []
    max_diff = 0.0
    for n, m in pairs:
        s1, s2 = Q(1), Q(9)  # sigma_y^2, sigma_z^2
        formula = s1 / n + s2 / m
        # Information matrix for (B, C): rows y carry (1,1), rows z carry (0,1).
        info = [[Q(n) / s1, Q(n) / s1], [Q(n) / s1, Q(n) / s1 + Q(m) / s2]]
        det = info[0][0] * info[1][1] - info[0][1] * info[1][0]
        inv00 = info[1][1] / det
        diff = abs(float(inv00 - formula))
        max_diff = max(max_diff, diff)
        rows.append({"N": n, "M": m, "variance_formula": float(formula), "variance_inverse_fisher": float(inv00)})
    return {"pairs": rows, "max_absolute_difference": max_diff,
            "N10000_M1": float(Q(1, 10000) + Q(9)),
            "N10000_M100": float(Q(1, 10000) + Q(9, 100))}


# Exact arithmetic in Q(sqrt(2)) as pairs (a, b) = a + b*sqrt(2).
def q2(a=0, b=0):
    return (Q(a), Q(b))


def q2_add(x, y):
    return (x[0] + y[0], x[1] + y[1])


def q2_sub(x, y):
    return (x[0] - y[0], x[1] - y[1])


def q2_mul(x, y):
    return (x[0] * y[0] + 2 * x[1] * y[1], x[0] * y[1] + x[1] * y[0])


def q2_scale(x, f):
    return (x[0] * f, x[1] * f)


def q2_float(x):
    return float(x[0]) + float(x[1]) * math.sqrt(2.0)


def q2_str(x):
    a, b = x
    if b == 0:
        return str(a)
    if a == 0:
        if b == 1:
            return "sqrt(2)"
        if b == -1:
            return "-sqrt(2)"
        return f"{b}*sqrt(2)"
    return f"{a}{'+' if b > 0 else '-'}{abs(b)}*sqrt(2)"


def kernel_cumulants():
    # x = sqrt(2) t / W has density x exp(-x), Gamma(shape 2, scale 1);
    # t = W x / sqrt(2), so E[t^k] = (W/sqrt(2))^k (k+1)!.
    def raw_at_W1(k):
        f = Q(math.factorial(k + 1))
        if k % 2 == 0:
            return q2(f / 2 ** (k // 2), 0)
        return q2(0, f / 2 ** ((k + 1) // 2))

    raw = {k: raw_at_W1(k) for k in range(1, 5)}
    m1, m2, m3, m4 = raw[1], raw[2], raw[3], raw[4]
    m1sq = q2_mul(m1, m1)
    central2 = q2_sub(m2, m1sq)
    central3 = q2_add(q2_sub(m3, q2_scale(q2_mul(m1, m2), Q(3))),
                      q2_scale(q2_mul(m1, m1sq), Q(2)))
    central4 = q2_sub(q2_add(q2_sub(m4, q2_scale(q2_mul(m1, m3), Q(4))),
                             q2_scale(q2_mul(m1sq, m2), Q(6))),
                      q2_scale(q2_mul(m1sq, m1sq), Q(3)))
    kappa4 = q2_sub(central4, q2_scale(q2_mul(central2, central2), Q(3)))
    analytic = {"E1": m1, "E2": m2, "E3": m3, "E4": m4,
                "mean": m1, "variance": central2, "central3": central3,
                "central4": central4, "kappa4": kappa4}

    # Independent composite Simpson quadrature in x = sqrt(2) t / W over [0, 80].
    # Accumulator loop: mqr_kernels.simpson_accumulate (the std-only Rust kernel
    # in crates/mqr-kernels when built, otherwise the same pure-Python loop;
    # MQR_KERNELS=0 forces the Python loop). The scaling v * h / 3 is unchanged.
    n = 400000
    hi = 80.0
    h = hi / n
    quad = simpson_accumulate(1.0, n, 4, hi)  # moments k = 0..4
    quad = [v * h / 3 for v in quad]
    q28 = {
        "area": quad[0],
        "mean": quad[1] / quad[0],
        "E2": quad[2] / quad[0],
        "E3": quad[3] / quad[0],
        "E4": quad[4] / quad[0],
    }
    q_central3 = q28["E3"] - 3 * q28["mean"] * q28["E2"] + 2 * q28["mean"] ** 3
    q_central4 = q28["E4"] - 4 * q28["mean"] * q28["E3"] + 6 * q28["mean"] ** 2 * q28["E2"] - 3 * q28["mean"] ** 4
    q_var = q28["E2"] - q28["mean"] ** 2
    q_k4 = q_central4 - 3 * q_var ** 2
    rel = {
        "area": abs(q28["area"] - 1),
        "mean": abs(q28["mean"] - q2_float(m1)) / q2_float(m1),
        "variance": abs(q_var - q2_float(central2)) / q2_float(central2),
        "central3": abs(q_central3 - q2_float(central3)) / q2_float(central3),
        "central4": abs(q_central4 - q2_float(central4)) / q2_float(central4),
        "kappa4": abs(q_k4 - q2_float(kappa4)) / q2_float(kappa4),
    }
    return {
        "analytic_at_W1": {k: q2_str(v) for k, v in analytic.items()},
        "quadrature_at_W1": {"area": q28["area"], "mean": q28["mean"], "variance": q_var,
                              "central3": q_central3, "central4": q_central4, "kappa4": q_k4},
        "max_relative_difference": max(rel.values()),
        "relative_difference": rel,
        "scaling": "kappa_n(W) = coefficient_n * W^n; W = A x^2 with x = (81/f)^2",
    }


def two_moment_counterexample():
    A, B, q = 0.1, 0.2, 1.0
    A2 = 0.05
    s2 = math.sqrt(2.0)
    B2 = B + s2 * (A - A2)
    rows = []
    max_diff = 0.0
    for f in (80.5, 81.5, 60):
        x = (81.0 / f) ** 2
        c1 = B + s2 * A
        c2 = B2 + s2 * A2
        v1 = q + A ** 2 * x ** 4
        q2 = q + (A ** 2 - A2 ** 2) * x ** 4
        v2 = q2 + A2 ** 2 * x ** 4
        max_diff = max(max_diff, abs(c1 - c2), abs(v1 - v2))
        rows.append({"f_MHz": f, "x": x, "centroid_1": c1, "centroid_2": c2,
                     "variance_1": v1, "variance_2": v2, "q2": q2})
    return {"rows": rows, "max_absolute_moment_difference": max_diff, "q2_min": min(r["q2"] for r in rows)}


def _two_point_for(q, c):
    """Zero-mean two-point distribution with variance q and third central moment c."""
    if q <= 0:
        raise ValueError("q must be positive")
    if c == 0:
        return 0.5
    if c < 0:
        raise ValueError("positive third moment requested")
    lo, hi = 1e-12, 0.5
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        val = (q ** 1.5) * (1 - 2 * mid) / math.sqrt(mid * (1 - mid))
        if val > c:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def _two_point_moments(q, p):
    b = math.sqrt(q * (1 - p) / p)
    a = -math.sqrt(q * p / (1 - p))
    return ((1 - p) * a + p * b, (1 - p) * a ** 2 + p * b ** 2,
            (1 - p) * a ** 3 + p * b ** 3)


def third_cumulant_test():
    A, A2, q = 0.1, 0.05, 1.0
    s2 = math.sqrt(2.0)
    rows = []
    for f in (80.5, 81.5, 60, 40):
        x = (81.0 / f) ** 2
        k3_1 = s2 * A ** 3 * x ** 6   # intrinsic third cumulant c = 0
        k3_2_fixed_c = s2 * A2 ** 3 * x ** 6
        c2 = s2 * (A ** 3 - A2 ** 3) * x ** 6
        q2 = q + (A ** 2 - A2 ** 2) * x ** 4
        p = _two_point_for(q2, c2)
        m, v, mu3 = _two_point_moments(q2, p)
        rows.append({
            "f_MHz": f, "x": x,
            "kappa3_model_A": k3_1,
            "kappa3_model_Aprime_c0": k3_2_fixed_c,
            "gap_with_fixed_zero_skewness": k3_1 - k3_2_fixed_c,
            "matched_intrinsic_third_cumulant_c2": c2,
            "q2": q2,
            "two_point_probability_p": p,
            "two_point_mean_error": abs(m),
            "two_point_variance_error": abs(v - q2),
            "two_point_third_moment_error": abs(mu3 - c2),
            "matched_total_kappa3": mu3 + s2 * A2 ** 3 * x ** 6,
            "matched_total_difference": abs(mu3 + s2 * A2 ** 3 * x ** 6 - k3_1),
        })
    return {
        "rows": rows,
        "max_two_point_error": max(max(r["two_point_mean_error"], r["two_point_variance_error"],
                                         r["two_point_third_moment_error"]) for r in rows),
        "max_matched_total_difference": max(r["matched_total_difference"] for r in rows),
        "single_frequency_symmetric_intrinsic_check": [
            dict(f_MHz=f, kappa3=s2 * A ** 3 * ((81.0 / f) ** 2) ** 6,
                 A_recovered=(s2 * A ** 3 * ((81.0 / f) ** 2) ** 6 / (s2 * ((81.0 / f) ** 2) ** 6)) ** (1 / 3))
            for f in (80.5, 60.0)
        ],
    }


def _joint_moments(d, wu, t0, wt):
    T = (t0[None, :] + d[:, None]).ravel()
    w = (wu[:, None] * wt[None, :]).ravel()
    m = (w * T).sum()
    v = (w * (T - m) ** 2).sum()
    c3 = (w * (T - m) ** 3).sum()
    return float(m), float(v), float(c3)


def convolution_witness():
    try:
        import numpy as np
    except Exception as exc:  # pragma: no cover
        return {"available": False, "reason": str(exc)}
    W = 1.0
    n = 12000
    hu = 60.0 / n
    ui = np.arange(n + 1) * hu
    ws = np.ones(n + 1)
    ws[1:-1:2] = 4
    ws[2:-1:2] = 2
    wu = ws * (ui * np.exp(-ui)) * hu / 3
    wu /= wu.sum()
    d = W * ui / math.sqrt(2.0)
    q = 0.25
    sd = math.sqrt(q)
    M = 801
    lim = 8 * sd
    ht = 2 * lim / (M - 1)
    tj = np.linspace(-lim, lim, M)
    wt = np.exp(-0.5 * (tj / sd) ** 2) * ht
    wt /= wt.sum()
    m, v, c3 = _joint_moments(d, wu, tj, wt)
    out = {
        "available": True,
        "gaussian_intrinsic": {
            "W": W, "q": q, "mean": m, "variance": v, "central3": c3,
            "expected": {"mean": math.sqrt(2.0) * W, "variance": q + W * W, "central3": math.sqrt(2.0) * W ** 3},
            "relative_error": {
                "mean": abs(m - math.sqrt(2.0) * W) / (math.sqrt(2.0) * W),
                "variance": abs(v - (q + W * W)) / (q + W * W),
                "central3": abs(c3 - math.sqrt(2.0) * W ** 3) / (math.sqrt(2.0) * W ** 3),
            },
        },
    }
    # Skewed two-point intrinsic distribution matched to model A' at 60 MHz.
    f = 60.0
    x = (81.0 / f) ** 2
    A, A2, q0 = 0.1, 0.05, 1.0
    W2 = A2 * x * x
    s2 = math.sqrt(2.0)
    d2 = W2 * ui / s2
    q2 = q0 + (A ** 2 - A2 ** 2) * x ** 4
    c2 = s2 * (A ** 3 - A2 ** 3) * x ** 6
    p = _two_point_for(q2, c2)
    b = math.sqrt(q2 * (1 - p) / p)
    a = -math.sqrt(q2 * p / (1 - p))
    t0 = np.array([a, b])
    wt2 = np.array([1 - p, p])
    m2, v2, c3_2 = _joint_moments(d2, wu, t0, wt2)
    out["skewed_intrinsic_at_60MHz"] = {
        "W": W2, "q2": q2, "intrinsic_third_cumulant": c2, "p": p,
        "mean": m2, "variance": v2, "central3": c3_2,
        "model_A_central3": s2 * A ** 3 * x ** 6,
        "relative_difference_from_model_A": abs(c3_2 - s2 * A ** 3 * x ** 6) / (s2 * A ** 3 * x ** 6),
        "expected_variance": q2 + W2 * W2,
        "relative_difference_variance": abs(v2 - (q2 + W2 * W2)) / (q2 + W2 * W2),
    }
    return out


def main():
    designs = {f: design(f) for f in FREQS}
    receipt = {
        "date": "2026-12-25",
        "corrected": "2026-12-26 — Drake (1971) Eq. (1) x = sqrt(2) Delta t / W (not sqrt(2t/W)); see research/mqr_58_eq1_kernel_correction_20261226.md",
        "phase": "MQR 5.8",
        "source": "research/mqr_58_frequency_access_noise_witness_20261224.md",
        "design": design_checks(),
        "covariance": covariance_checks(designs),
        "crossover": crossover_check(designs),
        "calibration": calibration_checks(),
        "kernel_cumulants": kernel_cumulants(),
        "two_moment_counterexample": two_moment_counterexample(),
        "third_cumulant": third_cumulant_test(),
        "convolution_witness": convolution_witness(),
    }
    json.dump(receipt, sys.stdout, indent=2, ensure_ascii=False)
    print()


if __name__ == "__main__":
    main()
