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
