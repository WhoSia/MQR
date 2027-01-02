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


class LatticeTest(unittest.TestCase):
    def test_lattice_run_matches_path_enumeration(self):
        looks = 4
        rule = lambda n, a, b: f.bh_reject(f.pval(n, a), f.pval(n, b))
        ever, fdr = f.lattice_run(rule, f.P1, f.P0, looks=looks)
        ever_e, fdr_e = Fraction(0), Fraction(0)
        for path in itertools.product((0, 1), repeat=2 * looks):
            prob = Fraction(1)
            for i in range(looks):
                prob *= (f.P1 if path[2 * i] else 1 - f.P1) * (f.P0 if path[2 * i + 1] else 1 - f.P0)
            a = b = 0
            for n in range(1, looks + 1):
                a, b = a + path[2 * (n - 1)], b + path[2 * (n - 1) + 1]
                r1, r2 = rule(n, a, b)
                if r1 or r2:
                    ever_e += prob
                    if r2:
                        fdr_e += prob / (int(r1) + int(r2))
                    break
        self.assertEqual((ever, fdr), (ever_e, fdr_e))

    def test_sup_e_pmf_is_a_probability_law_and_respects_ville(self):
        pmf = f.sup_e_pmf()
        self.assertEqual(sum(pmf.values()), Fraction(1))
        e_sup = sum(top * p for top, p in pmf.items())
        self.assertGreater(e_sup, 1)
        for t in (10, 20, 40):
            self.assertLessEqual(sum(p for top, p in pmf.items() if top >= t), Fraction(1, t))
        self.assertLessEqual(f.ebh_on_max_fwer(), f.ALPHA)
        self.assertGreater(f.ebh_on_max_fwer(), 0)

    def test_staggered_tau_means_match_path_enumeration(self):
        for looks in (1, 2, 3, 5):
            total1 = total2 = Fraction(0)
            for u in itertools.product((1, -1), repeat=looks + 1):
                tau = looks
                for n in range(1, looks + 1):
                    if u[n] == -1:
                        tau = n
                        break
                m1 = m2 = Fraction(1)
                for i in range(tau):
                    m1 *= Fraction(2 + u[i], 2)
                    m2 *= Fraction(2 + u[i + 1], 2)
                total1 += m1
                total2 += m2
            self.assertEqual(total1 / 2 ** (looks + 1), 2 - Fraction(3, 4) ** (looks - 1))
            self.assertEqual(total2 / 2 ** (looks + 1), Fraction(1))
            self.assertEqual(f.staggered_tau_means(looks), (2 - Fraction(3, 4) ** (looks - 1), Fraction(1)))

    def test_staggered_boundaries_stay_below_alpha_and_tail(self):
        self.assertLessEqual(f.staggered_ever(20), f.ALPHA)
        self.assertLessEqual(f.staggered_ever(300), f.ALPHA)
        self.assertLess(f.staggered_ever(20), f.staggered_ever(300))
        self.assertEqual(f.staggered_tau_tail(20, f.LOOKS), Fraction(9, 2048))
        self.assertLessEqual(f.staggered_tau_tail(20, f.LOOKS), Fraction(1, 20))
        with self.assertRaises(ValueError):
            f.ebh_reject(Fraction(1), Fraction(1), alpha=0)


class ReceiptTest(unittest.TestCase):
    def test_receipt_matches_module_output(self):
        recorded = json.loads(RECEIPT.read_text(encoding="utf-8"))
        self.assertEqual(recorded, json.loads(json.dumps(f.build_results())))

    def test_receipt_flags_the_peeking_breach_and_the_repair(self):
        r = json.loads(RECEIPT.read_text(encoding="utf-8"))
        self.assertLessEqual(r["global_null_fwer"]["fixed_bh"], float(f.ALPHA))
        self.assertGreater(r["global_null_fwer"]["peeking_bh"], float(f.ALPHA))
        self.assertLessEqual(r["global_null_fwer"]["peeking_ebh"], float(f.ALPHA))
        self.assertLessEqual(r["global_null_fwer"]["fixed_ebh"], float(f.ALPHA))
        self.assertGreater(r["partial_null_fdr"]["peeking_bh"], r["partial_null_fdr"]["fixed_bh"])
        self.assertLessEqual(r["partial_null_fdr"]["peeking_ebh"], float(f.ALPHA))
        self.assertGreater(r["alternative_ever_reject"]["peeking_ebh"],
                           r["alternative_ever_reject"]["fixed_ebh"])
        self.assertGreater(r["running_max"]["E_sup_e_null"], 1.0)
        self.assertGreater(r["staggered"]["E_M1_tau"], 1.0)
        self.assertEqual(r["staggered"]["E_M2_tau"], 1.0)


if __name__ == "__main__":
    unittest.main()
