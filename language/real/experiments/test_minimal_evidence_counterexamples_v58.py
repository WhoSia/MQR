#!/usr/bin/env python3
"""Controls for the minimal exact counterexample module (MQR 5.8 lane F)."""
import json
import sys
import unittest
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import minimal_evidence_counterexamples_v58 as c  # noqa: E402

RECEIPT = REPO_ROOT / "data" / "mqr_58_minimal_evidence_counterexamples_20270102.json"


class PoolingExactnessTest(unittest.TestCase):
    def test_stratum_rate_diff_and_validation(self):
        self.assertEqual(c.stratum_rate_diff((1, 0, 2, 1)), F(1, 3))
        self.assertEqual(c.stratum_rate_diff((1, 2, 0, 1)), F(1, 3))
        self.assertEqual(c.stratum_rate_diff((2, 3, 1, 2)), F(1, 15))
        for bad in ((0, 0, 1, 1), (1, 1, 0, 0), (-1, 1, 1, 1), (1, 1, 1)):
            with self.assertRaises((ValueError, TypeError)):
                c.stratum_rate_diff(bad)

    def test_pool_and_pooled_sign_carrier(self):
        strata = c.A_TIE_MIN
        self.assertEqual(c.pool(strata), (2, 2, 2, 2))
        self.assertEqual(c.pooled_rate_diff(strata), F(0))
        self.assertEqual(c.pooled_cross(strata), 0)
        self.assertEqual(c.pool(c.A_REVERSAL_MIN), (2, 3, 2, 2))
        self.assertEqual(c.pooled_rate_diff(c.A_REVERSAL_MIN), F(-1, 10))
        self.assertLess(c.pooled_cross(c.A_REVERSAL_MIN), 0)

    def test_minimal_witnesses_are_exact_falsifiers(self):
        for strata in (c.A_TIE_MIN, c.A_REVERSAL_MIN, c.A_POS_TIE_MIN, c.A_POS_REVERSAL_MIN):
            self.assertGreater(c.stratum_rate_diff(strata[0]), 0)
            self.assertGreater(c.stratum_rate_diff(strata[1]), 0)
            self.assertLessEqual(c.pooled_rate_diff(strata), 0)
        self.assertEqual(c.pooled_rate_diff(c.A_TIE_MIN), 0)
        self.assertEqual(c.pooled_rate_diff(c.A_POS_TIE_MIN), 0)
        self.assertEqual(c.pooled_rate_diff(c.A_REVERSAL_MIN), F(-1, 10))
        self.assertEqual(c.pooled_rate_diff(c.A_POS_REVERSAL_MIN), F(-2, 45))

    def test_tie_and_reversal_totals(self):
        zeros = c.simpson_census(9, False)
        self.assertEqual(zeros["first_tie"]["total"], 8)
        self.assertEqual(zeros["first_tie"]["count"], 2)
        self.assertEqual(sorted(tuple(w) for w in zeros["first_tie"]["witnesses"]),
                         sorted([c.A_TIE_MIN, c.A_TIE_MIN[::-1]]))
        self.assertEqual(zeros["first_reversal"]["total"], 9)
        self.assertEqual(zeros["first_reversal"]["count"], 4)
        self.assertTrue(all(r["ties"] == 0 and r["reversals"] == 0
                            for r in zeros["rows"] if r["total"] < 8))

    def test_positive_cell_minima(self):
        pos = c.simpson_census(19, True)
        self.assertEqual(pos["first_tie"]["total"], 16)
        self.assertEqual(pos["first_tie"]["count"], 2)
        self.assertEqual(pos["first_reversal"]["total"], 19)
        self.assertEqual(pos["first_reversal"]["count"], 8)
        self.assertTrue(all(min(min(t) for t in w) >= 1 for w in pos["first_reversal"]["witnesses"]))
        self.assertTrue(all(r["ties"] == 0 and r["reversals"] == 0
                            for r in pos["rows"] if r["total"] < 16))


