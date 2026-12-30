#!/usr/bin/env python3
"""HV-MQ-06c section-level note classes and file-first latency gate (MQR 5.8, 2026-12-30).

Deterministic, stdlib-only follow-up to HV-MQ-06b
(language/real/experiments/hvmq06b_body_latency_gate.py). The frozen HV-MQ-06
subject classifier and the HV-MQ-06b title/body split, commit reader and
latency statistics are imported unchanged. Two measurements are added over
the windows frozen in data/mqr_58_hvmq06c_section_file_latency_plan_20261230.json:

1. sections — split each research/mqr_58_*.md note body into an opening
   header and its '## ' sections, type each section (header, question,
   receipt, interpretation, other) by a frozen heading regex, and classify
   each section with the frozen classifier.
2. file_first — start from every added *_plan_*.json (whatever the commit
   subject) and pair it with the earliest later matching result/receipt JSON,
   in the 5.8 full window and over the whole first-parent history, by era.

Modes: measure | verify. Exit codes: 0 success (verify: all matched),
1 verify mismatch, 2 usage or input error. No weighted sum or scalar score.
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

TOOL = "hvmq06c_section_file_latency_gate"
VERSION = "1.0.0"

ORIGIN_RETURN, VERIFICATION_STEP, NEUTRAL = b.ORIGIN_RETURN, b.VERIFICATION_STEP, b.NEUTRAL
CLASSES = b.CLASSES
TYPES = ("header", "question", "receipt", "interpretation", "other")

# Frozen in the precommit (operationalization.sections.type_rule); order matters.
TYPE_RULES = (
    ("question", re.compile(r"\b(question|questions|boundary|surface|problem)\b", re.I)),
    ("receipt", re.compile(r"\b(result|results|measured|expectation|expectations|receipt|receipts|"
                           r"execution|reproduction|latency|classification|confirmation|simulation|"
                           r"custody|check)\b", re.I)),
    ("interpretation", re.compile(r"\b(reading|interpretation|differed|implication|implications|next|"
                                  r"limit|limits|scope|corrected|conclusion|priorities|survives|adds)\b",
                                  re.I)),
)
ERA_RE = re.compile(r"^(mqr_\d+)")


def section_type(heading: str) -> str:
    """Type of one '## ' heading by the frozen ordered regex list."""
    if not isinstance(heading, str):
        raise TypeError("heading must be a str")
    text = heading.lstrip("#").strip()
    for name, rx in TYPE_RULES:
        if rx.search(text):
            return name
    return "other"


def split_sections(text: str) -> list[dict[str, Any]]:
    """Split a note into typed sections: header (before first '## ') and each '## ' block."""
    _, _, title_idx = b.split_title_body(text)
    lines = text.splitlines()[title_idx + 1:]
    sections: list[dict[str, Any]] = []
    current: dict[str, Any] = {"type": "header", "heading": None, "lines": []}
    for line in lines:
        if line.startswith("## "):
            sections.append(current)
            current = {"type": section_type(line), "heading": line[3:].strip(), "lines": [line]}
        else:
            current["lines"].append(line)
    sections.append(current)
    out = []
    for s in sections:
        body = "\n".join(s["lines"])
        if s["type"] == "header" and not body.strip():
            continue
        out.append({"type": s["type"], "heading": s["heading"], "chars": len(body),
                    "class": gate.classify_subject(body) if body.strip() else NEUTRAL})
    return out


def _share(counts: dict[str, int], cls: str) -> float | None:
    total = sum(counts.values())
    return round(counts[cls] / total, 6) if total else None


def section_report(repo: Path, ref: str) -> dict[str, Any]:
    """Classify every section of every research/mqr_58_*.md note at `ref`."""
    paths = b.list_note_documents(repo, ref)
    by_type = {t: {c: 0 for c in CLASSES} for t in TYPES}
    all_sections: list[dict[str, Any]] = []
    notes = []
    for path in paths:
        secs = split_sections(b.show_text(repo, ref, path))
        comp = {c: 0 for c in CLASSES}
        for s in secs:
            by_type[s["type"]][s["class"]] += 1
            comp[s["class"]] += 1
            all_sections.append(s)
        notes.append({"path": path, "sections": len(secs), "class_counts": comp,
                      "types": [s["type"] for s in secs]})
    lengths = sorted(s["chars"] for s in all_sections)
    median_len = b.percentile([float(x) for x in lengths], 50) if lengths else None
    long_ = [s for s in all_sections if median_len is not None and s["chars"] > median_len]
    short = [s for s in all_sections if median_len is not None and s["chars"] <= median_len]
    total = {c: sum(by_type[t][c] for t in TYPES) for c in CLASSES}
    return {
        "head": ref, "documents": len(paths), "sections": len(all_sections),
        "class_counts": total, "neutral_share": _share(total, NEUTRAL),
        "by_type": {t: {"sections": sum(by_type[t].values()), "class_counts": by_type[t],
                        "origin_share": _share(by_type[t], ORIGIN_RETURN),
                        "verification_share": _share(by_type[t], VERIFICATION_STEP),
                        "neutral_share": _share(by_type[t], NEUTRAL)} for t in TYPES},
        "length_control": {
            "median_chars": median_len,
            "long_sections": len(long_),
            "long_neutral_share": round(sum(s["class"] == NEUTRAL for s in long_) / len(long_), 6) if long_ else None,
            "short_sections": len(short),
            "short_neutral_share": round(sum(s["class"] == NEUTRAL for s in short) / len(short), 6) if short else None,
        },
        "notes_without_level2_sections": sum(1 for n in notes if set(n["types"]) <= {"header"}),
        "notes": notes,
    }


def read_first_parent_log(repo: Path, until: str) -> list[dict[str, str]]:
    out = b._git(repo, "log", "--first-parent", "--reverse", "--format=%H%x09%aI%x09%s", until)
    return b.parse_commit_log_iso(out)


def era_of(basename: str) -> str:
    m = ERA_RE.match(basename.split("_plan_", 1)[0])
    return m.group(1) if m else "other"


def file_first_latency(repo: Path, window: list[dict[str, str]]) -> dict[str, Any]:
    """Pair every added *_plan_*.json with the earliest later matching result/receipt JSON."""
    added, statuses = b.collect_added(repo, window)
    pairs: list[dict[str, Any]] = []
    unresolved: list[dict[str, Any]] = []
    for i, commit in enumerate(window):
        for plan in b._plan_files(statuses.get(commit["sha"], [])):
            if added.get(plan) != i:
                continue
            directory, name = b._split_path(plan)
            token = name[:-5].split("_")[-1]
            exact = (directory + "/" if directory else "") + name.replace("_plan_", "_results_", 1)
            cands = []
            for path, j in added.items():
                if j <= i:
                    continue
                odir, oname = b._split_path(path)
                if odir != directory or not oname.endswith(".json") or token not in oname:
                    continue
                if "result" not in oname and "receipt" not in oname:
                    continue
                if b.lcp_length(name, oname) < b.RELAXED_PREFIX_MIN:
                    continue
                cands.append((j, 0 if path == exact else 1, path))
            era = era_of(name)
            if not cands:
                unresolved.append({"index": i, "sha": commit["sha"], "subject": commit["subject"],
                                   "plan_path": plan, "era": era})
                continue
            j, _, target = min(cands)
            pairs.append({
                "era": era, "plan_path": plan, "result_path": target,
                "plan_sha": commit["sha"], "plan_date": commit["date"], "plan_subject": commit["subject"],
                "plan_subject_kind": b.commit_subject_kind(commit["subject"]),
                "result_sha": window[j]["sha"], "result_subject": window[j]["subject"],
                "commit_gap": j - i, "elapsed_minutes": b._elapsed_minutes(commit, window[j]),
            })
    block = b._latency_block(pairs, unresolved, {"rule": "file_first"})
    eras = sorted({p["era"] for p in pairs} | {u["era"] for u in unresolved})
    block["by_era"] = {e: {"paired": sum(p["era"] == e for p in pairs),
                           "unresolved": sum(u["era"] == e for u in unresolved),
                           "elapsed_minutes": b.distribution([p["elapsed_minutes"] for p in pairs if p["era"] == e])}
                       for e in eras}
    block["plans_without_prereg_subject"] = sum(p["plan_subject_kind"] != "prereg" for p in pairs)
    return block


def build_report(repo: Path, prereg: dict[str, Any]) -> dict[str, Any]:
    w = prereg["windows"]
    log58 = b.read_commit_log(repo, w["full58"]["to_sha"])
    full58 = b.slice_window(log58, w["full58"]["from_sha"], w["full58"]["to_sha"])
    if len(full58) != w["full58"]["commits_declared"]:
        raise ValueError(f"full58 holds {len(full58)} commits, declared {w['full58']['commits_declared']}")
    history = read_first_parent_log(repo, w["history"]["to_sha"])
    return {
        "tool": TOOL, "version": VERSION, "mode": "measure",
        "sections": {"baseline": section_report(repo, prereg["baseline_head"]),
                     "current": section_report(repo, prereg["current_head"])},
        "file_first": {"full58": file_first_latency(repo, full58),
                       "history": dict(file_first_latency(repo, history), commits=len(history))},
    }


CHECKS = {
    "baseline_section_neutral_share_ge": lambda r: r["sections"]["baseline"]["neutral_share"],
    "header_origin_share_minus_receipt_origin_share_ge": lambda r: (
        None if None in (r["sections"]["baseline"]["by_type"]["header"]["origin_share"],
                         r["sections"]["baseline"]["by_type"]["receipt"]["origin_share"])
        else round(r["sections"]["baseline"]["by_type"]["header"]["origin_share"]
                   - r["sections"]["baseline"]["by_type"]["receipt"]["origin_share"], 6)),
    "receipt_verification_share_ge": lambda r: r["sections"]["baseline"]["by_type"]["receipt"]["verification_share"],
    "interpretation_origin_share_ge": lambda r: r["sections"]["baseline"]["by_type"]["interpretation"]["origin_share"],
    "full58_file_first_elapsed_max_minutes_lt": lambda r: r["file_first"]["full58"]["elapsed_minutes"]["max"],
    "history_file_first_unresolved_le": lambda r: r["file_first"]["history"]["unresolved"],
    "history_file_first_elapsed_median_minutes_le": lambda r: r["file_first"]["history"]["elapsed_minutes"]["median"],
    "history_mqr57_unresolved_le": lambda r: r["file_first"]["history"]["by_era"].get("mqr_57", {}).get("unresolved"),
}


def load_prereg(path: Path) -> dict[str, Any]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("windows"), dict):
        raise ValueError("prereg must be an object with windows")
    for key in ("full58", "history"):
        if key not in data["windows"]:
            raise ValueError(f"prereg.windows.{key} missing")
    for key in ("baseline_head", "current_head", "expectations"):
        if key not in data:
            raise ValueError(f"prereg.{key} missing")
    return data


def run_verify(repo: Path, prereg_path: Path) -> dict[str, Any]:
    prereg = load_prereg(prereg_path)
    report = build_report(repo, prereg)
    results = []
    for item in prereg["expectations"]:
        if item["check"] not in CHECKS:
            raise ValueError(f"unknown expectation check: {item['check']!r}")
        observed = CHECKS[item["check"]](report)
        results.append({"id": item["id"], "claim": item["claim"], "check": item["check"],
                        "expected": item["value"], "observed": observed,
                        "matched": b.matches(item["check"], observed, item["value"])})
    matched = sum(r["matched"] for r in results)
    return {"tool": TOOL, "version": VERSION, "mode": "verify", "prereg": str(prereg_path),
            "measurement": report,
            "verification": {"status": "MATCH" if matched == len(results) else "MISMATCH",
                             "matched": matched, "total": len(results), "results": results}}


def format_text(result: dict[str, Any]) -> str:
    report = result["measurement"] if result["mode"] == "verify" else result
    lines = [f"{TOOL} v{VERSION} · mode {result['mode']}"]
    for name in ("baseline", "current"):
        s = report["sections"][name]
        lines.append(f"sections {name} @{s['head'][:7]}: {s['documents']} notes, {s['sections']} sections, "
                     f"NEUTRAL share {s['neutral_share']}, notes without ## {s['notes_without_level2_sections']}")
        for t in TYPES:
            bt = s["by_type"][t]
            cc = bt["class_counts"]
            lines.append(f"  {t}: {bt['sections']} (O {cc[ORIGIN_RETURN]} / V {cc[VERIFICATION_STEP]} / N {cc[NEUTRAL]})")
        lc = s["length_control"]
        lines.append(f"  length control: median {lc['median_chars']} chars; NEUTRAL long {lc['long_neutral_share']} "
                     f"short {lc['short_neutral_share']}")
    for name in ("full58", "history"):
        f = report["file_first"][name]
        m = f["elapsed_minutes"]
        lines.append(f"file_first {name}: paired {f['paired']} unresolved {f['unresolved']} "
                     f"minutes median {m['median']} max {m['max']} gap median {f['commit_gap']['median']} "
                     f"plans without prereg subject {f['plans_without_prereg_subject']}")
        for era, e in f["by_era"].items():
            lines.append(f"  era {era}: paired {e['paired']} unresolved {e['unresolved']} "
                         f"median {e['elapsed_minutes']['median']} max {e['elapsed_minutes']['max']}")
    if result["mode"] == "verify":
        v = result["verification"]
        lines.append(f"verify: {v['status']} ({v['matched']}/{v['total']} expectations matched)")
        for item in v["results"]:
            lines.append(f"  [{'PASS' if item['matched'] else 'FAIL'}] {item['id']} {item['check']} "
                         f"expected={item['expected']} observed={item['observed']}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="hvmq06c_section_file_latency_gate.py",
                                     description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("measure", "verify"):
        cmd = sub.add_parser(name)
        cmd.add_argument("--repo", default=".")
        cmd.add_argument("--prereg", required=True)
        cmd.add_argument("--format", choices=("text", "json"), default="text")
    args = parser.parse_args(argv)
    try:
        if args.command == "measure":
            result, code = build_report(Path(args.repo), load_prereg(Path(args.prereg))), 0
        else:
            result = run_verify(Path(args.repo), Path(args.prereg))
            code = 0 if result["verification"]["status"] == "MATCH" else 1
    except (ValueError, TypeError, RuntimeError, OSError, KeyError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, ensure_ascii=False) if args.format == "json" else format_text(result))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
