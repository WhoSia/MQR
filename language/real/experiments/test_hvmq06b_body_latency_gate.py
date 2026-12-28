#!/usr/bin/env python3
"""Controls for the HV-MQ-06b note-body classification and verification-latency gate.

Run: python3 -m unittest language/real/experiments/test_hvmq06b_body_latency_gate.py
The live controls read the frozen 5.8 windows (0d3e883..34cc90b and the
extension to 10086e53) from this repository's own git history, which cannot
change without rewriting it.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))

import hvmq06b_body_latency_gate as gate  # noqa: E402
import hvmq06_program_drift_gate as base_gate  # noqa: E402

PREREG = REPO_ROOT / "data" / "mqr_58_hvmq06b_body_latency_plan_20261229.json"
RECEIPT = REPO_ROOT / "data" / "mqr_58_hvmq06b_body_latency_results_20261229.json"
PREREG_SHA256 = "8c55bfbdc7f3dda3cb11998d8fadacde91d7fe8fcfe1bce0585ce9eed8da3fcd"
RECEIPT_SHA256 = "9ce6fe663a2885889d87e04d84c9395458ec0c296496c550763911d8b407333d"
BASELINE_SHA = "34cc90b40d02114635553b7becf4dc0c1f5fbdda"
EXTENSION_HEAD = "10086e5327072d275fc0036d238608604930f1fa"
EXTENSION_FIRST = "55e845501864c0b95476e05b5cbec4ce810c3b6e"


def mk(sha_hex: str, iso: str, subject: str) -> dict[str, str]:
    """Build one parsed commit dict with a 40-hex sha."""
    sha = (sha_hex * 40)[:40]
    return {"sha": sha, "timestamp": iso, "date": iso[:10], "subject": subject}


class LogAndWindowTests(unittest.TestCase):
    def test_parse_commit_log_iso_valid(self) -> None:
        a, b = "a" * 40, "b" * 40
        text = (f"{a}\t2026-12-27T00:05:16+09:00\tPreregister alpha\n"
                f"{b}\t2026-12-27T00:12:13+09:00\tRecord alpha result\n\n")
        parsed = gate.parse_commit_log_iso(text)
        self.assertEqual(parsed[0], {"sha": a, "timestamp": "2026-12-27T00:05:16+09:00",
                                     "date": "2026-12-27", "subject": "Preregister alpha"})
        self.assertEqual(parsed[1]["date"], "2026-12-27")
        self.assertEqual(len(parsed), 2)

    def test_parse_commit_log_iso_rejects_malformed(self) -> None:
        ok = "c" * 40
        bad = ["only\ttwo", f"xyz\t2026-12-27T00:00:00+09:00\tx",
               f"{ok}\t2026-12-27T00:00:00\tno timezone", f"{ok}\tnot-a-time\tx",
               f"{ok}\t2026-12-27T00:00:00+09:00\t  ",
               f"{ok}\t2026-12-27T00:00:00+09:00\ta\n{ok}\t2026-12-28T00:00:00+09:00\tb"]
        for text in bad:
            with self.assertRaises(ValueError, msg=text):
                gate.parse_commit_log_iso(text)
        with self.assertRaises(TypeError):
            gate.parse_commit_log_iso(None)  # type: ignore[arg-type]

    def test_slice_window_inclusive_and_extension_exclusive(self) -> None:
        commits = [mk(f"{i:02d}", f"2026-12-{10 + i:02d}T01:00:00+09:00", f"s{i}")
                   for i in range(1, 6)]
        inclusive = gate.slice_window(commits, commits[1]["sha"], commits[3]["sha"])
        self.assertEqual(inclusive, commits[1:4])
        exclusive = gate.slice_window(commits, commits[1]["sha"], commits[4]["sha"],
                                      start_exclusive=True)
        self.assertEqual(exclusive, commits[2:5])
        self.assertEqual(exclusive[0]["subject"], "s3")

    def test_slice_window_rejects_missing_or_reversed(self) -> None:
        commits = [mk(f"{i:02d}", f"2026-12-{10 + i:02d}T01:00:00+09:00", f"s{i}")
                   for i in range(1, 5)]
        with self.assertRaises(ValueError):
            gate.slice_window(commits, "deadbee", commits[-1]["sha"])
        with self.assertRaises(ValueError):
            gate.slice_window(commits, commits[3]["sha"], commits[1]["sha"])
        with self.assertRaises(ValueError):
            gate.slice_window([], commits[0]["sha"], commits[1]["sha"])
        with self.assertRaises(ValueError):
            gate.slice_window(commits, commits[-1]["sha"], commits[-1]["sha"],
                              start_exclusive=True)


class DocumentTests(unittest.TestCase):
    def test_split_title_body(self) -> None:
        text = "\n# MQR 5.8 — Sample Note\n\nFirst body line.\nSecond body line.\n"
        title, body, idx = gate.split_title_body(text)
        self.assertEqual(title, "MQR 5.8 — Sample Note")
        self.assertEqual(idx, 1)
        self.assertEqual(body, "\nFirst body line.\nSecond body line.")

    def test_split_rejects_empty_document_or_body(self) -> None:
        for text in ("", "   \n\n", "# Title only"):
            with self.assertRaises(ValueError, msg=repr(text)):
                gate.split_title_body(text)

    def test_classify_document_uses_title_and_body_separately(self) -> None:
        text = ("# Open Alternative Sciences Draft\n\n"
                "We prerecord the plan and verify the receipt.\n")
        self.assertEqual(gate.classify_document(text),
                         (gate.ORIGIN_RETURN, gate.VERIFICATION_STEP))
        text2 = "# MQR 5.8 — HV-MQ-06 Programme Verification-Drift Gate\n\nA clean paragraph.\n"
        self.assertEqual(gate.classify_document(text2), (gate.NEUTRAL, gate.NEUTRAL))
        self.assertEqual(base_gate.classify_subject(text2.splitlines()[0].lstrip("# ")),
                         base_gate.NEUTRAL)

    def test_first_trigger_line_returns_first_matching_body_line(self) -> None:
        text = ("# Title\n\n"
                "plain line\n"
                "This line mentions a founding question here\n"
                "later we verify a receipt\n")
        trigger = gate.first_trigger_line(text, 0, gate.ORIGIN_RETURN)
        self.assertEqual(trigger["line"], 4)
        self.assertIn("founding question", trigger["quote"])
        trigger_v = gate.first_trigger_line(text, 0, gate.VERIFICATION_STEP)
        self.assertEqual(trigger_v["line"], 5)
        self.assertIsNone(gate.first_trigger_line(text, 0, gate.NEUTRAL))

    def test_confusion_block_counts_agreement_and_rate(self) -> None:
        conf = gate.new_confusion()
        conf[gate.ORIGIN_RETURN][gate.ORIGIN_RETURN] = 1
        conf[gate.VERIFICATION_STEP][gate.VERIFICATION_STEP] = 2
        conf[gate.VERIFICATION_STEP][gate.ORIGIN_RETURN] = 1
        block = gate.confusion_block(conf)
        self.assertEqual(block["agreement"], 3)
        self.assertEqual(block["total"], 4)
        self.assertEqual(block["agreement_rate"], 0.75)
        self.assertEqual(block["row_totals"][gate.VERIFICATION_STEP], 3)
        self.assertEqual(block["column_totals"][gate.ORIGIN_RETURN], 2)


class LatencyTests(unittest.TestCase):
    def test_commit_subject_kind(self) -> None:
        self.assertEqual(gate.commit_subject_kind("Preregister Waveform Cumulant Access Tests"), "prereg")
        self.assertEqual(gate.commit_subject_kind("MQR: prerecord clock-gauge plan"), "prereg")
        self.assertEqual(gate.commit_subject_kind("Record Programme Result And Preregistered Mismatch"), "result")
        self.assertEqual(gate.commit_subject_kind("Add Waveform Cumulant Audit Script And Receipt"), "result")
        self.assertEqual(gate.commit_subject_kind("MQR: retain ... results"), "result")
        self.assertEqual(gate.commit_subject_kind("Add Claude Entry Point"), "other")

    def test_marker_latency_pairs_gap_and_elapsed(self) -> None:
        window = [
            mk("01", "2026-12-25T13:40:00+09:00", "Add something"),
            mk("02", "2026-12-25T13:45:00+09:00", "Preregister alpha tests"),
            mk("03", "2026-12-25T13:45:30+09:00", "Implement alpha"),
            mk("04", "2026-12-25T13:46:00+09:00", "Record alpha results"),
            mk("05", "2026-12-25T14:00:00+09:00", "Record beta results"),
        ]
        block = gate.measure_marker_latency(window)
        self.assertEqual(block["prereg_commits"], 1)
        self.assertEqual(block["result_commits"], 2)
        self.assertEqual(block["paired"], 1)
        self.assertEqual(block["unresolved"], 0)
        pair = block["pairs"][0]
        self.assertEqual(pair["prereg_index"], 1)
        self.assertEqual(pair["result_index"], 3)
        self.assertEqual(pair["commit_gap"], 2)
        self.assertEqual(pair["elapsed_minutes"], 1.0)
        self.assertEqual(block["commit_gap"]["median"], 2.0)

    def test_marker_latency_result_priority_and_unresolved(self) -> None:
        window = [
            mk("01", "2026-12-27T00:05:00+09:00", "Preregister HV-MQ-06 gate"),
            mk("02", "2026-12-27T00:06:00+09:00", "Add gate script"),
            mk("03", "2026-12-27T00:12:00+09:00",
               "Record Programme Result And Preregistered Mismatch"),
            mk("04", "2026-12-27T01:00:00+09:00", "Preregister second line"),
        ]
        block = gate.measure_marker_latency(window)
        self.assertEqual(block["prereg_commits"], 2)
        self.assertEqual(block["result_commits"], 1)
        self.assertEqual(block["paired"], 1)
        self.assertEqual(block["unresolved"], 1)
        self.assertEqual(block["pairs"][0]["commit_gap"], 2)
        self.assertEqual(block["pairs"][0]["elapsed_minutes"], 7.0)
        self.assertEqual(block["unresolved_items"][0]["index"], 3)

    def test_distribution_linear_quantiles(self) -> None:
        self.assertEqual(gate.distribution([4, 1, 3, 2]),
                         {"count": 4, "min": 1.0, "q1": 1.75, "median": 2.5,
                          "q3": 3.25, "max": 4.0})
        self.assertEqual(gate.percentile([1, 2, 3], 50), 2.0)
        self.assertEqual(gate.percentile([1, 2, 3], 25), 1.5)
        self.assertEqual(gate.distribution([]),
                         {"count": 0, "min": None, "q1": None, "median": None,
                          "q3": None, "max": None})
        with self.assertRaises(ValueError):
            gate.percentile([], 50)

    def test_lcp_length(self) -> None:
        self.assertEqual(gate.lcp_length("mqr_58_abc_plan", "mqr_58_abc_results"), 11)
        self.assertEqual(gate.lcp_length("abc", "abc"), 3)
        self.assertEqual(gate.lcp_length("abc", "xyz"), 0)

    def _file_window(self) -> tuple[list[dict[str, str]], dict[str, int],
                                    dict[str, list[tuple[str, str]]]]:
        window = [
            mk("01", "2026-12-07T06:10:00+09:00",
               "MQR: prerecord invariance target counterexamples"),
            mk("02", "2026-12-07T06:12:00+09:00", "MQR: implement target witnesses"),
            mk("03", "2026-12-07T06:13:00+09:00",
               "MQR: preserve population invariance counterexamples"),
        ]
        plan = "research/data/mqr_58_invariance_target_plan_20261207.json"
        result = "research/data/mqr_58_invariant_target_results_20261207.json"
        statuses = {
            window[0]["sha"]: [("A", plan)],
            window[1]["sha"]: [("A", "language/real/experiments/invariant_target_v58.mjs")],
            window[2]["sha"]: [("A", result)],
        }
        added = {plan: 0, "language/real/experiments/invariant_target_v58.mjs": 1, result: 2}
        return window, added, statuses

    def test_file_rule_strict_pairs_plan_to_results(self) -> None:
        window = [
            mk("01", "2026-12-07T06:10:00+09:00", "Preregister alpha"),
            mk("02", "2026-12-07T06:11:00+09:00", "Implement alpha"),
            mk("03", "2026-12-07T06:12:00+09:00", "Add alpha receipt"),
        ]
        plan = "data/mqr_58_alpha_plan_20261207.json"
        result = "data/mqr_58_alpha_results_20261207.json"
        statuses = {window[0]["sha"]: [("A", plan)],
                    window[1]["sha"]: [("A", "language/x.py")],
                    window[2]["sha"]: [("A", result)]}
        added = {plan: 0, "language/x.py": 1, result: 2}
        block = gate.measure_file_latency(window, added, statuses, relaxed=False)
        self.assertEqual(block["rule"], "file_strict")
        self.assertEqual(block["paired"], 1)
        self.assertEqual(block["pairs"][0]["commit_gap"], 2)
        self.assertEqual(block["pairs"][0]["result_path"], result)
        self.assertEqual(block["elapsed_minutes"]["median"], 2.0)

    def test_file_rule_relaxed_prefix_and_date_rule(self) -> None:
        window, added, statuses = self._file_window()
        strict = gate.measure_file_latency(window, added, statuses, relaxed=False)
        self.assertEqual(strict["paired"], 0)
        self.assertEqual(strict["unresolved"], 1)
        relaxed = gate.measure_file_latency(window, added, statuses, relaxed=True)
        self.assertEqual(relaxed["rule"], "file_relaxed")
        self.assertEqual(relaxed["paired"], 1)
        self.assertEqual(relaxed["unresolved"], 0)
        self.assertEqual(relaxed["pairs"][0]["result_index"], 2)
        self.assertTrue(relaxed["pairs"][0]["result_path"].endswith(
            "mqr_58_invariant_target_results_20261207.json"))

    def test_file_rule_relaxed_rejects_wrong_date_or_short_prefix(self) -> None:
        window = [
            mk("01", "2026-12-07T06:10:00+09:00", "Preregister alpha"),
            mk("02", "2026-12-07T06:12:00+09:00", "Record alpha"),
        ]
        plan = "data/mqr_58_alpha_plan_20261207.json"
        statuses = {window[0]["sha"]: [("A", plan)], window[1]["sha"]: []}
        added = {plan: 0, "data/mqr_58_alpha_results_20261208.json": 1,
                 "data/mqr_58_a_results_20261207.json": 1}
        block = gate.measure_file_latency(window, added, statuses, relaxed=True)
        self.assertEqual(block["paired"], 0)
        self.assertEqual(block["unresolved"], 1)


class VerifyTests(unittest.TestCase):
    def test_matches_suffix_semantics(self) -> None:
        self.assertTrue(gate.matches("x_ge", 0.6, 0.6))
        self.assertFalse(gate.matches("x_ge", 0.5, 0.6))
        self.assertTrue(gate.matches("x_le", 3.0, 3))
        self.assertFalse(gate.matches("x_le", 3.1, 3))
        self.assertTrue(gate.matches("x_lt", 1.0, 1440))
        self.assertFalse(gate.matches("x_lt", 1440, 1440))
        self.assertTrue(gate.matches("state", {"commits": 8, "status": "CLEAR"},
                                     {"commits": 8, "status": "CLEAR"}))
        self.assertFalse(gate.matches("x_ge", None, 1))

    def test_unknown_check_rejected(self) -> None:
        with self.assertRaises(ValueError):
            gate.evaluate_expectations({}, [{"id": "X", "claim": "c",
                                             "check": "weighted_score", "value": 1}])

    def test_evaluate_expectations_synthetic_report(self) -> None:
        report = {
            "windows": {
                "extension": {"counts": {"total": 8}, "status": "CLEAR"},
                "full": {"counts": {"total": 169}, "status": "VERIFICATION-DRIFT"},
            },
            "note_body": {"baseline": {"documents": 4, "agreement": 3,
                                       "agreement_rate": 0.75,
                                       "body_class_counts": {gate.VERIFICATION_STEP: 3}}},
            "latency": {"full": {"marker_rule": {"commit_gap": {"median": 3.0},
                                                 "elapsed_minutes": {"max": 60.0}}}},
        }
        items = [
            {"id": "E1", "claim": "c", "check": "full_window_state",
             "value": {"commits": 169, "status": "VERIFICATION-DRIFT"}},
            {"id": "E4", "claim": "c", "check": "baseline_title_body_agreement_ge", "value": 0.6},
            {"id": "E5", "claim": "c", "check": "full_marker_commit_gap_median_le", "value": 3},
            {"id": "E6", "claim": "c", "check": "full_marker_elapsed_max_minutes_lt", "value": 30},
        ]
        results = gate.evaluate_expectations(report, items)
        self.assertEqual([r["matched"] for r in results], [True, True, True, False])
        self.assertEqual(results[1]["observed"], 0.75)


class LiveRepositoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.prereg = gate.load_prereg(PREREG)
        cls.report = gate.build_report(REPO_ROOT, cls.prereg)

    def test_frozen_prereg_hash_and_constants(self) -> None:
        self.assertEqual(hashlib.sha256(PREREG.read_bytes()).hexdigest(), PREREG_SHA256)
        self.assertEqual(hashlib.sha256(RECEIPT.read_bytes()).hexdigest(), RECEIPT_SHA256)
        self.assertEqual(self.prereg["windows"]["baseline"]["to_sha"], BASELINE_SHA)
        self.assertEqual(self.prereg["windows"]["full"]["to_sha"], EXTENSION_HEAD)
        self.assertEqual(self.prereg["windows"]["extension"]["after_sha"], BASELINE_SHA)
        self.assertEqual(self.prereg["threshold_k"], base_gate.DEFAULT_THRESHOLD_K)
        self.assertEqual(self.prereg["operationalization"]["latency"]["prereg_subject_regex"],
                         gate.PREREG_SUBJECT_REGEX)
        self.assertEqual(self.prereg["operationalization"]["latency"]["result_subject_regex"],
                         gate.RESULT_SUBJECT_REGEX)

    def test_window_gate_numbers(self) -> None:
        win = self.report["windows"]
        self.assertEqual(win["baseline"]["counts"], {"total": 161, "origin_return": 9,
                                                     "verification_step": 119, "neutral": 33})
        self.assertEqual(win["baseline"]["status"], base_gate.DRIFT)
        self.assertEqual(win["baseline"]["runs"]["max_verification_run"], 28)
        self.assertEqual(win["extension"]["window"]["commits"], 8)
        self.assertEqual(win["extension"]["window"]["from_sha"], EXTENSION_FIRST)
        self.assertEqual(win["extension"]["counts"], {"total": 8, "origin_return": 1,
                                                      "verification_step": 3, "neutral": 4})
        self.assertEqual(win["extension"]["status"], base_gate.CLEAR)
        self.assertEqual(win["extension"]["runs"]["max_verification_run"], 1)
        self.assertEqual(win["extension"]["preregistration_commits"], 2)
        self.assertEqual(win["full"]["counts"], {"total": 169, "origin_return": 10,
                                                 "verification_step": 122, "neutral": 37})
        self.assertEqual(win["full"]["status"], base_gate.DRIFT)
        self.assertEqual(win["full"]["runs"]["max_verification_run"], 28)
        self.assertEqual(win["full"]["origin"]["gap_list"][-1], 38)
        self.assertEqual(win["full"]["origin"]["commits_since_last"], 0)

    def test_note_body_baseline(self) -> None:
        nb = self.report["note_body"]["baseline"]
        self.assertEqual(nb["documents"], 31)
        self.assertEqual(nb["title_class_counts"], {"ORIGIN_RETURN": 1, "VERIFICATION_STEP": 18,
                                                    "NEUTRAL": 12})
        self.assertEqual(nb["body_class_counts"], {"ORIGIN_RETURN": 7, "VERIFICATION_STEP": 24,
                                                   "NEUTRAL": 0})
        self.assertEqual(nb["confusion"][gate.ORIGIN_RETURN],
                         {"ORIGIN_RETURN": 1, "VERIFICATION_STEP": 0, "NEUTRAL": 0})
        self.assertEqual(nb["confusion"][gate.VERIFICATION_STEP],
                         {"ORIGIN_RETURN": 2, "VERIFICATION_STEP": 16, "NEUTRAL": 0})
        self.assertEqual(nb["confusion"][gate.NEUTRAL],
                         {"ORIGIN_RETURN": 4, "VERIFICATION_STEP": 8, "NEUTRAL": 0})
        self.assertEqual(nb["agreement"], 17)
        self.assertEqual(nb["agreement_rate"], 0.548387)
        self.assertEqual(len(nb["mismatches"]), 14)
        affine = next(m for m in nb["mismatches"]
                      if m["path"].endswith("mqr_58_affine_timing_bridge_and_metric_warrant_20261207.md"))
        self.assertEqual(affine["title_class"], gate.VERIFICATION_STEP)
        self.assertEqual(affine["body_class"], gate.ORIGIN_RETURN)
        self.assertEqual(affine["trigger_line"], 2)
        self.assertIn("founding question", affine["trigger_quote"])

    def test_note_body_extension(self) -> None:
        nb = self.report["note_body"]["extension"]
        self.assertEqual(nb["documents"], 32)
        self.assertEqual(nb["agreement"], 17)
        self.assertEqual(len(nb["mismatches"]), 15)
        added = next(m for m in nb["mismatches"]
                     if m["path"].endswith("mqr_58_hvmq06_program_drift_gate_20261226.md"))
        self.assertEqual(added["title_class"], gate.NEUTRAL)
        self.assertEqual(added["body_class"], gate.ORIGIN_RETURN)

    def test_commit_touched_baseline(self) -> None:
        ct = self.report["commit_touched"]["baseline"]
        self.assertEqual(ct["pairs"], 62)
        self.assertEqual(ct["commits_touching"], 60)
        self.assertEqual(ct["agreement"], 39)
        self.assertEqual(ct["agreement_rate"], 0.629032)
        self.assertEqual(len(ct["mismatches"]), 23)
        self.assertEqual(ct["confusion"][gate.VERIFICATION_STEP][gate.ORIGIN_RETURN], 9)
        self.assertEqual(ct["confusion"][gate.NEUTRAL][gate.VERIFICATION_STEP], 9)

    def test_marker_latency_full(self) -> None:
        block = self.report["latency"]["full"]["marker_rule"]
        self.assertEqual(block["prereg_commits"], 22)
        self.assertEqual(block["result_commits"], 25)
        self.assertEqual(block["paired"], 22)
        self.assertEqual(block["unresolved"], 0)
        self.assertEqual(block["commit_gap"],
                         {"count": 22, "min": 1.0, "q1": 2.0, "median": 3.0,
                          "q3": 5.75, "max": 10.0})
        self.assertEqual(block["elapsed_minutes"]["median"], 1.96665)
        self.assertEqual(block["elapsed_minutes"]["max"], 2513.6167)
        self.assertTrue(block["pairs"][0]["prereg_sha"].startswith("5d896e7"))
        self.assertEqual(block["pairs"][0]["commit_gap"], 5)
        self.assertEqual(block["pairs"][-1]["prereg_sha"][:7], "55e8455")
        self.assertEqual(block["pairs"][-1]["result_sha"][:7], "6ab8962")
        self.assertEqual(block["pairs"][-1]["commit_gap"], 3)

    def test_file_latency_full(self) -> None:
        lat = self.report["latency"]["full"]
        strict = lat["file_rule_strict"]
        self.assertEqual(strict["paired"], 19)
        self.assertEqual(strict["unresolved"], 3)
        self.assertEqual([u["index"] for u in strict["unresolved_items"]], [77, 94, 151])
        self.assertEqual(strict["commit_gap"]["median"], 2.0)
        self.assertEqual(strict["commit_gap"]["max"], 4.0)
        self.assertEqual(strict["elapsed_minutes"]["median"], 0.7167)
        self.assertEqual(strict["elapsed_minutes"]["max"], 6.95)
        relaxed = lat["file_rule_relaxed"]
        self.assertEqual(relaxed["paired"], 21)
        self.assertEqual(relaxed["unresolved"], 1)
        self.assertEqual([u["index"] for u in relaxed["unresolved_items"]], [77])

    def test_verify_status_and_expectations(self) -> None:
        result = gate.run_verify(REPO_ROOT, PREREG)
        v = result["verification"]
        self.assertEqual(v["status"], "MISMATCH")
        self.assertEqual((v["matched"], v["total"]), (4, 6))
        passed = {r["id"] for r in v["results"] if r["matched"]}
        failed = {r["id"] for r in v["results"] if not r["matched"]}
        self.assertEqual(passed, {"E1", "E2", "E3", "E5"})
        self.assertEqual(failed, {"E4", "E6"})
        e4 = next(r for r in v["results"] if r["id"] == "E4")
        self.assertAlmostEqual(e4["observed"], 17 / 31, places=5)
        e6 = next(r for r in v["results"] if r["id"] == "E6")
        self.assertEqual(e6["observed"], 2513.6167)

    def test_live_verify_reproduces_recorded_receipt(self) -> None:
        result = gate.run_verify(REPO_ROOT, PREREG)
        receipt = json.loads(RECEIPT.read_text(encoding="utf-8"))
        self.assertEqual(result["measurement"], receipt["measurement"])
        self.assertEqual(result["verification"], receipt["verification"])

    def test_cli_verify_exit_1_and_usage_error_exit_2(self) -> None:
        script = str(HERE / "hvmq06b_body_latency_gate.py")
        done = subprocess.run([sys.executable, script, "verify", "--repo", str(REPO_ROOT),
                               "--prereg", str(PREREG), "--format", "json"],
                              capture_output=True, text=True, check=False)
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertEqual(json.loads(done.stdout)["verification"]["status"], "MISMATCH")
        bad = subprocess.run([sys.executable, script, "verify", "--repo", str(REPO_ROOT),
                              "--prereg", str(PREREG.parent / "missing.json")],
                             capture_output=True, text=True, check=False)
        self.assertEqual(bad.returncode, 2)
        measure = subprocess.run([sys.executable, script, "measure", "--repo", str(REPO_ROOT),
                                  "--prereg", str(PREREG)],
                                 capture_output=True, text=True, check=False)
        self.assertEqual(measure.returncode, 0, measure.stderr)
        self.assertIn("window extension", measure.stdout)


if __name__ == "__main__":
    unittest.main()
