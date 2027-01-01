#!/usr/bin/env python3
"""Controls for the sequential t-null hit-rate module (MQR 5.8, 2027-01-02)."""
import json
import math
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import studentized_gap_sequential_v58 as q  # noqa: E402
import studentized_gap_v58 as s  # noqa: E402

RECEIPT = REPO_ROOT / "data" / "mqr_58_studentized_gap_sequential_20270102.json"


class ExactHitTest(unittest.TestCase):
    def test_q_star_matches_the_one_step_threshold(self):
        self.assertAlmostEqual(q.q_star(1), s.one_step_threshold(0.05), places=9)

    def test_exact_n1_equals_the_f_tail(self):
        for nu in q.EXACT_NUS:
            self.assertAlmostEqual(q.exact_sup_hit(nu, 1), s.f_tail(q.q_star(1), nu), places=14)

    def test_exact_is_cumulative_and_violates_the_bound_for_small_nu(self):
        for nu in q.EXACT_NUS:
            self.assertLess(q.exact_sup_hit(nu, 1), q.exact_sup_hit(nu, 2))
            self.assertLess(q.exact_sup_hit(nu, 2), q.exact_sup_hit(nu, 3))
        self.assertGreater(q.exact_sup_hit(1, 1), 0.05)
        self.assertGreater(q.exact_sup_hit(2, 1), 0.05)
        self.assertGreater(q.exact_sup_hit(4, 3), 0.05)
        self.assertLess(q.exact_sup_hit(9, 3), 0.05)

    def test_bad_arguments_are_refused(self):
        with self.assertRaises(ValueError):
            q.exact_sup_hit(4, 4)
        with self.assertRaises(ValueError):
            q.simulate_hit(4, "other", b=10)


class SimulationTest(unittest.TestCase):
    def test_seeded_simulation_is_reproducible(self):
        self.assertEqual(q.simulate_hit(4, "disjoint", b=300, seed=7),
                         q.simulate_hit(4, "disjoint", b=300, seed=7))

    def test_disjoint_simulation_agrees_with_exact_quadrature(self):
        recorded = json.loads(RECEIPT.read_text(encoding="utf-8"))
        b = recorded["sim_b"]
        for nu, exact in recorded["exact_sup_hit_by_nu_n1_n2_n3"].items():
            row = recorded["sim_sup_hit_by_design_nu"]["disjoint"][nu]
            for i in range(3):
                se = math.sqrt(exact[i] * (1.0 - exact[i]) / b)
                self.assertLess(abs(row[i] - exact[i]), 4.0 * se)

    def test_rolling_window_departs_from_the_disjoint_design(self):
        recorded = json.loads(RECEIPT.read_text(encoding="utf-8"))
        dis = recorded["sim_sup_hit_by_design_nu"]["disjoint"]["19"][-1]
        rol = recorded["sim_sup_hit_by_design_nu"]["rolling"]["19"][-1]
        se = math.sqrt(dis * (1.0 - dis) / recorded["sim_b"]) + math.sqrt(rol * (1.0 - rol) / recorded["sim_b"])
        self.assertGreater(abs(dis - rol), 4.0 * se)

    def test_repair_hit_rate_stays_below_alpha(self):
        self.assertLessEqual(q.repair_hit_rate(), q.LEVEL)


class ReceiptTest(unittest.TestCase):
    def test_receipt_matches_module_output(self):
        recorded = json.loads(RECEIPT.read_text(encoding="utf-8"))
        self.assertEqual(recorded, json.loads(json.dumps(q.build_results())))

    def test_receipt_flags_the_violation(self):
        recorded = json.loads(RECEIPT.read_text(encoding="utf-8"))
        self.assertGreater(recorded["exact_sup_hit_by_nu_n1_n2_n3"]["4"][2], 0.05)
        self.assertLess(recorded["repair_capped_f_nu4_hit_rate_n100"], 0.05)


if __name__ == "__main__":
    unittest.main()