class PoolingRepairTest(unittest.TestCase):
    def test_decomposition_identity_on_witnesses(self):
        for strata in (c.A_TIE_MIN, c.A_REVERSAL_MIN, c.A_POS_TIE_MIN, c.A_POS_REVERSAL_MIN):
            d = c.decompose(strata)
            self.assertTrue(d["identity_holds"])
            self.assertEqual(d["pooled_diff"], d["weighted_effect"] + d["bias"])
        d = c.decompose(c.A_TIE_MIN)
        self.assertEqual(d["w"], (F(1, 4), F(3, 4)))
        self.assertEqual(d["v"], (F(3, 4), F(1, 4)))
        self.assertEqual(d["s"], (F(2, 3), F(0)))
        self.assertEqual(d["delta"], (F(1, 3), F(1, 3)))
        self.assertEqual(d["bias"], F(-1, 3))
        self.assertEqual(d["weighted_effect"], F(1, 3))
        self.assertFalse(d["balanced"])
        d = c.decompose(c.A_REVERSAL_MIN)
        self.assertEqual(d["w"], (F(1, 5), F(4, 5)))
        self.assertEqual(d["v"], (F(3, 4), F(1, 4)))
        self.assertEqual(d["bias"], F(-11, 30))
        self.assertEqual(d["weighted_effect"], F(4, 15))
        self.assertEqual(d["pooled_diff"], F(-1, 10))

    def test_characterization_scan_controls(self):
        scan = c.characterization_scan(10, False)
        self.assertEqual(scan["identity_failures"], 0)
        self.assertEqual(scan["pooled_nonpositive_with_nonneg_bias"], 0)
        self.assertEqual(scan["balanced_pooled_nonpositive"], 0)
        self.assertGreater(scan["pairs"], 2000)
        self.assertGreater(scan["pooled_nonpositive"], 0)
        self.assertGreater(scan["balanced_pairs"], 0)
        self.assertEqual(scan["pooled_nonpositive"], 36)

    def test_construction_succeeds_iff_bias_negative(self):
        good = c.construct_falsifier(F(1, 5), F(3, 4), F(2, 3), 0)
        self.assertTrue(good["verified"])
        self.assertLess(good["pooled_diff"], 0)
        self.assertEqual(good["strata"], ((10, 2, 30, 15), (8, 40, 0, 15)))
        self.assertEqual(good["eps"], F(1, 6))
        for w1, v1, s1, s2 in ((F(1, 2), F(1, 2), F(1, 2), F(0)),       # bias = 0
                               (F(3, 4), F(1, 4), F(1, 2), F(0)),       # bias > 0
                               (F(1, 5), F(3, 4), F(1, 8), F(1, 2)),    # both gaps negative
                               (F(1, 5), F(3, 4), F(1), F(0))):         # control rate 1
            with self.assertRaises(ValueError):
                c.construct_falsifier(w1, v1, s1, s2)
        second = c.construct_falsifier(F(1, 10), F(4, 10), F(3, 4), F(1, 4))
        self.assertTrue(second["verified"])
        self.assertLess(second["pooled_diff"], 0)

    def test_rate_based_recount_matches_cross_census(self):
        zeros = c.simpson_census(9, False)
        self.assertEqual(c.rate_based_simpson_census(9, False), zeros["rows"])
        pos = c.simpson_census(19, True)
        self.assertEqual(c.rate_based_simpson_census(19, True), pos["rows"])


class ConjunctionMinimalTest(unittest.TestCase):
    def test_marginals_and_falsifier(self):
        h, nh = c.B_SUPPORT_MIN
        self.assertTrue(c.conjunction_falsifier(h, nh))
        self.assertFalse(c.conjunction_falsifier(h, h))
        self.assertEqual(c.marginal_probs(h), {"p1": F(1, 2), "p2": F(1, 2), "q11": F(0), "N": 4})
        self.assertEqual(c.marginal_probs(nh), {"p1": F(1, 4), "p2": F(1, 4), "q11": F(1, 4), "N": 4})
        self.assertEqual(c.marginal_counts((1, 2, 3, 4)), (7, 6, 4, 10))
        for bad in ((1, 2, 3), (-1, 1, 1, 1), (0, 0, 0, 0)):
            with self.assertRaises((ValueError, TypeError)):
                c.marginal_counts(bad)
        with self.assertRaises(ValueError):
            c.conjunction_falsifier((0, 2, 2, 0), (1, 3, 3, 1))

    def test_likelihood_ratio_triplets(self):
        self.assertEqual(c.lr_triplet(*c.B_SUPPORT_MIN), (F(2), F(2), F(0)))
        self.assertEqual(c.lr_triplet(*c.B_POSITIVE_MIN), (F(4, 3), F(4, 3), F(1, 2)))
        self.assertEqual(c.lr_triplet((0, 0, 0, 1), (1, 0, 0, 0)), ("inf", "inf", "inf"))
        self.assertEqual(c.lr_triplet((1, 0, 0, 0), (1, 0, 0, 0)), (None, None, None))
        self.assertEqual(c.lr_triplet((0, 0, 0, 1), (0, 0, 0, 1)), (F(1), F(1), F(1)))

    def test_support_minimum_and_singleton_obstruction(self):
        scan = c.support_scan()
        self.assertEqual((scan["patterns"], scan["blocked"]), (64, 64))
        self.assertTrue(scan["all_blocked"])
        for side in ("H", "notH"):
            for atom in c.ATOMS:
                self.assertIsNotNone(c.singleton_obstruction(side, atom))
        with self.assertRaises(ValueError):
            c.singleton_obstruction("other", (0, 0))
        self.assertEqual(c.atom_table((1, 0)), (0, 0, 1, 0))
        zeros = c.conjunction_census(4, False)
        self.assertEqual(zeros["first"]["total"], 4)
        self.assertEqual(zeros["first"]["count"], 1)
        self.assertEqual(zeros["first"]["witnesses"], [[(0, 2, 2, 0), (3, 0, 0, 1)]])
        self.assertTrue(all(r["witnesses"] == 0 for r in zeros["rows"] if r["total"] < 4))

    def test_positive_cell_minimum(self):
        pos = c.conjunction_census(8, True)
        self.assertEqual(pos["first"]["total"], 8)
        self.assertEqual(pos["first"]["count"], 1)
        self.assertEqual(pos["first"]["witnesses"], [[(1, 3, 3, 1), (4, 1, 1, 2)]])
        self.assertEqual([r["laws"] for r in pos["rows"]], [0, 0, 0, 1, 4, 10, 20, 35])
        self.assertEqual([r["witnesses"] for r in pos["rows"]], [0, 0, 0, 0, 0, 0, 0, 1])


