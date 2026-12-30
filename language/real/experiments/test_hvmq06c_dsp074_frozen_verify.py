#!/usr/bin/env python3
"""Lock the recorded HV-MQ-06c (DSP-074) verification outcome and its commit references.

1. The verify was honestly recorded as exit 1, MISMATCH 6/8 with E1 and E4 FAIL in
   data/mqr_58_hvmq06c_section_file_latency_results_20261230.json (commit 9b6272b).
   Re-running the frozen gate on the frozen prereg must reproduce the stored
   verification and measurement exactly; a later edit that "repairs" E1/E4 after
   the fact would change the receipt and fail here.
2. The receipt's `prereg_commit` e073d6c and `tool_commit` ecfe76d do not resolve in
   the repository or on GitHub: the three HV-MQ-06c commits were replayed with
   `git am` onto main, so the recorded hashes are the pre-replay ones. The pushed
   commits 840b968 (prereg), 9199378 (gate + controls) and 9b6272b (receipt + note)
   carry byte-identical blobs (see research/mqr_58_hvmq06c_commit_reference_erratum_20261231.md).
"""
from __future__ import annotations

import json
import subprocess
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]

import sys
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import hvmq06c_section_file_latency_gate as c  # noqa: E402

PREREG = REPO_ROOT / "data" / "mqr_58_hvmq06c_section_file_latency_plan_20261230.json"
RECEIPT = REPO_ROOT / "data" / "mqr_58_hvmq06c_section_file_latency_results_20261230.json"
PLAN_REL = "data/mqr_58_hvmq06c_section_file_latency_plan_20261230.json"
GATE_REL = "language/real/experiments/hvmq06c_section_file_latency_gate.py"
TEST_REL = "language/real/experiments/test_hvmq06c_section_file_latency_gate.py"


def _git(*args: str) -> str:
    return subprocess.run(["git", "-C", str(REPO_ROOT), *args], capture_output=True,
                          text=True, check=True).stdout.strip()


def _has_object(spec: str) -> bool:
    done = subprocess.run(["git", "-C", str(REPO_ROOT), "cat-file", "-e", spec],
                          capture_output=True, text=True, check=False)
    return done.returncode == 0


class FrozenVerifyTests(unittest.TestCase):
    def setUp(self):
        prereg = json.loads(PREREG.read_text(encoding="utf-8"))
        if not _has_object(f"{prereg['baseline_head']}^{{commit}}"):
            self.skipTest("history not available (shallow clone)")

    def test_recomputed_verification_equals_the_recorded_receipt(self):
        stored = json.loads(RECEIPT.read_text(encoding="utf-8"))
        result = c.run_verify(REPO_ROOT, PREREG)
        self.assertEqual(result["verification"], stored["verification"])
        self.assertEqual(result["measurement"], stored["measurement"])
        self.assertEqual(stored["exit_code"], 1)
        v = result["verification"]
        self.assertEqual(v["status"], "MISMATCH")
        self.assertEqual((v["matched"], v["total"]), (6, 8))
        self.assertEqual([r["id"] for r in v["results"] if not r["matched"]], ["E1", "E4"])
        by_id = {r["id"]: r for r in v["results"]}
        self.assertEqual(by_id["E1"]["observed"], 0.045455)
        self.assertEqual(by_id["E4"]["observed"], 0.0625)


class ReceiptCommitReferenceTests(unittest.TestCase):
    def setUp(self):
        if not _has_object("840b968^{commit}"):
            self.skipTest("history not available (shallow clone)")

    def test_recorded_hashes_are_dangling_and_map_to_pushed_commits(self):
        stored = json.loads(RECEIPT.read_text(encoding="utf-8"))
        self.assertEqual(stored["prereg_commit"], "e073d6c")
        self.assertEqual(stored["tool_commit"], "ecfe76d")
        for dangling in (stored["prereg_commit"], stored["tool_commit"]):
            self.assertFalse(_has_object(f"{dangling}^{{commit}}"), dangling)
        self.assertEqual(_git("rev-parse", f"840b968:{PLAN_REL}"), _git("rev-parse", f"HEAD:{PLAN_REL}"))
        self.assertEqual(_git("rev-parse", f"9199378:{GATE_REL}"), _git("rev-parse", f"HEAD:{GATE_REL}"))
        self.assertEqual(_git("rev-parse", f"9199378:{TEST_REL}"), _git("rev-parse", f"HEAD:{TEST_REL}"))
        self.assertEqual(_git("show", "-s", "--format=%s", "840b968"),
                         "Preregister HV-MQ-06c Section-Level Note Classes And File-First Latency Rule")
        self.assertEqual(_git("show", "-s", "--format=%s", "9199378"),
                         "Add HV-MQ-06c Section And File-First Latency Gate")
        self.assertEqual(_git("show", "-s", "--format=%s", "9b6272b"),
                         "Record HV-MQ-06c Section And File-First Latency Results")


if __name__ == "__main__":
    unittest.main()
