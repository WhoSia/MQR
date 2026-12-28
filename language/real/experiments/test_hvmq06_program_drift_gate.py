#!/usr/bin/env python3
"""Controls for the HV-MQ-06 programme verification-drift gate.

Run: python3 -m unittest language/real/experiments/test_hvmq06_program_drift_gate.py
The live-baseline control reads the frozen 5.8 window (0d3e883..34cc90b) from
this repository's own git history, which cannot change without rewriting it.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))

import hvmq06_program_drift_gate as gate  # noqa: E402

PREREG = REPO_ROOT / "data" / "mqr_58_hvmq06_program_drift_plan_20261226.json"
RECEIPT = REPO_ROOT / "data" / "mqr_58_hvmq06_program_drift_results_20261226.json"
PREREG_SHA256 = "a64ee94447b038cc294c939f9a13bc750121a5c61b8daec9c954df4707e00bdf"
RECEIPT_SHA256 = "624ba7cdfa60f507cecccb8333306fce7f5e5313f6ea401977342d268f08744c"
BASELINE_SHA = "34cc90b40d02114635553b7becf4dc0c1f5fbdda"
V = "MQR: verify exact boundary witness"
O = "MQR: recover founding questions and founding agenda"
N = "Add Claude Entry Point"


def make_commits(subjects: list[str], start_day: int = 1) -> list[dict[str, str]]:
    """Build deterministic parsed commits with unique 40-hex shas."""
    commits = []
    for i, subject in enumerate(subjects):
        seed = f"{start_day + i}:{i}:{subject}".encode()
        commits.append({"sha": hashlib.sha1(seed).hexdigest(),
                        "date": f"2026-12-{(start_day + i - 1) % 28 + 1:02d}",
                        "subject": subject})
    return commits


def make_log_text(commits: list[dict[str, str]]) -> str:
    """Render commits in the `%H%x09%ad%x09%s` log format."""
    return "\n".join(f"{c['sha']}\t{c['date']}\t{c['subject']}" for c in commits) + "\n"


class ClassifierTests(unittest.TestCase):
    def test_origin_return_examples(self) -> None:
        examples = [
            "MQR: recover founding questions and prove scoped interleaving criterion",
            "Open Alternative Sciences Argument Draft",
            "Preserve MQR Intellectual Essentials And Research Intent",
            "MQR: open 5.8 question-directed inquiry and capability acquisition",
            "MQR: formally open user-approved 5.5 Genesis of Possible Sciences",
            "MQR 5.4: open inquiry horizon, recover original questions",
            "MQR: reconnect inquiry generation to founding ambition",
        ]
        for subject in examples:
            self.assertEqual(gate.classify_subject(subject), gate.ORIGIN_RETURN, subject)

    def test_verification_examples(self) -> None:
        examples = [
            "MQR: prerecord affine timing bridge and metric ambiguity test",
            "Add Waveform Cumulant Audit Script And Receipt",
            "Retain exact interference witnesses and 600 comparisons",
            "Correct Intrinsic Profile Cumulant Coefficients Script And Receipt",
            "Record Negative Noise Reversal And Calibration Results",
            "MQR 5.4 R124: executable SHA-pinned exact original 2024 FinBIF audit",
        ]
        for subject in examples:
            self.assertEqual(gate.classify_subject(subject), gate.VERIFICATION_STEP, subject)

    def test_original_source_audit_is_not_origin_return(self) -> None:
        subject = "MQR 5.4 R124: exact original 2024 GBIF archive audit"
        self.assertEqual(gate.classify_subject(subject), gate.VERIFICATION_STEP)

    def test_neutral_examples(self) -> None:
        examples = ["Add Claude Entry Point", "Authorize Direct AI Research Commits",
                    "Point Missing Literature to the Google Docs Ledger",
                    "Update latest ledger pointer"]
        for subject in examples:
            self.assertEqual(gate.classify_subject(subject), gate.NEUTRAL, subject)

    def test_origin_takes_priority_over_verification(self) -> None:
        self.assertEqual(gate.classify_subject("founding question calibration test"),
                         gate.ORIGIN_RETURN)

    def test_subject_boundary_validation(self) -> None:
        with self.assertRaises(TypeError):
            gate.classify_subject(None)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            gate.classify_subject("   ")


class ParserTests(unittest.TestCase):
    def test_parse_valid_log(self) -> None:
        commits = make_commits([V, O, N])
        parsed = gate.parse_commit_log(make_log_text(commits) + "\n\n")
        self.assertEqual(parsed, commits)

    def test_parse_rejects_malformed_lines(self) -> None:
        ok_sha = "a" * 40
        bad_lines = ["only\ttwo", "xyz\t2026-12-01\tsubject",
                     f"{ok_sha}\t2026-13-01\tsubject", f"{ok_sha}\t2026-12-01\t  ",
                     f"{ok_sha}\t2026-12-01\ta\n{ok_sha}\t2026-12-02\tb"]
        for text in bad_lines:
            with self.assertRaises(ValueError, msg=text):
                gate.parse_commit_log(text)

    def test_parse_requires_string(self) -> None:
        with self.assertRaises(TypeError):
            gate.parse_commit_log(None)  # type: ignore[arg-type]


class WindowTests(unittest.TestCase):
    def setUp(self) -> None:
        self.commits = make_commits([N, V, O, V, V])

    def test_slice_inclusive(self) -> None:
        picked = gate.slice_window(self.commits, self.commits[1]["sha"][:7],
                                   self.commits[3]["sha"][:7])
        self.assertEqual(picked, self.commits[1:4])

    def test_slice_defaults_to_whole_list(self) -> None:
        self.assertEqual(gate.slice_window(self.commits, None, None), self.commits)

    def test_slice_rejects_missing_or_reversed(self) -> None:
        with self.assertRaises(ValueError):
            gate.slice_window(self.commits, "deadbee", None)
        with self.assertRaises(ValueError):
            gate.slice_window(self.commits, self.commits[3]["sha"], self.commits[1]["sha"])
        with self.assertRaises(ValueError):
            gate.slice_window([], None, None)

    def test_slice_rejects_ambiguous_prefix(self) -> None:
        twin = [dict(self.commits[0]), dict(self.commits[0], sha=self.commits[0]["sha"][:-1] + "b")]
        with self.assertRaises(ValueError):
            gate.slice_window(twin, twin[0]["sha"][:38], None)


class AssessTests(unittest.TestCase):
    def test_threshold_boundaries(self) -> None:
        drift = gate.assess(make_commits([V, V, V, N]), 3)
        self.assertEqual(drift["status"], gate.DRIFT)
        watch = gate.assess(make_commits([V, V, N]), 3)
        self.assertEqual(watch["status"], gate.WATCH)
        self.assertEqual(watch["runs"]["max_verification_run"], 2)
        self.assertEqual(gate.assess(make_commits([V, V, O]), 3)["status"], gate.WATCH)
        self.assertEqual(gate.assess(make_commits([V, O, V, N]), 3)["status"], gate.CLEAR)
        self.assertEqual(gate.assess(make_commits([V, V, N]), 2)["status"], gate.DRIFT)

    def test_watch_requires_positive_run(self) -> None:
        self.assertEqual(gate.assess(make_commits([N, N]), 1)["status"], gate.CLEAR)

    def test_run_span_trailing_and_counts(self) -> None:
        report = gate.assess(make_commits([N, V, V, N, V, V, V, V, V]), 6)
        self.assertEqual(report["runs"]["max_verification_run"], 5)
        self.assertEqual(report["runs"]["trailing_verification_run"], 5)
        span = report["runs"]["max_run_span"]
        self.assertEqual(span["from_sha"], make_commits([N, V, V, N, V])[4]["sha"])
        self.assertEqual(report["counts"], {"total": 9, "origin_return": 0,
                                            "verification_step": 7, "neutral": 2})

    def test_no_origin_window(self) -> None:
        report = gate.assess(make_commits([V, N, V]), 6)
        origin = report["origin"]
        self.assertIsNone(origin["last"])
        self.assertEqual(origin["commits_since_last"], 3)
        self.assertEqual(origin["gap_list"], [])
        self.assertIsNone(origin["gap_max"])
        self.assertIsNone(origin["gap_median"])

    def test_origin_gaps_and_since_last(self) -> None:
        report = gate.assess(make_commits([O, V, V, O, V, V, V, O, V, N]), 6)
        origin = report["origin"]
        self.assertEqual(origin["gap_list"], [2, 3])
        self.assertEqual(origin["gap_max"], 3)
        self.assertEqual(origin["gap_median"], 2.5)
        self.assertEqual(origin["commits_since_last"], 2)
        self.assertEqual(origin["last"]["index"], 7)
        self.assertEqual(origin["share"], round(3 / 10, 6))
        self.assertEqual(report["runs"]["trailing_verification_run"], 0)

    def test_clustered_origin_burst_median_is_zero(self) -> None:
        # E5 shape: four of five returns arrive back to back (gaps 0, 0, 2, 0).
        report = gate.assess(make_commits([O, O, O, V, V, O, O]), 6)
        origin = report["origin"]
        self.assertEqual(origin["gap_list"], [0, 0, 2, 0])
        self.assertEqual(origin["gap_max"], 2)
        self.assertEqual(origin["gap_median"], 0.0)
        self.assertIsInstance(origin["gap_median"], float)

    def test_gap_median_is_float_for_odd_gap_count(self) -> None:
        report = gate.assess(make_commits([O, V, O, V, O, V, O, N]), 6)
        self.assertEqual(report["origin"]["gap_list"], [1, 1, 1])
        self.assertEqual(report["origin"]["gap_median"], 1.0)
        self.assertIsInstance(report["origin"]["gap_median"], float)

    def test_preregistration_commit_count(self) -> None:
        subjects = ["Preregister alpha tests", "Implement alpha court",
                    "Precommit falsifiers", "Preseal beta run", "Record gamma result", N]
        report = gate.assess(make_commits(subjects), 6)
        self.assertEqual(report["preregistration_commits"], 3)

    def test_threshold_boundary_validation(self) -> None:
        commits = make_commits([V])
        for bad in (True, "6", 6.0, None):
            with self.assertRaises(TypeError):
                gate.assess(commits, bad)  # type: ignore[arg-type]
        for bad in (0, -1, gate.MAX_THRESHOLD_K + 1):
            with self.assertRaises(ValueError):
                gate.assess(commits, bad)

    def test_empty_window_rejected(self) -> None:
        with self.assertRaises(ValueError):
            gate.assess([], 6)

    def test_no_score_key_in_report(self) -> None:
        report = gate.assess(make_commits([V, V]), 6)
        keys: list[str] = []
        collect_keys(report, keys)
        self.assertEqual([k for k in keys if "score" in k.lower()], [])


def collect_keys(value: object, keys: list[str]) -> None:
    """Collect every dict key inside a JSON-like value."""
    if isinstance(value, dict):
        for key, child in value.items():
            keys.append(str(key))
            collect_keys(child, keys)
    elif isinstance(value, list):
        for child in value:
            collect_keys(child, keys)


class ExpectationTests(unittest.TestCase):
    def setUp(self) -> None:
        # O, seven V, O, N -> origin gap 7, commits_since_last 1, max run 7.
        self.report = gate.assess(make_commits([O, V, V, V, V, V, V, V, O, N]), 6)

    def _one(self, check: str, value: object) -> dict:
        item = {"id": "X", "claim": "c", "check": check, "value": value}
        return gate.evaluate_expectations(self.report, [item])[0]

    def test_check_types_pass(self) -> None:
        self.assertTrue(self._one("status_eq", gate.DRIFT)["matched"])
        self.assertTrue(self._one("origin_share_lt", 0.25)["matched"])
        self.assertTrue(self._one("commits_since_last_origin_ge", 1)["matched"])
        self.assertTrue(self._one("gap_max_ge", 7)["matched"])
        self.assertTrue(self._one("gap_median_ge", 7)["matched"])
        self.assertTrue(self._one("preregistration_commits_ge", 0)["matched"])
        self.assertTrue(self._one("window_total_eq", 10)["matched"])

    def test_check_types_fail(self) -> None:
        self.assertFalse(self._one("status_eq", gate.CLEAR)["matched"])
        self.assertFalse(self._one("origin_share_lt", 0.2)["matched"])
        self.assertFalse(self._one("commits_since_last_origin_ge", 2)["matched"])
        self.assertFalse(self._one("gap_max_ge", 8)["matched"])
        self.assertFalse(self._one("gap_median_ge", 8)["matched"])
        self.assertFalse(self._one("window_total_eq", 9)["matched"])

    def test_none_observed_cannot_match(self) -> None:
        report = gate.assess(make_commits([V, V]), 6)
        item = {"id": "X", "claim": "c", "check": "gap_median_ge", "value": 1}
        result = gate.evaluate_expectations(report, [item])[0]
        self.assertIsNone(result["observed"])
        self.assertFalse(result["matched"])

    def test_unknown_check_rejected(self) -> None:
        item = {"id": "X", "claim": "c", "check": "weighted_score", "value": 1}
        with self.assertRaises(ValueError):
            gate.evaluate_expectations(self.report, [item])


class PreregConsistencyTests(unittest.TestCase):
    def setUp(self) -> None:
        self.prereg = gate.load_prereg(PREREG)

    def test_marker_lists_match_frozen_prereg(self) -> None:
        self.assertEqual(tuple(self.prereg["origin_return_markers"]),
                         gate.ORIGIN_RETURN_MARKERS)
        self.assertEqual(tuple(self.prereg["verification_markers"]),
                         gate.VERIFICATION_MARKERS)
        self.assertEqual(tuple(self.prereg["preregistration_markers"]),
                         gate.PREREGISTRATION_MARKERS)
        self.assertEqual(self.prereg["origin_return_open_regex"], gate.ORIGIN_RETURN_OPEN_REGEX)
        self.assertEqual(self.prereg["threshold_k"], gate.DEFAULT_THRESHOLD_K)

    def test_live_baseline_window_reproduces_prereg(self) -> None:
        commits = gate.read_git_log(REPO_ROOT, BASELINE_SHA)
        result = gate.run_verify(commits, PREREG)
        report = result["measurement"]
        self.assertEqual(report["window"]["commits"], 161)
        self.assertEqual(report["status"], gate.DRIFT)
        self.assertEqual(report["counts"], {"total": 161, "origin_return": 9,
                                            "verification_step": 119, "neutral": 33})
        self.assertEqual(report["runs"]["max_verification_run"], 28)
        self.assertEqual(report["runs"]["trailing_verification_run"], 0)
        self.assertEqual(report["origin"]["commits_since_last"], 31)
        self.assertEqual(report["origin"]["gap_max"], 65)
        self.assertEqual(report["origin"]["gap_median"], 2.0)
        self.assertEqual(report["preregistration_commits"], 22)
        matched = {r["id"] for r in result["verification"]["results"] if r["matched"]}
        failed = {r["id"] for r in result["verification"]["results"] if not r["matched"]}
        self.assertEqual(matched, {"E1", "E2", "E3", "E4", "E6", "E7"})
        self.assertEqual(failed, {"E5"})
        self.assertEqual(result["verification"]["status"], "MISMATCH")

    def test_prereg_and_receipt_frozen_after_e5_mismatch(self) -> None:
        # The precommit (55e8455) and the receipt (6ab8962) are frozen: the
        # preregistered falsifier records E5 as measured, not repaired post hoc.
        self.assertEqual(hashlib.sha256(PREREG.read_bytes()).hexdigest(), PREREG_SHA256)
        self.assertEqual(hashlib.sha256(RECEIPT.read_bytes()).hexdigest(), RECEIPT_SHA256)
        e5 = next(item for item in self.prereg["expectations"] if item["id"] == "E5")
        self.assertEqual(e5["check"], "gap_median_ge")
        self.assertEqual(e5["value"], 6)

    def test_live_measurement_matches_recorded_receipt(self) -> None:
        commits = gate.read_git_log(REPO_ROOT, BASELINE_SHA)
        result = gate.run_verify(commits, PREREG)
        receipt = json.loads(RECEIPT.read_text(encoding="utf-8"))
        self.assertEqual(result["measurement"], receipt["measurement"])
        self.assertEqual(result["verification"], receipt["verification"])
        failed = [r for r in result["verification"]["results"] if not r["matched"]]
        self.assertEqual(len(failed), 1)
        self.assertEqual(failed[0]["id"], "E5")
        self.assertEqual(failed[0]["observed"], 2.0)


class CliTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def _run(self, args: list[str]) -> subprocess.CompletedProcess[str]:
        return subprocess.run([sys.executable, str(HERE / "hvmq06_program_drift_gate.py"), *args],
                              capture_output=True, text=True, check=False)

    def test_measure_drift_json_exit_1(self) -> None:
        log = self.dir / "commits.tsv"
        log.write_text(make_log_text(make_commits([V, V, V, N])), encoding="utf-8")
        done = self._run(["measure", "--commits", str(log), "--threshold", "2", "--format", "json"])
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertEqual(json.loads(done.stdout)["status"], gate.DRIFT)

    def test_measure_clear_exit_0(self) -> None:
        log = self.dir / "commits.tsv"
        log.write_text(make_log_text(make_commits([N, N])), encoding="utf-8")
        done = self._run(["measure", "--commits", str(log), "--threshold", "2"])
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("status: CLEAR", done.stdout)

    def test_measure_usage_errors_exit_2(self) -> None:
        self.assertEqual(self._run(["measure", "--commits", str(self.dir / "missing.tsv")]).returncode, 2)
        log = self.dir / "commits.tsv"
        log.write_text(make_log_text(make_commits([V])), encoding="utf-8")
        self.assertEqual(self._run(["measure", "--commits", str(log), "--threshold", "0"]).returncode, 2)

    def _write_prereg(self, commits: list[dict[str, str]], value: int) -> Path:
        path = self.dir / "prereg.json"
        data = {"threshold_k": 2,
                "window": {"from_sha": commits[0]["sha"], "to_sha": commits[-1]["sha"],
                           "commits_declared": len(commits)},
                "expectations": [{"id": "E1", "claim": "at least value verification steps",
                                  "check": "preregistration_commits_ge", "value": value}]}
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def test_verify_match_exit_0(self) -> None:
        commits = make_commits(["Preregister alpha", V, V])
        log = self.dir / "commits.tsv"
        log.write_text(make_log_text(commits), encoding="utf-8")
        sick = self._run(["verify", "--commits", str(log),
                          "--prereg", str(self._write_prereg(commits, 1)), "--format", "json"])
        self.assertEqual(sick.returncode, 0, sick.stderr)
        self.assertEqual(json.loads(sick.stdout)["verification"]["status"], "MATCH")

    def test_verify_mismatch_exit_1(self) -> None:
        commits = make_commits([V, V, V])
        log = self.dir / "commits.tsv"
        log.write_text(make_log_text(commits), encoding="utf-8")
        done = self._run(["verify", "--commits", str(log),
                          "--prereg", str(self._write_prereg(commits, 1))])
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertIn("verify: MISMATCH", done.stdout)

    def test_live_repository_verify_exit_1(self) -> None:
        done = self._run(["verify", "--repo", str(REPO_ROOT), "--until", BASELINE_SHA,
                          "--prereg", str(PREREG)])
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertIn("[FAIL] E5", done.stdout)


if __name__ == "__main__":
    unittest.main()