class FrechetRepairTest(unittest.TestCase):
    def test_frechet_interval_and_guarantee(self):
        gh, gn = (0, 2, 2, 6), (5, 0, 0, 5)
        self.assertEqual(c.frechet_interval(gh, gn), (F(6, 5), None))
        self.assertTrue(c.frechet_guarantee(gh, gn))
        self.assertEqual(c.frechet_interval(*c.B_POSITIVE_MIN), (F(0), None))
        self.assertFalse(c.frechet_guarantee(*c.B_POSITIVE_MIN))
        self.assertTrue(c.frechet_guarantee((0, 2, 2, 6), (4, 1, 1, 4)))
        self.assertEqual(c.frechet_interval((0, 2, 2, 6), (4, 1, 1, 4))[0], F(3, 5))
        with self.assertRaises(ValueError):
            c.frechet_interval((0, 2, 2, 6), (1, 3, 3, 1))
        with self.assertRaises(ValueError):
            c.frechet_interval((4, 0, 0, 0), (2, 1, 0, 1))
        with self.assertRaises(ValueError):
            c.frechet_guarantee((0, 2, 2, 6), (1, 3, 3, 1))

    def test_couplings_and_extreme_likelihood_ratios(self):
        self.assertEqual(c.coupling_from_marginals(F(1, 2), F(1, 2), 0),
                         (F(1, 2), F(1, 2), F(1, 2), F(0)))
        self.assertEqual(c.coupling_from_marginals(F(1, 2), F(1, 2), F(1, 2)),
                         (F(1, 2), F(0), F(0), F(1, 2)))
        with self.assertRaises(ValueError):
            c.coupling_from_marginals(F(1, 2), F(1, 2), F(3, 5))
        gh, gn = (0, 2, 2, 6), (5, 0, 0, 5)
        self.assertEqual(c.extreme_lr(gh, gn, minimize=True)["lr"], F(6, 5))
        self.assertEqual(c.extreme_lr(gh, gn, minimize=False)["lr"], "inf")
        self.assertEqual(c.extreme_lr(*c.B_POSITIVE_MIN, minimize=True)["lr"], F(0))
        self.assertEqual(c.extreme_lr(*c.B_POSITIVE_MIN, minimize=False)["lr"], "inf")

    def test_frechet_check_and_ci_check(self):
        check = c.frechet_check(6)
        self.assertEqual(check["pairs"], 5325)
        self.assertEqual([check[k] for k in ("interval_violations", "min_unattained",
                                             "max_unattained", "guarantee_mismatch")], [0, 0, 0, 0])
        ci = c.ci_check(12)
        self.assertEqual((ci["independent_laws"], ci["favorable_pairs"],
                          ci["product_failures"], ci["breaches"]), (39, 63, 0, 0))
        self.assertTrue(c.conditionally_independent((1, 2, 2, 4)))
        self.assertFalse(c.conditionally_independent((1, 3, 3, 1)))
        self.assertEqual(c.lr_via_bayes_odds(F(1, 2), F(3, 8)), F(4, 3))
        self.assertEqual(c.lr_via_bayes_odds(F(0), F(1, 4)), F(0))


class ReceiptTest(unittest.TestCase):
    def test_receipt_json_matches_build_results(self):
        receipt = json.loads(RECEIPT.read_text(encoding="utf-8"))
        built = json.loads(json.dumps(c.build_results()))
        self.assertEqual(receipt, built)
        self.assertEqual(receipt["wave"]["lane"], "F")
        self.assertEqual(receipt["wave"]["base_commit"], c.BASE_COMMIT)
        self.assertEqual(receipt["wave"]["tests"]["before"], 605)
        self.assertEqual(receipt["wave"]["tests"]["after"], c.TESTS_AFTER)
        self.assertEqual(receipt["wave"]["tests"]["skipped"], 5)
        self.assertTrue(receipt["cross_lane"]["claim_a_rate_recount_matches"])
        self.assertTrue(receipt["cross_lane"]["claim_a_positive_rate_recount_matches"])
        for row in receipt["cross_lane"]["claim_b_bayes_odds"].values():
            self.assertTrue(row["matches_triplet"])
        self.assertEqual(receipt["claim_a_pooling"]["minimal"]["zeros_allowed"]["tie_total"], 8)
        self.assertEqual(receipt["claim_a_pooling"]["minimal"]["positive_cells"]["reversal_total"], 19)
        self.assertEqual(
            receipt["claim_b_conjunction"]["minimal_counts"]["positive_cells"]["first"]["total"], 8)
        self.assertTrue(receipt["claim_a_pooling"]["controls"]["no_falsifier_below_minimal"])
        self.assertTrue(receipt["claim_b_conjunction"]["controls"]["support_le_3_blocked"])
