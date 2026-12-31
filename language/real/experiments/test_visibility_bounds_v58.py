#!/usr/bin/env python3
"""Controls for visibility_bounds_v58 (exact Proposition A / B verification, 2026-12-31)."""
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

import visibility_bounds_v58 as v  # noqa: E402

F = Fraction
RECEIPT = REPO_ROOT / "data" / "mqr_58_visibility_bounds_results_20261231.json"

class PropositionATest(unittest.TestCase):
    def test_identified_interval_endpoints(self):
        self.assertEqual(v.identified_interval(F(1, 25), F(1, 2), F(4, 5)), (F(1, 20), F(2, 25)))
        self.assertEqual(v.identified_interval(F(1, 25), F(0), F(1)), (F(1, 25), F(1)))
        self.assertEqual(v.identified_interval(F(1, 25), F(0), F(4, 5)), (F(1, 20), F(1)))
        self.assertEqual(v.identified_interval(F(0), F(0), F(1)), (F(0), F(1)))
        self.assertEqual(v.identified_interval(F(0), F(1, 2), F(1)), (F(0), F(0)))

    def test_rejects_outside_the_frozen_model(self):
        for args in ((F(9, 10), F(0), F(4, 5)), (F(1, 25), F(3, 4), F(1, 2)), (F(1, 25), F(0), F(2)),
                     (F(-1, 10), F(0), F(1))):
            with self.assertRaises(ValueError):
                v.identified_interval(*args)

    def test_interval_is_sharp_over_a_q_grid(self):
        r, ql, qh = F(1, 25), F(1, 2), F(4, 5)
        lo, hi = v.identified_interval(r, ql, qh)
        grid = {r / F(k, 100) for k in range(50, 81)}
        self.assertTrue(all(lo <= p <= hi for p in grid))
        self.assertEqual((min(grid), max(grid)), (lo, hi))  # q_high, q_low

    def test_frozen_worlds_share_passive_law_and_split_action(self):
        (p1, q1), (p2, q2) = v.WORLD_LOW, v.WORLD_HIGH
        self.assertEqual(p1 * q1, p2 * q2)
        self.assertEqual(p1 * q1, F(1, 25))
        self.assertLess(p1, v.THRESHOLD)
        self.assertGreater(p2, v.THRESHOLD)

    def test_passive_rule_error_floor_is_one_half(self):
        worst = [v.worst_error(F(k, 100)) for k in range(101)]
        self.assertEqual(min(worst), F(1, 2))
        self.assertTrue(all(w >= F(1, 2) for w in worst))
        self.assertEqual(v.worst_error(F(1, 2)), F(1, 2))

class PropositionBTest(unittest.TestCase):
    def test_lower_endpoint_is_union_positivity_bound(self):
        self.assertEqual(v.paired_lower_endpoint(v.PAIRED_TABLE), F(9, 200))
        for k in range(0, 45):   # p = k/1000 < m = 45/1000
            with self.assertRaises(ValueError):
                v.conditional_cell_masses(F(k, 1000), v.PAIRED_TABLE)

    def test_construction_is_feasible_above_and_reconstructs_table(self):
        m = v.paired_lower_endpoint(v.PAIRED_TABLE)
        for p in (m, F(1, 20), F(1, 5), F(1, 2), F(1)):
            cells = v.conditional_cell_masses(p, v.PAIRED_TABLE)
            self.assertEqual(sum(cells), 1)
            self.assertTrue(all(c >= 0 for c in cells))
            self.assertEqual(v.reconstruct(p, cells), v.PAIRED_TABLE)

    def test_frozen_conditionals_and_covariances(self):
        low = (F(70, 100), F(10, 100), F(10, 100), F(10, 100))
        high = (F(175, 1000), F(25, 1000), F(25, 1000), F(775, 1000))
        self.assertEqual((v.conditional_covariance(low), v.conditional_covariance(high)), (F(3, 50), F(27, 200)))
        self.assertEqual(v.reconstruct(F(1, 20), low), v.PAIRED_TABLE)
        self.assertEqual(v.reconstruct(F(1, 5), high), v.PAIRED_TABLE)

    def test_ci_inversion_is_feasible_and_reproduces_the_table(self):
        t = v.PAIRED_TABLE
        p = (t[0] + t[1]) * (t[0] + t[2]) / t[0]
        self.assertEqual(p, F(8, 175))
        q = (t[0] + t[1]) / p
        self.assertEqual(q, F(7, 8))
        cells = (q ** 2, q * (1 - q), (1 - q) * q, (1 - q) ** 2)
        self.assertEqual(v.reconstruct(p, cells), t)
        self.assertGreaterEqual(p, v.paired_lower_endpoint(t))

    def test_renewed_access_cross_time_and_shared_gate_alias(self):
        r = F(1, 25)
        self.assertEqual((r * r / F(1, 20), r * r / F(1, 5)), (F(4, 125), F(1, 125)))
        self.assertEqual((F(8, 175) / F(1, 20), F(8, 175) / F(1, 5)), (F(32, 35), F(8, 35)))
        for p in (F(1, 20), F(1, 5)):
            self.assertEqual(p * (F(8, 175) / p) * F(7, 8), r)

class ReceiptTest(unittest.TestCase):
    def test_receipt_reproduces_from_the_script(self):
        out = subprocess.run([sys.executable, str(HERE / "visibility_bounds_v58.py")],
                             capture_output=True, text=True, check=True).stdout
        self.assertEqual(json.loads(out), json.loads(RECEIPT.read_text(encoding="utf-8")))

if __name__ == "__main__":
    unittest.main()
