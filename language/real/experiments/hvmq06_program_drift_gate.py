#!/usr/bin/env python3
"""HV-MQ-06 programme verification-drift gate (MQR 5.8, 2026-12-26).

Deterministic, stdlib-only diagnostic gate over MQR's own commit history. It
operationalizes the observable side of HV-MQ-06 ("why does a research
programme drift into verifiable sub-problems?"): each commit subject in a
declared window is classified as ORIGIN_RETURN, VERIFICATION_STEP or NEUTRAL
by the frozen marker lists, and the gate reports typed counts, the longest
consecutive verification run, inter-origin gaps and one categorical status.

Inputs
    Commits come from `git log --reverse --date=short --format=%H%x09%ad%x09%s`
    of the chosen repository, or from a pre-extracted TSV file (--commits).

Modes
    measure  report the diagnostic on a window (--since/--until/--threshold).
    verify   read a precommit JSON (window, threshold, expectations), run the
             measurement on its frozen window and compare every expectation.

Exit codes
    0  measure: status is WATCH or CLEAR. verify: every expectation matched.
    1  measure: status is VERIFICATION-DRIFT. verify: at least one mismatch.
    2  usage or input error.

No weighted sum or scalar score is computed; ORIGIN_RETURN is checked before
VERIFICATION_STEP, and NEUTRAL commits break a verification run.
"""
from __future__ import annotations

import argparse
import json
import re
import statistics
import subprocess
import sys
from datetime import date as _Date
from pathlib import Path
from typing import Any

