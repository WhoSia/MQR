#!/usr/bin/env python3
"""Controls for the exact optional-stopping FDR module (MQR 5.8 lane D, 2027-01-02)."""
import itertools
import json
import math
import sys
import unittest
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import fdr_stopping_v58 as f  # noqa: E402

RECEIPT = REPO_ROOT / "data" / "mqr_58_fdr_stopping_results_20270102.json"


class DecisionRulesTest(unittest.TestCase):
    def test_pval_is_the_exact_binomial_upper_tail(self):
        self.assertEqual(f.pval(3, 3), Fraction(1, 8))
        self.assertEqual(f.pval(3, 0), Fraction(1))
        self.assertEqual(f.pval(4, 2), Fraction(11, 16))
        vals = [f.pval(5, s) for s in range(6)]
        self.assertEqual(vals, sorted(vals, reverse=True))

    def test_pval_refuses_bad_indices(self):
        for n, s in ((0, 0), (3, 4), (3, -1)):
            with self.assertRaises(ValueError):
                f.pval(n, s)

    def test_bh_two_hypothesis_decision(self):
        self.assertEqual(f.bh_reject(Fraction(1, 100), Fraction(6, 10)), (True, False))
        self.assertEqual(f.bh_reject(Fraction(4, 100), Fraction(4, 100)), (True, True))
        self.assertEqual(f.bh_reject(Fraction(3, 100), Fraction(6, 10)), (False, False))
        for alpha in (0, 1):
            with self.assertRaises(ValueError):
                f.bh_reject(Fraction(1, 100), Fraction(1, 2), alpha=alpha)

    def test_e_value_is_an_exact_null_martingale(self):
        self.assertEqual(f.e_value(0, 0), Fraction(1))
        for n in range(1, 6):
            mean = sum(f.e_value(n, s) * math.comb(n, s) for s in range(n + 1)) / 2 ** n
            self.assertEqual(mean, Fraction(1))
        for n in range(0, 5):
            for s in range(n + 1):
                self.assertEqual((f.e_value(n + 1, s) + f.e_value(n + 1, s + 1)) / 2, f.e_value(n, s))

    def test_e_value_refuses_bad_indices(self):
        for n, s in ((-1, 0), (2, 3)):
            with self.assertRaises(ValueError):
                f.e_value(n, s)

    def test_ebh_thresholds_at_alpha_one_twentieth(self):
        self.assertEqual(f.ebh_reject(Fraction(40), Fraction(1)), (True, False))
        self.assertEqual(f.ebh_reject(Fraction(20), Fraction(20)), (True, True))
        self.assertEqual(f.ebh_reject(Fraction(399, 10), Fraction(1)), (False, False))


