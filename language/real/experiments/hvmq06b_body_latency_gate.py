#!/usr/bin/env python3
"""HV-MQ-06b note-body classification and verification-latency gate (MQR 5.8, 2026-12-29).

Deterministic, stdlib-only follow-up to the HV-MQ-06 programme drift gate
(language/real/experiments/hvmq06_program_drift_gate.py). It reuses that
gate's frozen subject keyword classifier unchanged and adds two measurements
over the windows frozen in a precommit JSON:

1. note_body — classifies the H1 titles and the bodies of research/mqr_58_*.md
   notes (and the research markdown documents touched by window commits) with
   the frozen classifier, and reports the confusion matrix, agreement count
   and every mismatch with the first triggering source line quoted.
2. latency — measures commits and elapsed time from each preregistration
   commit to its paired result commit, by subject markers (primary) and by
   data-file name (strict and relaxed sensitivity rules).

Modes
    measure  report the measurement for the windows frozen in the prereg JSON
    verify   compare the measurement with the prereg expectations (PASS/FAIL)

Exit codes
    0  success (verify: every expectation matched)
    1  verify: at least one mismatch
    2  usage or input error

No weighted sum or scalar score is computed.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import hvmq06_program_drift_gate as gate  # noqa: E402

TOOL = "hvmq06b_body_latency_gate"
VERSION = "1.0.0"

ORIGIN_RETURN = gate.ORIGIN_RETURN
VERIFICATION_STEP = gate.VERIFICATION_STEP
NEUTRAL = gate.NEUTRAL
CLASSES = (ORIGIN_RETURN, VERIFICATION_STEP, NEUTRAL)

# Frozen in data/mqr_58_hvmq06b_body_latency_plan_20261229.json.
PREREG_SUBJECT_REGEX = r"\b(preregister|preregistered|preregistration|prerecord|prerecorded)\b"
RESULT_SUBJECT_REGEX = r"\b(record|records|recorded|result|results|receipt|receipts)\b"
PREREG_SUBJECT_RE = re.compile(PREREG_SUBJECT_REGEX, re.IGNORECASE)
RESULT_SUBJECT_RE = re.compile(RESULT_SUBJECT_REGEX, re.IGNORECASE)
OPEN_RE = re.compile(gate.ORIGIN_RETURN_OPEN_REGEX)

SHA_RE = re.compile(r"^[0-9a-f]{40}$")
DOC_PREFIX = "research/mqr_58_"
DOC_SUFFIX = ".md"
RESEARCH_PREFIX = "research/"
MD_SUFFIX = ".md"
RELAXED_PREFIX_MIN = 12


def _git(repo: Path, *args: str) -> str:
    """Run one git command in `repo` and return stdout; raise on failure."""
    done = subprocess.run(["git", "-C", str(repo), *args], capture_output=True,
                          text=True, check=False)
    if done.returncode != 0:
        raise RuntimeError(f"git {' '.join(args[:3])} failed ({done.returncode}): "
                           f"{done.stderr.strip()}")
    return done.stdout


def parse_commit_log_iso(text: str) -> list[dict[str, str]]:
    """Parse `%H<TAB>%aI<TAB>%s` lines into chronological commit dicts.

    Postcondition: each dict has sha (40 hex), timestamp (ISO-8601 with
    offset), date (YYYY-MM-DD) and subject; no duplicate sha.
    """
    if not isinstance(text, str):
        raise TypeError("commit log text must be a str")
    commits: list[dict[str, str]] = []
    seen: set[str] = set()
    for line_no, raw in enumerate(text.splitlines(), start=1):
        if not raw.strip():
            continue
        parts = raw.split("\t", 2)
        if len(parts) != 3:
            raise ValueError(f"line {line_no}: expected 3 tab-separated fields")
        sha, stamp, subject = parts[0].strip(), parts[1].strip(), parts[2].strip()
        if not SHA_RE.match(sha):
            raise ValueError(f"line {line_no}: invalid sha {sha!r}")
        try:
            moment = datetime.fromisoformat(stamp)
        except ValueError as exc:
            raise ValueError(f"line {line_no}: invalid timestamp {stamp!r}") from exc
        if moment.tzinfo is None:
            raise ValueError(f"line {line_no}: timestamp has no timezone {stamp!r}")
        if not subject:
            raise ValueError(f"line {line_no}: empty subject")
        if sha in seen:
            raise ValueError(f"line {line_no}: duplicate sha {sha[:12]}")
        seen.add(sha)
        commits.append({"sha": sha, "timestamp": stamp, "date": stamp[:10],
                        "subject": subject})
    return commits


def read_commit_log(repo: Path, until: str = "HEAD") -> list[dict[str, str]]:
    """Read the chronological commit log up to `until` with author ISO times."""
    if not repo.is_dir():
        raise ValueError(f"repository path is not a directory: {repo}")
    out = _git(repo, "log", "--reverse", "--format=%H%x09%aI%x09%s", until)
    return parse_commit_log_iso(out)


def locate(commits: list[dict[str, str]], prefix: str) -> int:
    """Return the unique index whose sha starts with `prefix`."""
    hits = [i for i, c in enumerate(commits) if c["sha"].startswith(prefix)]
    if len(hits) != 1:
        raise ValueError(f"sha prefix {prefix!r} matched {len(hits)} commits")
    return hits[0]


def slice_window(commits: list[dict[str, str]], start_prefix: str,
                 end_prefix: str, start_exclusive: bool = False) -> list[dict[str, str]]:
    """Slice the inclusive [start, end] window by sha prefix.

    With start_exclusive=True the start commit itself is excluded (an
    extension window that begins after the baseline head).
    """
    if not commits:
        raise ValueError("commit list is empty")
    start = locate(commits, start_prefix) + (1 if start_exclusive else 0)
    end = locate(commits, end_prefix)
    if start > end:
        raise ValueError("window start is after window end")
    return commits[start:end + 1]


def split_title_body(text: str) -> tuple[str, str, int]:
    """Split a markdown note into (H1 title, body, 0-based title line index).

    The title is the first non-empty line with leading '#' and whitespace
    stripped; the body is every line after the title line.
    """
    if not isinstance(text, str):
        raise TypeError("document text must be a str")
    lines = text.splitlines()
    title_idx = next((i for i, line in enumerate(lines) if line.strip()), None)
    if title_idx is None:
        raise ValueError("document has no non-empty line")
    title = lines[title_idx].strip().lstrip("#").strip()
    if not title:
        raise ValueError("document title is empty after stripping '#'")
    body = "\n".join(lines[title_idx + 1:])
    if not body.strip():
        raise ValueError("document body is empty")
    return title, body, title_idx


def classify_document(text: str) -> tuple[str, str]:
    """Return (title_class, body_class) for one markdown note."""
    title, body, _ = split_title_body(text)
    return gate.classify_subject(title), gate.classify_subject(body)


def first_trigger_line(text: str, title_idx: int, cls: str) -> dict[str, Any] | None:
    """Return the first body line (1-based file line) carrying a marker of `cls`.

    Uses the same substring tests as the frozen classifier on a space-padded
    lowercased line. Returns None for NEUTRAL or when no line matches.
    """
    if cls not in (ORIGIN_RETURN, VERIFICATION_STEP):
        return None
    lines = text.splitlines()
    for k in range(title_idx + 1, len(lines)):
        line = lines[k].strip()
        if not line:
            continue
        padded = " " + line.lower()
        if cls == ORIGIN_RETURN:
            hit = (any(m in padded for m in gate.ORIGIN_RETURN_MARKERS)
                   or OPEN_RE.search(padded) is not None)
        else:
            hit = any(m in padded for m in gate.VERIFICATION_MARKERS)
        if hit:
            return {"line": k + 1, "quote": line[:200]}
    return None


def new_confusion() -> dict[str, dict[str, int]]:
    return {row: {col: 0 for col in CLASSES} for row in CLASSES}


def confusion_block(conf: dict[str, dict[str, int]]) -> dict[str, Any]:
    """Summarise a 3x3 confusion matrix: counts, agreement and rate."""
    total = sum(conf[row][col] for row in CLASSES for col in CLASSES)
    agreement = sum(conf[c][c] for c in CLASSES)
    return {
        "confusion": conf,
        "row_totals": {row: sum(conf[row].values()) for row in CLASSES},
        "column_totals": {col: sum(conf[row][col] for row in CLASSES) for col in CLASSES},
        "agreement": agreement,
        "total": total,
        "agreement_rate": round(agreement / total, 6) if total else None,
    }


def list_note_documents(repo: Path, ref: str) -> list[str]:
    """List research/mqr_58_*.md top-level note paths present at `ref`."""
    out = _git(repo, "ls-tree", "--name-only", ref, "research/")
    paths = []
    for raw in out.splitlines():
        path = raw.strip()
        if not path.startswith(DOC_PREFIX) or not path.endswith(DOC_SUFFIX):
            continue
        if path.count("/") != 1:
            continue
        paths.append(path)
    return sorted(paths)


def show_text(repo: Path, ref: str, path: str) -> str:
    """Return the text content of `path` at `ref`."""
    return _git(repo, "show", f"{ref}:{path}")


def doc_body_report(repo: Path, ref: str) -> dict[str, Any]:
    """Classify H1 title and body of every research/mqr_58_*.md note at `ref`."""
    paths = list_note_documents(repo, ref)
    conf = new_confusion()
    mismatches: list[dict[str, Any]] = []
    for path in paths:
        text = show_text(repo, ref, path)
        title, body, title_idx = split_title_body(text)
        title_class = gate.classify_subject(title)
        body_class = gate.classify_subject(body)
        conf[title_class][body_class] += 1
        if title_class != body_class:
            trigger = first_trigger_line(text, title_idx, body_class)
            mismatches.append({
                "path": path,
                "title": title,
                "title_class": title_class,
                "body_class": body_class,
                "trigger_line": trigger["line"] if trigger else None,
                "trigger_quote": trigger["quote"] if trigger else None,
            })
    block = confusion_block(conf)
    return {"head": ref, "documents": len(paths),
            "title_class_counts": block["row_totals"],
            "body_class_counts": block["column_totals"],
            "confusion": block["confusion"],
            "agreement": block["agreement"],
            "agreement_rate": block["agreement_rate"],
            "mismatches": mismatches}


def git_name_status(repo: Path, sha: str) -> list[tuple[str, str]]:
    """Return (status, path) entries of one commit (no rename detection)."""
    out = _git(repo, "show", "--name-status", "--no-renames", "--format=", sha)
    entries: list[tuple[str, str]] = []
    for line in out.splitlines():
        if not line.strip():
            continue
        parts = line.split("\t")
        if len(parts) != 2:
            continue
        entries.append((parts[0].strip(), parts[1].strip()))
    return entries


def commit_touched_report(repo: Path, window: list[dict[str, str]]) -> dict[str, Any]:
    """Compare commit subject class with the body class of every research/*.md
    document the commit added or modified (status A or M)."""
    conf = new_confusion()
    mismatches: list[dict[str, Any]] = []
    pairs = 0
    commits_touching = 0
    for i, commit in enumerate(window):
        entries = git_name_status(repo, commit["sha"])
        touched = [path for status, path in entries
                   if status[:1] in ("A", "M")
                   and path.startswith(RESEARCH_PREFIX) and path.endswith(MD_SUFFIX)]
        if touched:
            commits_touching += 1
        for path in touched:
            text = show_text(repo, commit["sha"], path)
            _, body, title_idx = split_title_body(text)
            subject_class = gate.classify_subject(commit["subject"])
            body_class = gate.classify_subject(body)
            conf[subject_class][body_class] += 1
            pairs += 1
            if subject_class != body_class:
                trigger = first_trigger_line(text, title_idx, body_class)
                mismatches.append({
                    "index": i,
                    "sha": commit["sha"],
                    "subject": commit["subject"],
                    "path": path,
                    "subject_class": subject_class,
                    "body_class": body_class,
                    "trigger_line": trigger["line"] if trigger else None,
                    "trigger_quote": trigger["quote"] if trigger else None,
                })
    block = confusion_block(conf)
    return {"pairs": pairs, "commits_touching": commits_touching,
            "subject_class_counts": block["row_totals"],
            "body_class_counts": block["column_totals"],
            "confusion": block["confusion"],
            "agreement": block["agreement"],
            "agreement_rate": block["agreement_rate"],
            "mismatches": mismatches}


def commit_subject_kind(subject: str) -> str:
    """Return 'result', 'prereg' or 'other' for one commit subject.

    A result-word subject is a result commit even if it also mentions
    'preregistered'; 'prerecord' is not a result match because the word
    boundary fails inside the word.
    """
    if not isinstance(subject, str):
        raise TypeError("subject must be a str")
    if RESULT_SUBJECT_RE.search(subject):
        return "result"
    if PREREG_SUBJECT_RE.search(subject):
        return "prereg"
    return "other"


def percentile(values: list[float], p: float) -> float:
    """Linear-interpolated percentile (numpy 'linear' method) of values."""
    if not values:
        raise ValueError("percentile of empty list")
    xs = sorted(values)
    if len(xs) == 1:
        return float(xs[0])
    k = (len(xs) - 1) * p / 100.0
    lo, hi = math.floor(k), math.ceil(k)
    if lo == hi:
        return float(xs[lo])
    return xs[lo] + (xs[hi] - xs[lo]) * (k - lo)


def distribution(values: list[float]) -> dict[str, Any]:
    """Return count/min/q1/median/q3/max for a list of numbers."""
    if not values:
        return {"count": 0, "min": None, "q1": None, "median": None,
                "q3": None, "max": None}
    return {"count": len(values), "min": float(min(values)),
            "q1": float(percentile(values, 25)),
            "median": float(percentile(values, 50)),
            "q3": float(percentile(values, 75)),
            "max": float(max(values))}


def _elapsed_minutes(earlier: dict[str, str], later: dict[str, str]) -> float:
    delta = datetime.fromisoformat(later["timestamp"]) - datetime.fromisoformat(earlier["timestamp"])
    return round(delta.total_seconds() / 60.0, 4)


def _latency_block(pairs: list[dict[str, Any]], unresolved: list[dict[str, Any]],
                   extra: dict[str, Any] | None = None) -> dict[str, Any]:
    gaps = [p["commit_gap"] for p in pairs]
    minutes = [p["elapsed_minutes"] for p in pairs]
    block: dict[str, Any] = {}
    if extra:
        block.update(extra)
    block.update({
        "paired": len(pairs),
        "unresolved": len(unresolved),
        "commit_gap": distribution(gaps),
        "elapsed_minutes": distribution(minutes),
        "elapsed_hours": distribution([m / 60.0 for m in minutes]),
        "elapsed_days": distribution([m / 1440.0 for m in minutes]),
        "pairs": pairs,
        "unresolved_items": unresolved,
    })
    return block


def measure_marker_latency(window: list[dict[str, str]]) -> dict[str, Any]:
    """Primary latency rule: prereg subject -> first later result-word subject."""
    prereg_idx = [i for i, c in enumerate(window)
                  if commit_subject_kind(c["subject"]) == "prereg"]
    result_idx = [i for i, c in enumerate(window)
                  if commit_subject_kind(c["subject"]) == "result"]
    pairs: list[dict[str, Any]] = []
    unresolved: list[dict[str, Any]] = []
    for i in prereg_idx:
        j = next((idx for idx in result_idx if idx > i), None)
        if j is None:
            unresolved.append({"index": i, "sha": window[i]["sha"],
                               "subject": window[i]["subject"]})
            continue
        pairs.append({
            "prereg_index": i, "prereg_sha": window[i]["sha"],
            "prereg_date": window[i]["date"], "prereg_subject": window[i]["subject"],
            "result_index": j, "result_sha": window[j]["sha"],
            "result_date": window[j]["date"], "result_subject": window[j]["subject"],
            "commit_gap": j - i,
            "elapsed_minutes": _elapsed_minutes(window[i], window[j]),
        })
    return _latency_block(pairs, unresolved,
                          {"rule": "marker", "prereg_commits": len(prereg_idx),
                           "result_commits": len(result_idx)})


def lcp_length(a: str, b: str) -> int:
    """Length of the longest common prefix of two strings."""
    n = 0
    for x, y in zip(a, b):
        if x != y:
            break
        n += 1
    return n


def collect_added(repo: Path, window: list[dict[str, str]]
                  ) -> tuple[dict[str, int], dict[str, list[tuple[str, str]]]]:
    """Map each added path to its first added window index, and cache statuses."""
    added: dict[str, int] = {}
    statuses: dict[str, list[tuple[str, str]]] = {}
    for i, commit in enumerate(window):
        entries = git_name_status(repo, commit["sha"])
        statuses[commit["sha"]] = entries
        for status, path in entries:
            if status == "A" and path not in added:
                added[path] = i
    return added, statuses


def _split_path(path: str) -> tuple[str, str]:
    if "/" in path:
        directory, name = path.rsplit("/", 1)
        return directory, name
    return "", path


def _plan_files(entries: list[tuple[str, str]]) -> list[str]:
    return [path for status, path in entries
            if status == "A" and path.endswith(".json")
            and "_plan_" in _split_path(path)[1]]


def measure_file_latency(window: list[dict[str, str]], added: dict[str, int],
                         statuses: dict[str, list[tuple[str, str]]],
                         relaxed: bool = False) -> dict[str, Any]:
    """Sensitivity latency rule: plan data file -> matching results data file."""
    pairs: list[dict[str, Any]] = []
    unresolved: list[dict[str, Any]] = []
    for i, commit in enumerate(window):
        if commit_subject_kind(commit["subject"]) != "prereg":
            continue
        plans = _plan_files(statuses.get(commit["sha"], []))
        if len(plans) != 1:
            unresolved.append({"index": i, "sha": commit["sha"],
                               "subject": commit["subject"],
                               "reason": f"expected one added _plan_ JSON, found {len(plans)}"})
            continue
        plan = plans[0]
        directory, name = _split_path(plan)
        target = None
        j = None
        if not relaxed:
            exact = (directory + "/" if directory else "") + name.replace("_plan_", "_results_", 1)
            if exact in added and added[exact] > i:
                target = exact
                j = added[exact]
        else:
            date_token = name[:-5].split("_")[-1] if name.endswith(".json") else ""
            candidates: list[tuple[int, str]] = []
            for path, added_index in added.items():
                if added_index <= i:
                    continue
                other_dir, other_name = _split_path(path)
                if other_dir != directory or not other_name.endswith(".json"):
                    continue
                if date_token not in other_name:
                    continue
                if "result" not in other_name and "receipt" not in other_name:
                    continue
                if lcp_length(name, other_name) < RELAXED_PREFIX_MIN:
                    continue
                candidates.append((added_index, path))
            if candidates:
                j, target = min(candidates)
        if target is None or j is None:
            unresolved.append({"index": i, "sha": commit["sha"],
                               "subject": commit["subject"], "plan_path": plan})
            continue
        pairs.append({
            "prereg_index": i, "prereg_sha": commit["sha"],
            "prereg_date": commit["date"], "prereg_subject": commit["subject"],
            "plan_path": plan,
            "result_index": j, "result_sha": window[j]["sha"],
            "result_date": window[j]["date"], "result_subject": window[j]["subject"],
            "result_path": target,
            "commit_gap": j - i,
            "elapsed_minutes": _elapsed_minutes(commit, window[j]),
        })
    return _latency_block(pairs, unresolved,
                          {"rule": "file_relaxed" if relaxed else "file_strict"})


def build_report(repo: Path, prereg: dict[str, Any]) -> dict[str, Any]:
    """Build the full measurement report for the windows frozen in `prereg`."""
    windows = prereg["windows"]
    k = prereg["threshold_k"]
    commits = read_commit_log(repo, windows["full"]["to_sha"])
    base = slice_window(commits, windows["baseline"]["from_sha"],
                        windows["baseline"]["to_sha"])
    ext = slice_window(commits, windows["extension"]["after_sha"],
                       windows["extension"]["to_sha"],
                       start_exclusive=windows["extension"].get("from_exclusive", True))
    full = slice_window(commits, windows["full"]["from_sha"], windows["full"]["to_sha"])
    window_reports = {
        "baseline": gate.assess(base, k, windows["baseline"].get("label")),
        "extension": gate.assess(ext, k, windows["extension"].get("label")),
        "full": gate.assess(full, k, windows["full"].get("label")),
    }
    note_body = {
        "baseline": doc_body_report(repo, base[-1]["sha"]),
        "extension": doc_body_report(repo, ext[-1]["sha"]),
    }
    latency: dict[str, Any] = {}
    for name, window in (("baseline", base), ("full", full)):
        added, statuses = collect_added(repo, window)
        latency[name] = {
            "marker_rule": measure_marker_latency(window),
            "file_rule_strict": measure_file_latency(window, added, statuses, relaxed=False),
            "file_rule_relaxed": measure_file_latency(window, added, statuses, relaxed=True),
        }
    return {
        "tool": TOOL,
        "version": VERSION,
        "mode": "measure",
        "windows": window_reports,
        "note_body": note_body,
        "commit_touched": {"baseline": commit_touched_report(repo, base)},
        "latency": latency,
    }


def load_prereg(path: Path) -> dict[str, Any]:
    """Load and minimally validate a precommit JSON."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("prereg must be a JSON object")
    windows = data.get("windows")
    if not isinstance(windows, dict):
        raise ValueError("prereg.windows must be an object")
    for key in ("baseline", "extension", "full"):
        if not isinstance(windows.get(key), dict):
            raise ValueError(f"prereg.windows.{key} must be an object")
    for key in ("baseline", "full"):
        for field in ("from_sha", "to_sha"):
            if not isinstance(windows[key].get(field), str) or not windows[key][field]:
                raise ValueError(f"prereg.windows.{key}.{field} must be a non-empty string")
    for field in ("after_sha", "to_sha"):
        if not isinstance(windows["extension"].get(field), str) or not windows["extension"][field]:
            raise ValueError(f"prereg.windows.extension.{field} must be a non-empty string")
    k = data.get("threshold_k")
    if isinstance(k, bool) or not isinstance(k, int) or not 1 <= k <= gate.MAX_THRESHOLD_K:
        raise ValueError("prereg.threshold_k must be an int in 1..MAX_THRESHOLD_K")
    expectations = data.get("expectations")
    if not isinstance(expectations, list) or not expectations:
        raise ValueError("prereg.expectations must be a non-empty list")
    for item in expectations:
        if not isinstance(item, dict) or not {"id", "claim", "check", "value"} <= item.keys():
            raise ValueError("each expectation needs id, claim, check and value")
    return data


def _full_window_state(report: dict[str, Any]) -> dict[str, Any]:
    win = report["windows"]["full"]
    return {"commits": win["counts"]["total"], "status": win["status"]}


def _extension_window_state(report: dict[str, Any]) -> dict[str, Any]:
    win = report["windows"]["extension"]
    return {"commits": win["counts"]["total"], "status": win["status"]}


CHECKS = {
    "full_window_state": _full_window_state,
    "extension_window_state": _extension_window_state,
    "baseline_body_verification_share_ge": lambda r: (
        r["note_body"]["baseline"]["body_class_counts"][VERIFICATION_STEP]
        / r["note_body"]["baseline"]["documents"]),
    "baseline_title_body_agreement_ge": lambda r: (
        r["note_body"]["baseline"]["agreement"]
        / r["note_body"]["baseline"]["documents"]),
    "full_marker_commit_gap_median_le": lambda r: (
        r["latency"]["full"]["marker_rule"]["commit_gap"]["median"]),
    "full_marker_elapsed_max_minutes_lt": lambda r: (
        r["latency"]["full"]["marker_rule"]["elapsed_minutes"]["max"]),
}


def matches(check: str, observed: Any, expected: Any) -> bool:
    """Compare an observed value with an expectation value for one check type."""
    if observed is None:
        return False
    if check.endswith("_ge"):
        return observed >= expected
    if check.endswith("_le"):
        return observed <= expected
    if check.endswith("_lt"):
        return observed < expected
    return observed == expected


def evaluate_expectations(report: dict[str, Any],
                          expectations: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Compare a measurement report with every precommit expectation."""
    results = []
    for item in expectations:
        check = item["check"]
        if check not in CHECKS:
            raise ValueError(f"unknown expectation check: {check!r}")
        observed = CHECKS[check](report)
        results.append({"id": item["id"], "claim": item["claim"], "check": check,
                        "expected": item["value"], "observed": observed,
                        "matched": matches(check, observed, item["value"])})
    return results


def run_verify(repo: Path, prereg_path: Path) -> dict[str, Any]:
    """Build the measurement for the prereg windows and compare expectations."""
    prereg = load_prereg(prereg_path)
    report = build_report(repo, prereg)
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
    win = report["windows"]
    lines = [f"{TOOL} v{VERSION} · mode {mode}"]
    for name in ("baseline", "extension", "full"):
        w = win[name]
        lines.append(f"window {name}: {w['window']['from_sha'][:7]}..{w['window']['to_sha'][:7]} "
                     f"({w['window']['commits']} commits) status {w['status']} "
                     f"V={w['counts']['verification_step']} O={w['counts']['origin_return']} "
                     f"N={w['counts']['neutral']} max_run={w['runs']['max_verification_run']}")
    nb = report["note_body"]["baseline"]
    lines.append(f"note body baseline: {nb['documents']} docs agreement "
                 f"{nb['agreement']}/{nb['documents']} = {nb['agreement_rate']} "
                 f"body VERIFICATION_STEP {nb['body_class_counts'][VERIFICATION_STEP]}/{nb['documents']} "
                 f"mismatches {len(nb['mismatches'])}")
    ct = report["commit_touched"]["baseline"]
    lines.append(f"commit-touched baseline: {ct['pairs']} pairs agreement "
                 f"{ct['agreement']}/{ct['pairs']} = {ct['agreement_rate']} "
                 f"mismatches {len(ct['mismatches'])}")
    for name in ("baseline", "full"):
        for rule in ("marker_rule", "file_rule_strict", "file_rule_relaxed"):
            r = report["latency"][name][rule]
            g, m = r["commit_gap"], r["elapsed_minutes"]
            lines.append(f"latency {name}/{rule}: paired {r['paired']} unresolved {r['unresolved']} "
                         f"gap median {g['median']} (IQR {g['q1']}..{g['q3']}, max {g['max']}) "
                         f"minutes median {m['median']} (IQR {m['q1']}..{m['q3']}, max {m['max']})")
    if mode == "verify":
        v = result["verification"]
        lines.append(f"verify: {v['status']} ({v['matched']}/{v['total']} expectations matched)")
        for item in v["results"]:
            mark = "PASS" if item["matched"] else "FAIL"
            lines.append(f"  [{mark}] {item['id']} {item['check']} expected={item['expected']} "
                         f"observed={item['observed']}")
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="hvmq06b_body_latency_gate.py",
                                     description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("measure", "verify"):
        cmd = sub.add_parser(name, help=f"{name} the HV-MQ-06b measurements")
        cmd.add_argument("--repo", default=".")
        cmd.add_argument("--prereg", required=True)
        cmd.add_argument("--format", choices=("text", "json"), default="text")
    return parser


def main(argv: list[str] | None = None) -> int:
    """CLI entry point; returns the process exit code (0/1/2)."""
    args = build_parser().parse_args(argv)
    prereg_path = Path(args.prereg)
    try:
        if args.command == "measure":
            report = build_report(Path(args.repo), load_prereg(prereg_path))
            result = report
            code = 0
        else:
            result = run_verify(Path(args.repo), prereg_path)
            code = 0 if result["verification"]["status"] == "MATCH" else 1
    except (ValueError, TypeError, RuntimeError, OSError, KeyError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.format == "json":
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(format_text(result))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