TOOL = "hvmq06_program_drift_gate"
VERSION = "1.0.0"
DEFAULT_THRESHOLD_K = 6
MAX_THRESHOLD_K = 100
SHA_RE = re.compile(r"^[0-9a-f]{40}$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

ORIGIN_RETURN = "ORIGIN_RETURN"
VERIFICATION_STEP = "VERIFICATION_STEP"
NEUTRAL = "NEUTRAL"
DRIFT = "VERIFICATION-DRIFT"
WATCH = "WATCH"
CLEAR = "CLEAR"

# Frozen in data/mqr_58_hvmq06_program_drift_plan_20261226.json (commit 55e8455).
ORIGIN_RETURN_MARKERS = (
    "founding question", "founding ambition", "founding research portfolio",
    "founding agenda", "founding critique", "founder-question", "founder model",
    "founder concept-genesis", "intellectual essentials", "research intent",
    "user intents", "macro inquiry", "alternative science", "alternative-science",
    "open horizon", "open-horizon", "inquiry horizon", "architecture of possible",
    "paradigms of paradigms", "birth of sciences", "different sciences",
    "cross-level", "unity of laws", "anti-drift", "origin and drift",
    "research portfolio", "seven open scientific questions",
    "official origin constitution", "founding hwpx", "recover origin questions",
    "restore origin-facing", "restore mqr founding question", "meta-paradigm",
)
ORIGIN_RETURN_OPEN_REGEX = r"\bopen [a-z -]{0,20}5\.[4-8]\b"
_ORIGIN_OPEN_RE = re.compile(ORIGIN_RETURN_OPEN_REGEX)
VERIFICATION_MARKERS = (
    "preregister", "prerecord", "precommit", "preseal", "freeze", "frozen",
    "implement", "script", "numerical", "simulation", "simulate", "compute",
    "solver", "verify", " test", "tests", "testing", "receipt", "result", "exact",
    "counterexample", "witness", "tolerance", "check", "calibration", "calibrated",
    "identifiab", "identification", "bounded", "finite", "closure", "court",
    "retain", "derive", "prove", "proof", "correct", "kernel", "cumulant",
    "pulsar", "dataset", "benchmark", "probe", "sample", "reproduc", "replay",
    "estimator", "invariance", "invariant", "sensitivity", "residual", "interval",
    "bounds", "limit", "identify", "identified", "statistic", "measurement",
    "measure", "noise", "moment", "quadrature", "resolved", "reversal", "contrast",
)
PREREGISTRATION_MARKERS = ("preregister", "prerecord", "precommit", "preseal", "freeze")

LIMITS = (
    "subject-keyword classifier over commit subjects only; diffs and document bodies are not read",
    "same-session precommit of the markers, window and criteria, not a blind preregistration",
    "neutral commits break verification runs, so drift counts are conservative",
    "no weighted score is computed; status is one declared threshold rule",
)


def classify_subject(subject: str) -> str:
    """Return ORIGIN_RETURN, VERIFICATION_STEP or NEUTRAL for one commit subject.

    Precondition: subject is a non-empty str; postcondition: one of the three
    class constants. ORIGIN_RETURN takes priority over VERIFICATION_STEP.
    """
    if not isinstance(subject, str):
        raise TypeError("subject must be a str")
    padded = " " + subject.strip().lower()
    if not padded.strip() or not subject.strip():
        raise ValueError("subject must be non-empty")
    if any(m in padded for m in ORIGIN_RETURN_MARKERS) or _ORIGIN_OPEN_RE.search(padded):
        return ORIGIN_RETURN
    if any(m in padded for m in VERIFICATION_MARKERS):
        return VERIFICATION_STEP
    return NEUTRAL


def parse_commit_log(text: str) -> list[dict[str, str]]:
    """Parse `%H<TAB>%ad<TAB>%s` lines into ordered commit dicts.

    Precondition: text is a str in that format, one commit per non-empty line.
    Postcondition: each dict has sha (40 hex), date (YYYY-MM-DD) and subject;
    no duplicate sha. Malformed input raises ValueError.
    """
    if not isinstance(text, str):
        raise TypeError("commit log text must be a str")
    commits: list[dict[str, str]] = []
    seen: set[str] = set()
    for line_no, raw in enumerate(text.splitlines(), start=1):
        if not raw.strip():
            continue
        parts = raw.split("\t")
        if len(parts) != 3:
            raise ValueError(f"line {line_no}: expected 3 tab-separated fields")
        sha, date, subject = parts[0].strip(), parts[1].strip(), parts[2].strip()
        if not SHA_RE.match(sha):
            raise ValueError(f"line {line_no}: invalid sha {sha!r}")
        if not DATE_RE.match(date):
            raise ValueError(f"line {line_no}: invalid date {date!r}")
        try:
            _Date.fromisoformat(date)
        except ValueError as exc:
            raise ValueError(f"line {line_no}: impossible calendar date {date!r}") from exc
        if not subject:
            raise ValueError(f"line {line_no}: empty subject")
        if sha in seen:
            raise ValueError(f"line {line_no}: duplicate sha {sha[:12]}")
        seen.add(sha)
        commits.append({"sha": sha, "date": date, "subject": subject})
    return commits


def read_git_log(repo: Path, until: str = "HEAD") -> list[dict[str, str]]:
    """Read the chronological commit log up to `until` from a git repository.

    Precondition: repo is an existing directory containing a git checkout.
    Raises RuntimeError when git fails, ValueError when its output is malformed.
    """
    if not repo.is_dir():
        raise ValueError(f"repository path is not a directory: {repo}")
    cmd = ["git", "-C", str(repo), "log", "--reverse", "--date=short",
           "--format=%H%x09%ad%x09%s", until]
    done = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if done.returncode != 0:
        raise RuntimeError(f"git log failed ({done.returncode}): {done.stderr.strip()}")
    return parse_commit_log(done.stdout)


def slice_window(commits: list[dict[str, str]], from_sha: str | None,
                 to_sha: str | None) -> list[dict[str, str]]:
    """Slice commits to the inclusive [from_sha, to_sha] window by sha prefix.

    Postcondition: returns a non-empty chronological list; a missing or
    ambiguous prefix, or from after to, raises ValueError.
    """
    if not commits:
        raise ValueError("commit list is empty")

    def locate(prefix: str) -> int:
        hits = [i for i, c in enumerate(commits) if c["sha"].startswith(prefix)]
        if len(hits) != 1:
            raise ValueError(f"sha prefix {prefix!r} matched {len(hits)} commits")
        return hits[0]

    start = 0 if from_sha is None else locate(from_sha)
    end = len(commits) - 1 if to_sha is None else locate(to_sha)
    if start > end:
        raise ValueError("window start is after window end")
    return commits[start:end + 1]


def _threshold(threshold_k: Any) -> int:
    if isinstance(threshold_k, bool) or not isinstance(threshold_k, int):
        raise TypeError("threshold_k must be an int")
    if threshold_k < 1 or threshold_k > MAX_THRESHOLD_K:
        raise ValueError(f"threshold_k must be in 1..{MAX_THRESHOLD_K}")
    return threshold_k


def _max_run(classes: list[str]) -> tuple[int, int, int]:
    """Return (max_run, start_index, end_index) of consecutive VERIFICATION_STEP."""
    best, start, best_start, best_end = 0, -1, -1, -1
    for i, cls in enumerate(classes):
        if cls != VERIFICATION_STEP:
            start = -1
            continue
        if start < 0:
            start = i
        run = i - start + 1
        if run > best:
            best, best_start, best_end = run, start, i
    return best, best_start, best_end


def _trailing_run(classes: list[str]) -> int:
    length = 0
    for cls in reversed(classes):
        if cls != VERIFICATION_STEP:
            break
        length += 1
    return length


def _run_span(commits: list[dict[str, str]], start: int, end: int) -> dict[str, str] | None:
    """Return the sha/date span of a run, or None when the run is empty."""
    if end < 0:
        return None
    first, last = commits[start], commits[end]
    return {"from_sha": first["sha"], "to_sha": last["sha"],
            "from_date": first["date"], "to_date": last["date"]}


def _origin_block(commits: list[dict[str, str]], origin_idx: list[int]) -> dict[str, Any]:
    """Build the typed origin-return block: count, share, last, gaps, list."""
    total = len(commits)
    gaps = [b - a - 1 for a, b in zip(origin_idx, origin_idx[1:])]
    last_origin = None
    commits_since_last = total
    if origin_idx:
        tail = commits[origin_idx[-1]]
        last_origin = {"index": origin_idx[-1], "sha": tail["sha"],
                       "date": tail["date"], "subject": tail["subject"]}
        commits_since_last = total - 1 - origin_idx[-1]
    return {
        "count": len(origin_idx),
        "share": round(len(origin_idx) / total, 6),
        "last": last_origin,
        "commits_since_last": commits_since_last,
        "gap_list": gaps,
        "gap_max": max(gaps) if gaps else None,
        "gap_median": float(statistics.median(gaps)) if gaps else None,
        "commits": [{"index": i, "sha": commits[i]["sha"], "date": commits[i]["date"],
                     "subject": commits[i]["subject"]} for i in origin_idx],
    }


def _status(max_run: int, k: int) -> str:
    """Map the longest verification run to the categorical status."""
    if max_run >= k:
        return DRIFT
    if max_run > 0 and max_run == k - 1:
        return WATCH
    return CLEAR


def assess(commits: list[dict[str, str]], threshold_k: int = DEFAULT_THRESHOLD_K,
           label: str | None = None) -> dict[str, Any]:
    """Run the HV-MQ-06 drift diagnostic on a chronological commit window.

    Precondition: commits is a non-empty chronological list of parsed commits;
    threshold_k is an int in 1..MAX_THRESHOLD_K. Postcondition: returns the
    typed report with counts, run lengths, origin gaps and one status.
    """
    k = _threshold(threshold_k)
    if not commits:
        raise ValueError("cannot assess an empty commit window")
    classes = [classify_subject(c["subject"]) for c in commits]
    origin_idx = [i for i, cls in enumerate(classes) if cls == ORIGIN_RETURN]
    max_run, run_start, run_end = _max_run(classes)
    total = len(commits)
    origin_count = len(origin_idx)
    verification_count = classes.count(VERIFICATION_STEP)
    prereg_commits = sum(1 for c in commits
                         if any(m in c["subject"].lower() for m in PREREGISTRATION_MARKERS))
    return {
        "tool": TOOL,
        "version": VERSION,
        "mode": "measure",
        "window": {"label": label, "from_sha": commits[0]["sha"],
                   "to_sha": commits[-1]["sha"], "from_date": commits[0]["date"],
                   "to_date": commits[-1]["date"], "commits": total},
        "threshold_k": k,
        "counts": {"total": total, "origin_return": origin_count,
                   "verification_step": verification_count,
                   "neutral": total - origin_count - verification_count},
        "runs": {"max_verification_run": max_run,
                 "max_run_span": _run_span(commits, run_start, run_end),
                 "trailing_verification_run": _trailing_run(classes)},
        "origin": _origin_block(commits, origin_idx),
        "preregistration_commits": prereg_commits,
        "status": _status(max_run, k),
        "status_rule": f"max_verification_run >= {k} -> {DRIFT}; "
                       f"== {k - 1} (positive) -> {WATCH}; else {CLEAR}",
        "limits": list(LIMITS),
    }


def load_prereg(path: Path) -> dict[str, Any]:
    """Load and validate a precommit JSON for the drift gate.

    Postcondition: returns a dict with threshold_k (int), window (from_sha,
    to_sha, commits_declared, optional label) and a non-empty expectations list.
    """
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("prereg must be a JSON object")
    window = data.get("window")
    if not isinstance(window, dict):
        raise ValueError("prereg.window must be an object")
    for key in ("from_sha", "to_sha"):
        if not isinstance(window.get(key), str) or not window[key]:
            raise ValueError(f"prereg.window.{key} must be a non-empty string")
    if not isinstance(window.get("commits_declared"), int) or isinstance(window.get("commits_declared"), bool):
        raise ValueError("prereg.window.commits_declared must be an int")
    data["threshold_k"] = _threshold(data.get("threshold_k"))
    expectations = data.get("expectations")
    if not isinstance(expectations, list) or not expectations:
        raise ValueError("prereg.expectations must be a non-empty list")
    for item in expectations:
        if not isinstance(item, dict) or not {"id", "claim", "check", "value"} <= item.keys():
            raise ValueError("each expectation needs id, claim, check and value")
    return data


def _observed(report: dict[str, Any], check: str) -> Any:
    """Return the observed value for one expectation check type."""
    table = {
        "status_eq": lambda r: r["status"],
        "origin_share_lt": lambda r: r["origin"]["share"],
        "commits_since_last_origin_ge": lambda r: r["origin"]["commits_since_last"],
        "gap_max_ge": lambda r: r["origin"]["gap_max"],
        "gap_median_ge": lambda r: r["origin"]["gap_median"],
        "preregistration_commits_ge": lambda r: r["preregistration_commits"],
        "window_total_eq": lambda r: r["counts"]["total"],
    }
    if check not in table:
        raise ValueError(f"unknown expectation check: {check!r}")
    return table[check](report)


def _matches(check: str, observed: Any, expected: Any) -> bool:
    """Compare an observed value with the expected value for the check type."""
    if observed is None:
        return False
    if check in ("status_eq", "window_total_eq"):
        return observed == expected
    if check == "origin_share_lt":
        return observed < expected
    return observed >= expected


def evaluate_expectations(report: dict[str, Any],
                          expectations: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Compare a measurement report with every precommit expectation.

    Postcondition: one result dict per expectation with id, claim, check,
    expected, observed and matched. An unknown check raises ValueError.
    """
    results = []
    for item in expectations:
        check = item["check"]
        observed = _observed(report, check)
        results.append({"id": item["id"], "claim": item["claim"], "check": check,
                        "expected": item["value"], "observed": observed,
                        "matched": _matches(check, observed, item["value"])})
    return results


def run_measure(commits: list[dict[str, str]], threshold_k: int,
                from_sha: str | None = None, to_sha: str | None = None,
                label: str | None = None) -> dict[str, Any]:
    """Slice a window and return its measurement report."""
    window = slice_window(commits, from_sha, to_sha)
    return assess(window, threshold_k, label)


def run_verify(commits: list[dict[str, str]], prereg_path: Path) -> dict[str, Any]:
    """Measure the prereg's frozen window and compare all expectations."""
    prereg = load_prereg(prereg_path)
    window = prereg["window"]
    report = run_measure(commits, prereg["threshold_k"], window["from_sha"],
                         window["to_sha"], window.get("label"))
    results = evaluate_expectations(report, prereg["expectations"])
    matched = sum(1 for r in results if r["matched"])
    return {"tool": TOOL, "version": VERSION, "mode": "verify",
            "prereg": str(prereg_path), "measurement": report,
            "verification": {"status": "MATCH" if matched == len(results) else "MISMATCH",
                             "matched": matched, "total": len(results),
                             "results": results}}


def format_text(result: dict[str, Any]) -> str:
    """Render a measure or verify result as compact lines."""
    mode = result["mode"]
    report = result["measurement"] if mode == "verify" else result
    w, runs, origin = report["window"], report["runs"], report["origin"]
    counts = report["counts"]
    span = runs["max_run_span"]
    span_text = "none" if span is None else (
        f"{span['from_sha'][:7]}..{span['to_sha'][:7]}, {span['from_date']}..{span['to_date']}")
    last = origin["last"]
    last_text = "none" if last is None else f"{last['sha'][:7]} ({last['date']})"
    lines = [
        f"{TOOL} v{VERSION} · mode {mode}",
        f"window: {w['label'] or '-'} {w['from_sha'][:7]}..{w['to_sha'][:7]} "
        f"({w['from_date']}..{w['to_date']}, {w['commits']} commits) · threshold_k {report['threshold_k']}",
        f"status: {report['status']}",
        f"counts: total={counts['total']} origin_return={counts['origin_return']} "
        f"verification_step={counts['verification_step']} neutral={counts['neutral']} "
        f"origin_share={origin['share']}",
        f"runs: max_verification_run={runs['max_verification_run']} ({span_text}) "
        f"trailing_verification_run={runs['trailing_verification_run']}",
        f"origin: last={last_text} commits_since_last={origin['commits_since_last']} "
        f"gap_max={origin['gap_max']} gap_median={origin['gap_median']}",
        f"preregistration_commits: {report['preregistration_commits']}",
    ]
    if mode == "verify":
        v = result["verification"]
        lines.append(f"verify: {v['status']} ({v['matched']}/{v['total']} expectations matched)")
        for item in v["results"]:
            mark = "PASS" if item["matched"] else "FAIL"
            lines.append(f"  [{mark}] {item['id']} {item['check']} expected={item['expected']} "
                         f"observed={item['observed']}")
    return "\n".join(lines)


def _load_commits(args: argparse.Namespace) -> list[dict[str, str]]:
    if args.commits:
        return parse_commit_log(Path(args.commits).read_text(encoding="utf-8"))
    return read_git_log(Path(args.repo), getattr(args, "until", "HEAD"))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="hvmq06_program_drift_gate.py", description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    measure = sub.add_parser("measure", help="run the drift diagnostic on a window")
    measure.add_argument("--repo", default=".")
    measure.add_argument("--commits", help="pre-extracted sha<TAB>date<TAB>subject file")
    measure.add_argument("--until", default="HEAD")
    measure.add_argument("--since", help="window start sha prefix (inclusive)")
    measure.add_argument("--to", dest="to_sha", help="window end sha prefix (inclusive)")
    measure.add_argument("--threshold", type=int, default=DEFAULT_THRESHOLD_K)
    measure.add_argument("--label", default=None)
    measure.add_argument("--format", choices=("text", "json"), default="text")

    verify = sub.add_parser("verify", help="compare the measurement with a precommit")
    verify.add_argument("--repo", default=".")
    verify.add_argument("--commits", help="pre-extracted sha<TAB>date<TAB>subject file")
    verify.add_argument("--until", default="HEAD")
    verify.add_argument("--prereg", required=True)
    verify.add_argument("--format", choices=("text", "json"), default="text")
    return parser


def main(argv: list[str] | None = None) -> int:
    """CLI entry point; returns the process exit code (0/1/2)."""
    args = build_parser().parse_args(argv)
    try:
        if args.command == "measure":
            commits = _load_commits(args)
            result = run_measure(commits, args.threshold, args.since, args.to_sha, args.label)
            code = 1 if result["status"] == DRIFT else 0
        else:
            commits = _load_commits(args)
            result = run_verify(commits, Path(args.prereg))
            code = 0 if result["verification"]["status"] == "MATCH" else 1
    except (ValueError, TypeError, RuntimeError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.format == "json":
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(format_text(result))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
