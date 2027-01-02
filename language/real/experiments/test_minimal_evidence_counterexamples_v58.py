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
