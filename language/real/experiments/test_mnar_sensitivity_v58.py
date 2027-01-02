#!/usr/bin/env python3
"""Controls for the exact binary MNAR sensitivity-bound module (MQR 5.8 lane C)."""
import json
import sys
import unittest
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import mnar_sensitivity_v58 as c  # noqa: E402

RECEIPT = REPO_ROOT / "data" / "mqr_58_mnar_pooled_sensitivity_20270102.json"


class BoundsAndAttainmentTest(unittest.TestCase):
    def test_theta_bounds_match_extremal_laws_and_or_endpoints(self):
        for lam, pi, q in ((F(2), F(1, 10), F(1, 10)), (F(3), F(1, 2), F(1, 2)),
                           (F(5, 2), F(3, 4), F(1, 3)), (F(10), F(2, 5), F(9, 10))):
            lo, hi = c.theta_bounds(lam, pi, q)
            low = c.extremal_law(lam, pi, q, upper=False)
            up = c.extremal_law(lam, pi, q, upper=True)
            self.assertEqual((low["theta"], up["theta"]), (lo, hi))
            self.assertEqual(low["or"], lam)
            self.assertEqual(up["or"], 1 / lam)
            self.assertEqual(low["or"], low["or_bayes"])
            self.assertEqual(up["or"], up["or_bayes"])
            for law in (low, up):
                self.assertEqual(sum(law["cells"].values()), 1)
                self.assertTrue(all(v >= 0 for v in law["cells"].values()))

    def test_selection_or_table_equals_bayes_rederivation(self):
        for pi in (F(1, 10), F(1, 4), F(1, 2), F(3, 4), F(9, 10)):
            for q in (F(1, 10), F(1, 3), F(1, 2), F(3, 4), F(9, 10)):
                lo, hi = c.missing_bounds(F(3), pi, q)
                for t in range(0, 11):
                    u = lo + (hi - lo) * F(t, 10)
                    self.assertEqual(c.selection_or(pi, q, u), c.selection_or_bayes(pi, q, u))
                    self.assertTrue(1 / 3 <= c.selection_or(pi, q, u) <= 3)

    def test_theta_bounds_limit_and_validation(self):
        for pi, q in ((F(1, 10), F(9, 10)), (F(1, 2), F(1, 2)), (F(3, 4), F(1, 4))):
            self.assertEqual(c.theta_bounds(F(1), pi, q), (q, q))
            self.assertAlmostEqual(float(c.theta_bounds(F(10 ** 9), pi, q)[0]),
                                   float(pi * q), places=6)
            self.assertAlmostEqual(float(c.theta_bounds(F(10 ** 9), pi, q)[1]),
                                   float(pi * q + 1 - pi), places=6)
        for bad in ((F(1, 2), F(1, 2), F(1, 2)), (F(2), F(0), F(1, 2)), (F(2), F(1), F(1, 2)),
                    (F(2), F(1, 2), F(0)), (F(2), F(1, 2), F(1))):
            with self.assertRaises(ValueError):
                c.theta_bounds(*bad)

    def test_stratified_bounds_are_weighted_average_and_attained(self):
        strata, rho, lam = c.HEAD_STRATA, c.RHO, c.LAMBDA
        lo, hi = c.stratified_bounds(strata, rho, lam)
        p0q0, p1q1 = strata
        for upper, target in ((False, lo), (True, hi)):
            law0 = c.extremal_law(lam, *p0q0, upper=upper)
            law1 = c.extremal_law(lam, *p1q1, upper=upper)
            theta = (1 - rho) * law0["theta"] + rho * law1["theta"]
            self.assertEqual(theta, target)
            self.assertTrue(1 / lam <= law0["or"] <= lam and 1 / lam <= law1["or"] <= lam)
        mid0 = c.extremal_law(lam, *p0q0, upper=False)["u"]
        top0 = c.extremal_law(lam, *p0q0, upper=True)["u"]
        mid = c.selection_or(*p0q0, (mid0 + top0) / 2)
        self.assertTrue(1 / lam <= mid <= lam)

    def test_lattice_admissibility_matches_interval(self):
        toy = c.lattice_check(F(3), F(1, 2), F(1, 2), 8)
        self.assertEqual((toy["points"], toy["admissible"], toy["mismatch"]), (5, 3, 0))
        self.assertEqual((toy["min_theta"], toy["max_theta"]), (F(3, 8), F(5, 8)))
        self.assertTrue(toy["endpoints_on_grid"])
        rows = [(F(1, 10), F(1, 10), 244), (F(9, 10), F(9, 10), 28)]
        for pi, q, count in rows:
            row = c.lattice_check(c.LAMBDA, pi, q, 2090)
            self.assertEqual(row["mismatch"], 0)
            self.assertEqual(row["admissible"], count)
            self.assertEqual((row["min_theta"], row["max_theta"]), c.theta_bounds(c.LAMBDA, pi, q))
            self.assertTrue(row["endpoints_on_grid"])


