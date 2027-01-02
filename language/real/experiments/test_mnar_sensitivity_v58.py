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


class PooledBreachTest(unittest.TestCase):
    def test_pooled_breach_headline_is_disjoint_and_witnessed(self):
        s_lo, s_hi = c.stratified_bounds(c.HEAD_STRATA, c.RHO, c.LAMBDA)
        p_lo, p_hi = c.pooled_bounds(c.HEAD_STRATA, c.RHO, c.LAMBDA)
        self.assertEqual((s_lo, s_hi), (F(21037, 62700), F(26167, 62700)))
        self.assertEqual((p_lo, p_hi), (F(9047, 13700), F(15853, 19300)))
        self.assertGreater(p_lo, s_hi)
        self.assertEqual(c.classify(c.HEAD_STRATA, c.RHO, c.LAMBDA)[0], "invalid")
        witness = sum(w * c.extremal_law(c.LAMBDA, *st, upper=True)["theta"]
                      for w, st in ((1 - c.RHO, c.HEAD_STRATA[0]), (c.RHO, c.HEAD_STRATA[1])))
        self.assertEqual(witness, s_hi)
        self.assertTrue(witness < p_lo)

    def test_pooling_map_equal_pi_valid_loose_and_equal_q_exact(self):
        strata = ((F(1, 2), F(1, 10)), (F(1, 2), F(9, 10)))
        self.assertEqual(c.classify(strata, F(1, 2), F(2))[0], "loose")
        s = c.stratified_bounds(strata, F(1, 2), F(2))
        p = c.pooled_bounds(strata, F(1, 2), F(2))
        self.assertTrue(p[0] < s[0] < s[1] < p[1])
        eq_q = ((F(1, 4), F(1, 2)), (F(3, 4), F(1, 2)))
        self.assertEqual(c.stratified_bounds(eq_q, F(1, 2), F(2)),
                         c.pooled_bounds(eq_q, F(1, 2), F(2)))
        self.assertEqual(c.scan_equal_pi(F(2))["invalid"], 0)
        self.assertEqual(c.scan_equal_pi(F(2))["loose"], 648)
        self.assertEqual(c.scan_equal_q(F(2)), 0)

    def test_limits_infinity_manski_equality(self):
        manski = c.manski_bounds(c.HEAD_STRATA, c.RHO)
        pi_bar, q_bar = c.marginals(c.HEAD_STRATA, c.RHO)
        self.assertEqual(manski, (F(83, 300), F(91, 100)))
        self.assertEqual((pi_bar * q_bar, pi_bar * q_bar + 1 - pi_bar), manski)
        big = c.stratified_bounds(c.HEAD_STRATA, c.RHO, F(10 ** 9))
        self.assertAlmostEqual(float(big[0]), float(manski[0]), places=5)
        self.assertAlmostEqual(float(big[1]), float(manski[1]), places=5)

    def test_implied_marginal_or_escapes_conditional_range(self):
        lo, hi = c.implied_marginal_or(c.HEAD_STRATA, c.RHO, c.LAMBDA)
        self.assertEqual((lo, hi), (F(256387, 23814), F(298966, 9963)))
        self.assertGreater(lo, c.LAMBDA)
        self.assertGreater(hi, lo)

    def test_envelope_bound_valid_but_unattained(self):
        s_lo, s_hi = c.stratified_bounds(c.HEAD_STRATA, c.RHO, c.LAMBDA)
        e_lo, e_hi = c.envelope_bounds(c.HEAD_STRATA, c.RHO, c.LAMBDA)
        self.assertEqual((e_lo, e_hi), (F(109, 1900), F(1719, 1900)))
        self.assertLessEqual(e_lo, s_lo)
        self.assertGreater(e_hi, s_hi)

    def test_scan_counts_at_lambda_two(self):
        row = c.scan_general(F(2))
        self.assertEqual((row["invalid"], row["loose"], row["exact"]), (5112, 720, 729))
        self.assertAlmostEqual(row["max_invalid_gap"], 0.2828643256832374)
        self.assertEqual(c.scan_general(F(1))["invalid"], 5184)


class DominanceTest(unittest.TestCase):
    def test_dominance_breakdown_exact_rational_and_naive_margin(self):
        star = c.dominance_breakdown(c.ARM_A, c.ARM_B)
        self.assertEqual(star, F(21, 5))
        self.assertEqual(c.naive_odds_margin(F(3, 4), F(1, 4)), 9)
        self.assertEqual(c.naive_odds_margin(F(3, 4), F(1, 4)) / star, F(15, 7))
        self.assertTrue(c.dominance_holds(F(4), c.ARM_A, c.ARM_B))
        self.assertFalse(c.dominance_holds(F(5), c.ARM_A, c.ARM_B))
        self.assertEqual(c.theta_bounds(star, *c.ARM_A)[0], c.theta_bounds(star, *c.ARM_B)[1])

    def test_dominance_breakdown_sign_change_and_mixed_direction_table(self):
        star = c.dominance_breakdown(c.ARM_A, c.ARM_B)
        self.assertTrue(c.dominance_holds(star - F(1, 100), c.ARM_A, c.ARM_B))
        self.assertFalse(c.dominance_holds(star + F(1, 100), c.ARM_A, c.ARM_B))
        rows = c.rational_breakdowns()
        self.assertEqual(len(rows), 14)
        directions = {F(r["breakdown"]) > F(r["naive_odds_margin"]) for r in rows}
        self.assertEqual(directions, {True, False})

    def test_dominance_scan_counts(self):
        row = c.dominance_scan(F(5))
        self.assertEqual((row["naive_pass"], row["breach"]), (9, 1))
        self.assertEqual(c.dominance_scan(F(2))["breach"], 0)


class ReceiptTest(unittest.TestCase):
    def test_receipt_matches_module_output(self):
        recorded = json.loads(RECEIPT.read_text(encoding="utf-8"))
        self.assertEqual(recorded, json.loads(json.dumps(c.build_results())))

    def test_receipt_records_breach_controls_and_repairs(self):
        r = json.loads(RECEIPT.read_text(encoding="utf-8"))
        self.assertEqual(r["headline"]["classification"], "invalid")
        self.assertTrue(r["headline"]["disjoint"])
        self.assertTrue(all(v["equals_weighted_q"] for v in
                            (r["controls"]["lambda_one_sharp_is_weighted_complete_case"],)))
        self.assertTrue(r["controls"]["lambda_infinity_manski"]["equal"])
        self.assertTrue(r["controls"]["equal_q_pooled_equals_stratified"]["equal"])
        self.assertTrue(r["implied_marginal_or"]["escapes_conditional_range"])
        self.assertTrue(r["envelope"]["valid_but_unattained"])
        self.assertTrue(r["lattice"]["toy"]["attains_both_endpoints"])
        self.assertTrue(r["lattice"]["headline_x0"]["mismatch"] == 0)
        self.assertEqual(r["dominance"]["breakdown"], "21/5")
        self.assertTrue(r["dominance"]["fails_at_5"])
        self.assertEqual(r["wave"]["tests"]["before"], 589)


if __name__ == "__main__":
    unittest.main()
