#!/usr/bin/env python3
"""Controls for challenge_binomial_v58 (exact Test C enumeration, 2026-12-31)."""
import json
import subprocess
import sys
import unittest
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import challenge_binomial_v58 as c  # noqa: E402

F = Fraction
RECEIPT = REPO_ROOT / "data" / "mqr_58_challenge_binomial_results_20261231.json"
NOTE = REPO_ROOT / "research" / "mqr_58_question_directed_access_20261129.md"


class TailsTest(unittest.TestCase):
    def test_hand_evaluated_small_cases(self):
        self.assertEqual(c.tails(2, 1, c.LOW), (F(39, 400), F(361, 400)))
        self.assertEqual(c.tails(2, 1, c.HIGH), (F(9, 25), F(16, 25)))

    def test_tails_sum_to_one_and_hit_threshold_edges(self):
        for n in (1, 2, 5, 17, 50):
            for world in (c.LOW, c.HIGH):
                self.assertEqual(c.tails(n, 0, world), (F(1), F(0)))
                self.assertEqual(c.tails(n, n + 1, world), (F(0), F(1)))
                for k in (1, n // 2, n):
                    self.assertEqual(sum(c.tails(n, k, world)), 1)

    def test_upper_tail_is_non_increasing_in_k(self):
        for world in (c.LOW, c.HIGH):
            values = [c.tails(10, k, world)[0] for k in range(12)]
            self.assertTrue(all(a >= b for a, b in zip(values, values[1:])))


class SearchTest(unittest.TestCase):
    def test_smallest_n_and_unique_threshold(self):
        qualifying, best, pairs = c.search()
        self.assertEqual([(n, k) for n, k, _, _ in qualifying], [(50, 6)])
        self.assertEqual(pairs, 1375)
        self.assertTrue(all(n >= 50 for n, _, _, _ in qualifying))
        self.assertEqual(best[49][0], 6)
        self.assertGreater(best[49][1], c.ALPHA)

    def test_exact_qualifying_tails_and_neighbours(self):
        qualifying, _, _ = c.search()
        _, k, fp, fr = qualifying[0]
        self.assertLessEqual(fp, c.ALPHA)
        self.assertLessEqual(fr, c.ALPHA)
        self.assertEqual((float(fp), float(fr)), (0.037776172989777285, 0.04802721937073353))
        for kk in (k - 1, k + 1):
            self.assertFalse(c.tails(50, kk, c.LOW)[0] <= c.ALPHA and c.tails(50, kk, c.HIGH)[1] <= c.ALPHA)

    def test_recorded_decimals_are_correctly_rounded_and_match_the_note(self):
        fp = c.tails(50, 6, c.LOW)[0]
        fr = c.tails(50, 6, c.HIGH)[1]
        prev = c.search()[1][49][1]
        note = NOTE.read_text(encoding="utf-8")
        for key, value in (("false_preserve", fp), ("false_retire", fr), ("n_minus_1_best_worst_error", prev)):
            self.assertEqual(c.RECORDED[key], float(value))  # float(Fraction) is correctly rounded
            self.assertIn(str(c.RECORDED[key])[1:], note)   # the note prints the same literal


class RecurrenceTest(unittest.TestCase):
    def test_qualifying_tails_within_stated_tolerance(self):
        lo_up, _ = c.recurrence_tails(50, 0.05, 6)
        _, hi_lt = c.recurrence_tails(50, 0.20, 6)
        d1 = abs(lo_up - float(c.tails(50, 6, c.LOW)[0]))
        d2 = abs(hi_lt - float(c.tails(50, 6, c.HIGH)[1]))
        self.assertLessEqual(max(d1, d2), c.RECURRENCE_TOL)
        self.assertAlmostEqual(sum(c.recurrence_tails(50, 0.05, 6)), 1.0, places=12)


class ReceiptTest(unittest.TestCase):
    def test_receipt_reproduces_from_the_script(self):
        out = subprocess.run([sys.executable, str(HERE / "challenge_binomial_v58.py")],
                             capture_output=True, text=True, check=True).stdout
        self.assertEqual(json.loads(out), json.loads(RECEIPT.read_text(encoding="utf-8")))


if __name__ == "__main__":
    unittest.main()
