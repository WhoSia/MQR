#!/usr/bin/env python3
"""Tests for hvmq06c_vocabulary_diagnosis (HV-MQ-06c mismatch root-cause diagnosis, 2026-12-31)."""
from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import hvmq06_program_drift_gate as gate  # noqa: E402
import hvmq06c_section_file_latency_gate as c  # noqa: E402
import hvmq06c_vocabulary_diagnosis as d  # noqa: E402

PREREG = REPO_ROOT / "data" / "mqr_58_hvmq06c_section_file_latency_plan_20261230.json"
RECEIPT = REPO_ROOT / "data" / "mqr_58_hvmq06c_section_file_latency_results_20261230.json"


def _has_commit(sha: str) -> bool:
    done = subprocess.run(["git", "-C", str(REPO_ROOT), "cat-file", "-e", f"{sha}^{{commit}}"],
                          capture_output=True, text=True, check=False)
    return done.returncode == 0


class RuleTest(unittest.TestCase):
    def test_frozen_rule_is_the_frozen_classifier(self):
        for text in ("Founding question stays open", "A numerical check of the kernel",
                     "Nothing to report here", "open macro 5.8 horizon"):
            self.assertEqual(d.classify_with_rule(text, "frozen"), gate.classify_subject(text))

    def test_manuscript_is_a_substring_false_positive(self):
        text = "The manuscript reads clearly."  # 'script' inside 'manuscript'
        self.assertEqual(d.classify_with_rule(text, "frozen"), gate.VERIFICATION_STEP)
        self.assertEqual(d.classify_with_rule(text, "start_boundary"), gate.NEUTRAL)
        self.assertEqual(d.classify_with_rule(text, "whole_word"), gate.NEUTRAL)

    def test_prefix_stem_matches_word_start_but_not_whole_word(self):
        text = "We reproduce the table."  # 'reproduc' is a frozen prefix stem
        self.assertEqual(d.classify_with_rule(text, "frozen"), gate.VERIFICATION_STEP)
        self.assertEqual(d.classify_with_rule(text, "start_boundary"), gate.VERIFICATION_STEP)
        self.assertEqual(d.classify_with_rule(text, "whole_word"), gate.NEUTRAL)

    def test_origin_priority_in_every_rule(self):
        text = "The founding question and a numerical check"
        for rule in d.RULES:
            self.assertEqual(d.classify_with_rule(text, rule), gate.ORIGIN_RETURN)

    def test_unknown_rule_and_non_str(self):
        with self.assertRaises(ValueError):
            d.classify_with_rule("x", "nope")
        with self.assertRaises(TypeError):
            d.classify_with_rule(None, "frozen")  # type: ignore[arg-type]


class SectionTextsTest(unittest.TestCase):
    def test_mirrors_the_frozen_split(self):
        text = ("# Title\n\nIntro line.\n\n## Question\nWhy?\n### Deeper\nstill\n"
                "## Results\nPASS\n")
        frozen = c.split_sections(text)
        mine = d.section_texts(text)
        self.assertEqual([s["type"] for s in frozen], [t for t, _ in mine])
        self.assertEqual([s["chars"] for s in frozen], [len(body) for _, body in mine])
        self.assertEqual([s["class"] for s in frozen],
                         [gate.classify_subject(body) for _, body in mine])

    def test_blank_header_is_dropped_like_the_frozen_split(self):
        text = "# T\n\n## Next\nmore\n"
        self.assertEqual([t for t, _ in d.section_texts(text)], ["interpretation"])
        self.assertEqual([s["type"] for s in c.split_sections(text)], ["interpretation"])


class RepoDiagnosisTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        prereg = json.loads(PREREG.read_text(encoding="utf-8"))
        if not _has_commit(prereg["baseline_head"]):
            raise unittest.SkipTest("baseline_head history not available (shallow clone)")
        cls.report = d.build_report(REPO_ROOT, PREREG)

    def test_frozen_numbers_match_the_recorded_receipt(self):
        report = self.report
        receipt = json.loads(RECEIPT.read_text(encoding="utf-8"))
        baseline = receipt["measurement"]["sections"]["baseline"]
        self.assertEqual(report["documents"], baseline["documents"])
        self.assertEqual(report["sections"], baseline["sections"])
        self.assertEqual(report["rules"]["frozen"]["classes"], baseline["class_counts"])
        self.assertEqual(report["rules"]["frozen"]["neutral_share"], baseline["neutral_share"])
        self.assertEqual(report["rules"]["frozen"]["interpretation_origin_share"],
                         baseline["by_type"]["interpretation"]["origin_share"])

    def test_boundary_rules_do_not_reach_the_frozen_thresholds(self):
        report = self.report
        frozen = report["rules"]["frozen"]["neutral_share"]
        start = report["rules"]["start_boundary"]["neutral_share"]
        whole = report["rules"]["whole_word"]["neutral_share"]
        self.assertLess(frozen, start)
        self.assertLess(start, whole)
        for rule in d.RULES:
            self.assertFalse(report["rules"][rule]["meets_E1"], rule)
            self.assertFalse(report["rules"][rule]["meets_E4"], rule)
            self.assertLess(report["rules"][rule]["neutral_share"], 0.25, rule)
        self.assertEqual(report["vocabulary"]["origin_open_regex_sections"], 0)
        self.assertEqual(report["vocabulary"]["origin_markers"], 33)
        self.assertEqual(report["vocabulary"]["verification_markers"], 65)
        self.assertEqual(report["rules"]["frozen"]["interpretation_origin_share"], 0.0625)

    def test_script_inside_a_word_is_the_largest_substring_gap(self):
        report = self.report
        row = report["verification_marker_sections"]["script"]
        self.assertGreaterEqual(row["substring_only"], 30)
        self.assertLess(row["start_boundary"], row["frozen"])


if __name__ == "__main__":
    unittest.main()
