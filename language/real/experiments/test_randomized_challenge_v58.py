#!/usr/bin/env python3
"""Controls for randomized_challenge_v58 (Test D, exact randomized minimax, 2026-12-31)."""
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
import randomized_challenge_v58 as r  # noqa: E402

F = Fraction
RECEIPT = REPO_ROOT / "data" / "mqr_58_randomized_challenge_results_20261231.json"


class PmfTest(unittest.TestCase):
    def test_pmf_sums_to_one_and_matches_test_c_tails(self):
        for n in (3, 17, 49):
            lo, hi = r.pmf(n)
            self.assertEqual((sum(lo), sum(hi)), (1, 1))
            self.assertEqual(lo[3], c.tails(n, 3, c.LOW)[0] - c.tails(n, 4, c.LOW)[0])
            self.assertEqual(hi[n], c.tails(n, n, c.HIGH)[0] - c.tails(n, n + 1, c.HIGH)[0])
            self.assertTrue(all(x >= 0 for x in lo + hi))
        self.assertEqual(r.pmf(1), ([F(19, 20), F(1, 20)], [F(4, 5), F(1, 5)]))


class MinimaxTest(unittest.TestCase):
    def test_n_one_hand_value(self):
        row = r.minimax(1)
        self.assertEqual((row["m"], row["k"], row["gamma"]), (F(16, 35), 0, F(3, 7)))
        self.assertEqual((row["alpha"], row["beta"]), (F(16, 35), F(16, 35)))

    def test_randomization_lowers_smallest_n_to_49(self):
        rows = [r.minimax(n) for n in range(1, 51)]
        self.assertEqual([x["n"] for x in rows if x["m"] <= r.ALPHA], [49, 50])
        self.assertTrue(all(x["m"] > r.ALPHA for x in rows[:48]))
        self.assertEqual(rows[48]["k"], 5)
        self.assertEqual((rows[48]["alpha"], rows[48]["beta"]), (rows[48]["m"], rows[48]["m"]))
        self.assertLessEqual(rows[48]["m"], r.ALPHA)
        self.assertGreater(rows[47]["m"], r.ALPHA)
        self.assertTrue(all(b["m"] <= a["m"] for a, b in zip(rows, rows[1:])))

    def test_primal_threshold_matches_the_dual_on_every_n(self):
        for n in range(1, 51):
            row = r.minimax(n)
            lo, hi = r.pmf(n)
            best = min(r.primal_threshold(n, k, lo, hi)[0] for k in range(n + 1))
            self.assertEqual(best, row["m"])  # best randomized threshold = dual value
            self.assertEqual(row["w"], row["m"])

    def test_deterministic_test_c_result_is_unchanged(self):
        qualifying, best, _ = c.search()
        self.assertEqual([(n, k) for n, k, _, _ in qualifying], [(50, 6)])
        self.assertGreater(best[49][1], r.ALPHA)
        self.assertEqual(best[49][0], 6)


class ReceiptTest(unittest.TestCase):
    def test_receipt_reproduces_from_the_script(self):
        out = subprocess.run([sys.executable, str(HERE / "randomized_challenge_v58.py")],
                             capture_output=True, text=True, check=True).stdout
        self.assertEqual(json.loads(out), json.loads(RECEIPT.read_text(encoding="utf-8")))


if __name__ == "__main__":
    unittest.main()
