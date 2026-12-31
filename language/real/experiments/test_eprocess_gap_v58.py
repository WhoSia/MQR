#!/usr/bin/env python3
"""Boundary and causality controls for eprocess_gap_v58 (MQR 5.8 side-control, 2027-01-01)."""
import json
import math
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import eprocess_gap_v58 as e  # noqa: E402

RECEIPT = REPO_ROOT / "data" / "mqr_58_eprocess_gap_results_20270101.json"
NAN, INF = float("nan"), float("inf")


class GapBoundaryTest(unittest.TestCase):
    def test_gap_z_rejects_nonpositive_dt_and_sigma2(self):
        for dt, s2 in ((0.0, 1.0), (-3.0, 1.0), (2.0, 0.0), (2.0, -1.0)):
            with self.assertRaises(ValueError):
                e.gap_z(1.0, dt, s2)

    def test_gap_z_rejects_nan_and_inf(self):
        for r, dt, s2 in ((NAN, 2.0, 1.0), (1.0, INF, 1.0), (1.0, 2.0, -INF),
                          (INF, 2.0, 1.0), (1.0, NAN, 1.0), (1.0, 2.0, NAN)):
            with self.assertRaises(ValueError):
                e.gap_z(r, dt, s2)

    def test_gap_z_formula_keeps_sign(self):
        z = e.gap_z(0.2, 4.0, 0.01)
        self.assertAlmostEqual(z, 0.2 / math.sqrt(0.04), places=15)
        self.assertEqual(e.gap_z(-0.2, 4.0, 0.01), -z)

    def test_lambda_outside_open_half_interval_is_refused(self):
        for lam in (0.0, 0.5, 0.75, -0.25, NAN):
            with self.assertRaises(ValueError):
                e.e_process([1.0], (lam,))

    def test_bad_z2_is_refused(self):
        for z2 in (-1e-12, NAN, INF):
            with self.assertRaises(ValueError):
                e.e_process([z2])

    def test_pre_window_needs_two_returns_and_positive_variance(self):
        with self.assertRaises(ValueError):
            e.pre_window_var([0.2, 0.3], 1, 5)
        with self.assertRaises(ValueError):
            e.pre_window_var([0.1, 0.1, 0.2], 2, 5)
        with self.assertRaises(ValueError):
            e.pre_window_var([0.1, NAN, 0.2], 3, 5)
        with self.assertRaises(ValueError):
            e.pre_window_var([0.1, 0.2, 0.3], 2, 1)

    def test_empty_series_is_one(self):
        self.assertEqual(e.e_process([]), [1.0])

    def test_overflow_saturates_to_inf_not_error(self):
        self.assertEqual(e.e_process([1e5])[1], INF)


class CausalityTest(unittest.TestCase):
    def test_prefix_unchanged_by_future_values(self):
        z2 = [1.0, 0.25, 4.0, 0.0, 2.25]
        base = e.e_process(z2)
        for k in range(len(z2)):
            self.assertEqual(e.e_process(z2[:k] + [99.0, 0.0, 1e6])[:k + 1], base[:k + 1])

    def test_prefix_equals_short_series(self):
        z2 = [0.5, 1.25, 0.0, 3.0]
        full = e.e_process(z2)
        for k in range(1, len(z2) + 1):
            self.assertEqual(e.e_process(z2[:k]), full[:k + 1])
        self.assertEqual(full[0], 1.0)

    def test_future_returns_do_not_change_pre_gap_variance(self):
        returns = [0.01, -0.02, 0.015, 0.005, 0.03]
        v = e.pre_window_var(returns, 3, 4)
        for tail in ([100.0, -50.0], [0.0, 0.0], [-0.04, 0.06]):
            self.assertEqual(e.pre_window_var(returns[:3] + tail, 3, 4), v)
        self.assertEqual(e.pre_window_var(returns[:3] + [999.0] + returns[4:], 3, 4), v)

    def test_variance_uses_only_the_fixed_lookback(self):
        returns = [0.5, 0.01, -0.02, 0.015, 0.005]
        v = e.pre_window_var(returns, 4, 3)
        self.assertEqual(v, e.pre_window_var(returns[1:], 3, 3))
        self.assertNotEqual(v, e.pre_window_var(returns, 4, 4))


class NullExpectationTest(unittest.TestCase):
    def test_one_step_moment_is_one_by_quadrature(self):
        phi, h, n = 1.0 / math.sqrt(2.0 * math.pi), 0.02, 600
        for lam in e.LAMBDAS:
            total = 0.0
            for k in range(-n, n + 1):
                z = k * h
                total += math.exp(lam * z * z) * math.sqrt(1 - 2 * lam) * phi * math.exp(-z * z / 2) * h
            self.assertAlmostEqual(total, 1.0, places=6)

    def test_single_step_matches_the_closed_form(self):
        for lam in e.LAMBDAS:
            self.assertEqual(e.e_process([2.0], (lam,))[1],
                             math.exp(lam * 2.0) * math.sqrt(1 - 2 * lam))


class ReceiptTest(unittest.TestCase):
    def test_receipt_matches_module_output(self):
        recorded = json.loads(RECEIPT.read_text(encoding="utf-8"))
        self.assertEqual(recorded, json.loads(json.dumps(e.build_results())))
        self.assertTrue(all(recorded["refused_by_ValueError"].values()))

    def test_receipt_e_values_are_positive_finite(self):
        recorded = json.loads(RECEIPT.read_text(encoding="utf-8"))
        self.assertEqual(recorded["e_process"][0], 1.0)
        self.assertTrue(all(math.isfinite(x) and x > 0 for x in recorded["e_process"]))


if __name__ == "__main__":
    unittest.main()
