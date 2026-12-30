#!/usr/bin/env python3
"""Boundary controls for the MQR LIRA 1.0 priority audit (mqr_lira_audit.py).

Run: python3 -m unittest language/real/experiments/test_mqr_lira_audit_boundaries.py

The 0.80 / 0.60 recommendation cut-offs, the zero floor of the risk penalty and
the Decimal delta string all sit on boundaries. The R78 integration script
(test_mqr_lira_integration.py) calls self_test() first; self_test() compared the
recorded delta string "0.0500" with "0.05" and failed before any integration
check could run (fixed in the same change). Standard library only.
"""
from __future__ import annotations

import sys
import unittest
from decimal import Decimal as D
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import mqr_lira_audit as lira  # noqa: E402

GATES = {k: None for k in lira.RELEASE_GATES}


def uniform(dim: str, risk: str = "0", gates: dict | None = None) -> lira.Assessment:
    """Five equal dimension ratings with the given risk and release gates."""
    return lira.Assessment("synthetic", (D(dim),) * 5, D(risk), None, (),
                           GATES if gates is None else gates)


class PriorityBoundaryTests(unittest.TestCase):
    def test_weights_sum_to_one(self) -> None:
        self.assertEqual(sum(lira.WEIGHTS, D(0)), D(1))

    def test_exact_080_is_prioritize_pilot(self) -> None:
        case = uniform("0.80")
        self.assertEqual(case.priority(), D("0.80"))
        self.assertEqual(case.recommendation(), "PRIORITIZE_PILOT")

    def test_just_below_080_is_conditional_pilot(self) -> None:
        self.assertEqual(uniform("0.7999").recommendation(), "CONDITIONAL_PILOT")

    def test_risk_penalty_moves_the_080_cut_off(self) -> None:
        hit = lira.Assessment("synthetic", (D("0.85"),) * 5, D("0.25"), None, (), GATES)
        miss = lira.Assessment("synthetic", (D("0.8499"),) * 5, D("0.25"), None, (), GATES)
        self.assertEqual(hit.priority(), D("0.80"))
        self.assertEqual(hit.recommendation(), "PRIORITIZE_PILOT")
        self.assertEqual(miss.recommendation(), "CONDITIONAL_PILOT")

    def test_exact_060_is_conditional_pilot_and_below_is_defer(self) -> None:
        case = uniform("0.60")
        self.assertEqual(case.priority(), D("0.60"))
        self.assertEqual(case.recommendation(), "CONDITIONAL_PILOT")
        self.assertEqual(uniform("0.5999").recommendation(), "DEFER_OR_REVISE")

    def test_penalty_floors_at_zero(self) -> None:
        case = lira.Assessment("synthetic", (D(0),) * 5, D(1), None, (), GATES)
        self.assertEqual(case.priority(), D(0))
        self.assertEqual(case.recommendation(), "DEFER_OR_REVISE")


class RecordAndReleaseTests(unittest.TestCase):
    def test_recorded_delta_equals_priority_minus_prior(self) -> None:
        case = lira.Assessment("same-target", (D("0.8"),) * 5, D("0.25"), D("0.70"),
                               ("R67",), {**GATES, "primary_source_read": "R67"})
        record = case.record()
        self.assertEqual(case.priority(), D("0.75"))
        self.assertIsNotNone(record["delta"])
        self.assertEqual(D(record["delta"]), D("0.05"))
        self.assertEqual(D(record["current"]) - D(record["previous"]), D(record["delta"]))
        self.assertFalse(record["score_is_probability"])
        self.assertEqual(record["promotion"]["status"], "HOLD")

    def test_first_assessment_has_no_delta(self) -> None:
        record = uniform("0.8").record()
        self.assertIsNone(record["previous"])
        self.assertIsNone(record["delta"])

    def test_one_missing_gate_keeps_release_on_hold(self) -> None:
        passed = {k: "synthetic-id-" + k for k in lira.RELEASE_GATES}
        self.assertEqual(uniform("0.9", gates=passed).release()["status"],
                         "ELIGIBLE_FOR_EXTERNAL_REVIEW_NOT_ACCEPTED")
        for gate in lira.RELEASE_GATES:
            partial = dict(passed)
            partial[gate] = None
            release = uniform("0.9", gates=partial).release()
            self.assertEqual(release["status"], "HOLD", gate)
            self.assertEqual(release["missing"], [gate])
            self.assertTrue(release["noncompensatory"])

    def test_self_test_passes(self) -> None:
        self.assertEqual(lira.self_test()["result"], "PASS_LIRA_1_0")


if __name__ == "__main__":
    unittest.main()
