"""Tests for hvmq06c_section_file_latency_gate (HV-MQ-06c, 2026-12-30)."""
from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import hvmq06c_section_file_latency_gate as c  # noqa: E402


def _git(repo: Path, *args: str, env_date: str | None = None) -> str:
    env = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
           "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid",
           "PATH": "/usr/bin:/bin"}
    if env_date:
        env["GIT_AUTHOR_DATE"] = env_date
        env["GIT_COMMITTER_DATE"] = env_date
    return subprocess.run(["git", *args], cwd=repo, env=env, check=True,
                          capture_output=True, text=True).stdout


class SectionTypeTest(unittest.TestCase):
    def test_ordered_rules(self):
        self.assertEqual(c.section_type("## Question"), "question")
        self.assertEqual(c.section_type("## Results"), "receipt")
        self.assertEqual(c.section_type("## Reading"), "interpretation")
        self.assertEqual(c.section_type("## Notes"), "other")
        # question wins over receipt when both words appear
        self.assertEqual(c.section_type("## Question and results"), "question")
        # whole words only
        self.assertEqual(c.section_type("## Problematic"), "other")

    def test_rejects_non_str(self):
        with self.assertRaises(TypeError):
            c.section_type(None)  # type: ignore[arg-type]


class SplitSectionsTest(unittest.TestCase):
    def test_header_and_level2(self):
        text = "# Title\n\nIntro line.\n\n## Question\nWhy?\n### Deeper\nstill question\n## Results\nPASS\n"
        secs = c.split_sections(text)
        self.assertEqual([s["type"] for s in secs], ["header", "question", "receipt"])
        self.assertEqual(secs[1]["heading"], "Question")

    def test_empty_header_dropped(self):
        secs = c.split_sections("# T\n\n## Next\nmore\n")
        self.assertEqual([s["type"] for s in secs], ["interpretation"])

    def test_no_level2(self):
        secs = c.split_sections("# T\nonly body\n")
        self.assertEqual([s["type"] for s in secs], ["header"])


class EraTest(unittest.TestCase):
    def test_era(self):
        self.assertEqual(c.era_of("mqr_57_x_plan_20261101.json"), "mqr_57")
        self.assertEqual(c.era_of("mqr_58_hvmq06_plan_20261230.json"), "mqr_58")
        self.assertEqual(c.era_of("foo_plan_20261230.json"), "other")


class FileFirstTest(unittest.TestCase):
    def test_pairs_any_subject_and_exact_wins(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            _git(repo, "init", "-q")
            (repo / "data").mkdir()
            def commit(name: str, msg: str, date: str) -> None:
                (repo / "data" / name).write_text("{}\n")
                _git(repo, "add", ".")
                _git(repo, "commit", "-q", "-m", msg, env_date=date)
            commit("mqr_58_alpha_plan_20261230.json", "Add plan", "2026-12-30T10:00:00+09:00")
            (repo / "data" / "mqr_58_alpha_results_20261230.json").write_text("{}\n")
            (repo / "data" / "mqr_58_alpha_receipt_20261230.json").write_text("{}\n")
            _git(repo, "add", ".")
            _git(repo, "commit", "-q", "-m", "Record", env_date="2026-12-30T10:20:00+09:00")
            commit("mqr_57_beta_plan_20261101.json", "Something", "2026-12-30T11:00:00+09:00")
            window = c.read_first_parent_log(repo, "HEAD")
            block = c.file_first_latency(repo, window)
            self.assertEqual(block["paired"], 1)
            self.assertEqual(block["unresolved"], 1)
            pair = block["pairs"][0]
            self.assertTrue(pair["result_path"].endswith("_results_20261230.json"))
            self.assertEqual(pair["elapsed_minutes"], 20.0)
            self.assertEqual(block["by_era"]["mqr_57"]["unresolved"], 1)
            self.assertEqual(block["plans_without_prereg_subject"], 1)


class CliTest(unittest.TestCase):
    def test_bad_prereg_exit_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "p.json"
            p.write_text("[]")
            self.assertEqual(c.main(["verify", "--prereg", str(p)]), 2)


if __name__ == "__main__":
    unittest.main()
