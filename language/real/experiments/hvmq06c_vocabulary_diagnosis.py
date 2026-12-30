#!/usr/bin/env python3
"""HV-MQ-06c vocabulary diagnosis: why the frozen classifier saturates on note sections.

Diagnostic only — not a preregistered test: no new expectation or pass/fail threshold is
set here and no frozen file is touched. The HV-MQ-06c gate
(`hvmq06c_section_file_latency_gate.py`) returned MISMATCH 6/8 on its own prereg
(`data/mqr_58_hvmq06c_section_file_latency_plan_20261230.json`): E1 baseline section
NEUTRAL share 0.045455 < 0.25 and E4 interpretation ORIGIN_RETURN share 0.0625 < 0.20,
recorded as-is in `data/mqr_58_hvmq06c_section_file_latency_results_20261230.json`.

This tool measures the vocabulary behind those two numbers. On the 31 baseline notes
(198 sections) at the prereg `baseline_head` it counts which frozen marker strings fire
in each section, and re-classifies every section under two boundary-aware match rules
that keep the frozen vocabulary, classifier priority (ORIGIN_RETURN first) and section
split unchanged:

  frozen          `hvmq06_program_drift_gate.classify_subject` exactly as frozen
                  (raw substring match on a space-padded lowercase text)
  start_boundary  each marker must start at a word start `(?<![a-z0-9])`; prefix stems
                  such as `reproduc` still match `reproduction`
  whole_word      each marker is wrapped in `\\b...\\b` (prefix stems stop matching)

Modes: report (default) prints the JSON diagnosis; `--format text` prints a summary.
Exit code 0 unless the input cannot be read.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import hvmq06_program_drift_gate as gate  # noqa: E402
import hvmq06b_body_latency_gate as b  # noqa: E402
import hvmq06c_section_file_latency_gate as c  # noqa: E402

TOOL = "hvmq06c_vocabulary_diagnosis"
VERSION = "1.0.0"
RULES = ("frozen", "start_boundary", "whole_word")
TYPES = c.TYPES
CLASSES = (gate.ORIGIN_RETURN, gate.VERIFICATION_STEP, gate.NEUTRAL)
OPEN_RE = re.compile(gate.ORIGIN_RETURN_OPEN_REGEX)


def _rule_regex(marker: str, rule: str) -> re.Pattern[str]:
    body = re.escape(marker.strip())
    if rule == "start_boundary":
        return re.compile(r"(?<![a-z0-9])" + body)
    if rule == "whole_word":
        return re.compile(r"\b" + body + r"\b")
    raise ValueError(f"no regex rule for {rule!r}")


_VER_RX = {rule: [_rule_regex(m, rule) for m in gate.VERIFICATION_MARKERS]
           for rule in ("start_boundary", "whole_word")}
_ORI_RX = {rule: [_rule_regex(m, rule) for m in gate.ORIGIN_RETURN_MARKERS]
           for rule in ("start_boundary", "whole_word")}
_VER_BY_MARKER = {rule: {m: _rule_regex(m, rule) for m in gate.VERIFICATION_MARKERS}
                  for rule in ("start_boundary", "whole_word")}
_ORI_BY_MARKER = {rule: {m: _rule_regex(m, rule) for m in gate.ORIGIN_RETURN_MARKERS}
                  for rule in ("start_boundary", "whole_word")}


def classify_with_rule(text: str, rule: str) -> str:
    """Classify one section text under a matching rule; `frozen` calls the frozen classifier."""
    if not isinstance(text, str):
        raise TypeError("text must be a str")
    if rule == "frozen":
        return gate.classify_subject(text)
    if rule not in ("start_boundary", "whole_word"):
        raise ValueError(f"unknown rule: {rule!r}")
    padded = " " + text.strip().lower()
    if any(rx.search(padded) for rx in _ORI_RX[rule]) or OPEN_RE.search(padded) is not None:
        return gate.ORIGIN_RETURN
    if any(rx.search(padded) for rx in _VER_RX[rule]):
        return gate.VERIFICATION_STEP
    return gate.NEUTRAL


def section_texts(text: str) -> list[tuple[str, str]]:
    """Typed section bodies of one note, mirroring `hvmq06c.split_sections` exactly.

    Returns (type, body) pairs; the header is dropped when blank, as in the frozen split.
    """
    _, _, title_idx = b.split_title_body(text)
    lines = text.splitlines()[title_idx + 1:]
    out: list[tuple[str, str]] = []
    cur_type, cur_lines = "header", []
    for line in lines:
        if line.startswith("## "):
            out.append((cur_type, "\n".join(cur_lines)))
            cur_type, cur_lines = c.section_type(line), [line]
        else:
            cur_lines.append(line)
    out.append((cur_type, "\n".join(cur_lines)))
    return [(t, body) for t, body in out if not (t == "header" and not body.strip())]


def _share(count: int, total: int) -> float | None:
    return round(count / total, 6) if total else None


def build_report(repo: Path, prereg_path: Path) -> dict[str, Any]:
    prereg = json.loads(Path(prereg_path).read_text(encoding="utf-8"))
    ref = prereg["baseline_head"]
    paths = b.list_note_documents(repo, ref)
    counts = {rule: {cls: 0 for cls in CLASSES} for rule in RULES}
    by_type = {rule: {t: {cls: 0 for cls in CLASSES} for t in TYPES} for rule in RULES}
    ver_table = {m: {"frozen": 0, "start_boundary": 0, "whole_word": 0} for m in gate.VERIFICATION_MARKERS}
    ori_table = {m: {"frozen": 0, "start_boundary": 0, "whole_word": 0,
                     "types": {t: 0 for t in TYPES}} for m in gate.ORIGIN_RETURN_MARKERS}
    open_regex_hits = 0
    total_sections = 0
    for path in paths:
        for stype, body in section_texts(b.show_text(repo, ref, path)):
            total_sections += 1
            low = body.strip().lower()
            padded = " " + low
            for rule in RULES:
                cls = classify_with_rule(body, rule)
                counts[rule][cls] += 1
                by_type[rule][stype][cls] += 1
            for m in gate.VERIFICATION_MARKERS:
                ver_table[m]["frozen"] += int(m in padded)
                for rule in ("start_boundary", "whole_word"):
                    ver_table[m][rule] += int(_VER_BY_MARKER[rule][m].search(padded) is not None)
            for m in gate.ORIGIN_RETURN_MARKERS:
                if m in padded:
                    ori_table[m]["frozen"] += 1
                    ori_table[m]["types"][stype] += 1
                for rule in ("start_boundary", "whole_word"):
                    ori_table[m][rule] += int(_ORI_BY_MARKER[rule][m].search(padded) is not None)
            if OPEN_RE.search(padded) is not None:
                open_regex_hits += 1
    for m in gate.VERIFICATION_MARKERS:
        ver_table[m]["substring_only"] = ver_table[m]["frozen"] - ver_table[m]["start_boundary"]
    rules_block = {}
    for rule in RULES:
        interp = by_type[rule]["interpretation"]
        interp_total = sum(interp.values())
        receipt = by_type[rule]["receipt"]
        receipt_total = sum(receipt.values())
        header = by_type[rule]["header"]
        header_total = sum(header.values())
        rules_block[rule] = {
            "classes": counts[rule],
            "neutral_share": _share(counts[rule][gate.NEUTRAL], total_sections),
            "header_origin_share": _share(header[gate.ORIGIN_RETURN], header_total),
            "receipt_origin_share": _share(receipt[gate.ORIGIN_RETURN], receipt_total),
            "receipt_verification_share": _share(receipt[gate.VERIFICATION_STEP], receipt_total),
            "interpretation_origin_share": _share(interp[gate.ORIGIN_RETURN], interp_total),
            "interpretation_sections": interp_total,
            "by_type": by_type[rule],
        }
    e1 = next((e for e in prereg["expectations"] if e["id"] == "E1"), None)
    e4 = next((e for e in prereg["expectations"] if e["id"] == "E4"), None)
    for rule in RULES:
        nb, no = rules_block[rule]["neutral_share"], rules_block[rule]["interpretation_origin_share"]
        rules_block[rule]["meets_E1"] = None if e1 is None or nb is None else nb >= e1["value"]
        rules_block[rule]["meets_E4"] = None if e4 is None or no is None else no >= e4["value"]
    return {
        "tool": TOOL,
        "version": VERSION,
        "mode": "diagnostic",
        "ref": ref,
        "documents": len(paths),
        "sections": total_sections,
        "vocabulary": {
            "origin_markers": len(gate.ORIGIN_RETURN_MARKERS),
            "verification_markers": len(gate.VERIFICATION_MARKERS),
            "origin_open_regex": gate.ORIGIN_RETURN_OPEN_REGEX,
            "origin_open_regex_sections": open_regex_hits,
        },
        "prereg_thresholds": {
            "E1_neutral_share_ge": None if e1 is None else e1["value"],
            "E4_interpretation_origin_share_ge": None if e4 is None else e4["value"],
        },
        "rules": rules_block,
        "verification_marker_sections": ver_table,
        "origin_marker_sections": ori_table,
        "note": "diagnostic only; the frozen classifier, vocabulary, prereg and receipt are unchanged",
    }


def format_text(report: dict[str, Any]) -> str:
    lines = [f"{TOOL} v{VERSION} · {report['documents']} notes, {report['sections']} sections at {report['ref'][:7]}",
             f"vocabulary: {report['vocabulary']['origin_markers']} origin markers, "
             f"{report['vocabulary']['verification_markers']} verification markers; "
             f"open-regex sections {report['vocabulary']['origin_open_regex_sections']}"]
    for rule in RULES:
        r = report["rules"][rule]
        cl = r["classes"]
        lines.append(f"rule {rule}: O {cl[gate.ORIGIN_RETURN]} V {cl[gate.VERIFICATION_STEP]} "
                     f"N {cl[gate.NEUTRAL]} · neutral_share {r['neutral_share']} (E1 {r['meets_E1']}) · "
                     f"interpretation_origin_share {r['interpretation_origin_share']} (E4 {r['meets_E4']}) · "
                     f"receipt_verification_share {r['receipt_verification_share']}")
    top = sorted(report["verification_marker_sections"].items(),
                 key=lambda kv: (-kv[1]["substring_only"], -kv[1]["frozen"]))[:10]
    lines.append("largest frozen-vs-start_boundary gaps (substring-only section hits):")
    for marker, row in top:
        lines.append(f"  {marker!r}: frozen {row['frozen']} start_boundary {row['start_boundary']} "
                     f"whole_word {row['whole_word']} substring_only {row['substring_only']}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="hvmq06c_vocabulary_diagnosis.py",
                                     description=__doc__.splitlines()[0])
    parser.add_argument("--repo", default=".")
    parser.add_argument("--prereg", default="data/mqr_58_hvmq06c_section_file_latency_plan_20261230.json")
    parser.add_argument("--format", choices=("text", "json"), default="json")
    args = parser.parse_args(argv)
    try:
        report = build_report(Path(args.repo), Path(args.prereg))
    except (ValueError, TypeError, RuntimeError, OSError, KeyError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(format_text(report) if args.format == "text" else json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
