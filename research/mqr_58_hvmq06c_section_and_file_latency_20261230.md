# MQR 5.8 — HV-MQ-06c: Section-Level Note Classes and the File-First Latency Rule

2026-12-30 · Research continuation, OPEN. AI-assisted research through the authorized WhoSia account; no historical authorship claim.

Base: main `c30ba412`. Precommit: [`data/mqr_58_hvmq06c_section_file_latency_plan_20261230.json`](../data/mqr_58_hvmq06c_section_file_latency_plan_20261230.json) (commit `e073d6c`), gate: [`language/real/experiments/hvmq06c_section_file_latency_gate.py`](../language/real/experiments/hvmq06c_section_file_latency_gate.py) (commit `ecfe76d`), controls: [`language/real/experiments/test_hvmq06c_section_file_latency_gate.py`](../language/real/experiments/test_hvmq06c_section_file_latency_gate.py) (8 tests), receipt: [`data/mqr_58_hvmq06c_section_file_latency_results_20261230.json`](../data/mqr_58_hvmq06c_section_file_latency_results_20261230.json). The HV-MQ-06 subject classifier and the HV-MQ-06b title/body split, commit reader and latency statistics are imported unchanged; no 06 or 06b file was edited.

## Question and measurement surface

HV-MQ-06b left two readings open ([note](mqr_58_hvmq06b_body_and_latency_20261229.md)): whole-note bodies were almost all VERIFICATION_STEP (marker saturation), and the 41.9 h maximum of its marker latency looked like a pairing artifact. This round measures both one level down.

1. **Sections.** Each of the 31 baseline notes at `34cc90b` is split into an opening header and its `## ` sections (198 sections). Each section is typed by a frozen ordered heading regex (question, receipt, interpretation, other; the header is always header) and classified with the frozen classifier.
2. **File-first latency.** Every commit that adds a `*_plan_*.json` file, whatever its subject, is paired with the earliest later commit that adds a matching result or receipt JSON in the same directory (same date token, common prefix at least 12 characters). Two windows: the 06b full window (169 commits) and the whole first-parent history to `c30ba412`.

## Preregistered expectations and measured result

Command (exit code 1, recorded as-is): `python3 language/real/experiments/hvmq06c_section_file_latency_gate.py verify --repo . --prereg data/mqr_58_hvmq06c_section_file_latency_plan_20261230.json` → MISMATCH, 6/8.

| ID | Precommit expectation | Measured | Result |
|---|---|---|---|
| E1 | baseline section NEUTRAL share ≥ 0.25 | 0.045 (9/198) | FAIL |
| E2 | header ORIGIN share − receipt ORIGIN share ≥ 0 | 0.065 − 0.000 = 0.065 | PASS |
| E3 | receipt VERIFICATION share ≥ 0.60 | 1.000 (26/26) | PASS |
| E4 | interpretation ORIGIN share ≥ 0.20 | 0.063 (2/32) | FAIL |
| E5 | full58 file-first max elapsed < 1440 min | 6.95 min | PASS |
| E6 | history unresolved plans ≤ 4 | 2 | PASS |
| E7 | history median elapsed ≤ 30 min | 0.68 min | PASS |
| E8 | mqr_57 unresolved ≤ 0 | 0 (4/4 paired) | PASS |

## Section classes at baseline `34cc90b`

| Type | Sections | ORIGIN | VERIFICATION | NEUTRAL |
|---|---:|---:|---:|---:|
| header | 31 | 2 | 22 | 7 |
| question | 12 | 0 | 12 | 0 |
| receipt | 26 | 0 | 26 | 0 |
| interpretation | 32 | 2 | 30 | 0 |
| other | 97 | 4 | 91 | 2 |
| all | 198 | 8 | 181 | 9 |

Length control: median section 1069 characters; NEUTRAL share 0.0 above the median and 0.091 at or below it. At the current head `c30ba41` (34 notes, 228 sections, no expectation) the NEUTRAL share is 0.039 and the pattern is the same.

## Latency under the file-first rule

| Window | Plans | Paired | Unresolved | Median min | Max min | Median commit gap |
|---|---:|---:|---:|---:|---:|---:|
| full58 | 27 | 25 | 2 | 0.60 | 6.95 | 2 |
| history | 32 | 30 | 2 | 0.68 | 6.95 | 2 |

By era in history: mqr_57 4/4 paired (median 0.98 min, max 1.68 min), mqr_58 26/28 paired (median 0.63, max 6.95). Seven paired plans in history sit under commit subjects without a preregistration word, which the 06b marker rule could not see. The two unresolved plans are `research/data/mqr_58_wigner_ellipse_access_plan_20261207.json` and `data/mqr_58_disciplinary_genesis_history_plan_20261207.json`; neither has a later result or receipt JSON that meets the frozen name rule.

## Reading

- **Saturation is not a length effect (E1 FAIL).** Splitting notes into sections does not free a NEUTRAL layer: 181 of 198 sections still carry a verification marker, and the long sections are all marked. The HV-MQ-06b saturation reading survives at section level; the classifier vocabulary is spread through every section type, not only through long notes.
- **Origin vocabulary does not return in interpretation sections (E4 FAIL).** Origin words appear in 8 sections out of 198, slightly more often in headers than in receipts (E2), but interpretation sections reach back to the founding question in 2 of 32. The cost-structure reading of HV-MQ-06 (bounded residues come back, the founding question stays open) is not contradicted by this round.
- **The 41.9 h maximum was a pairing artifact (E5 PASS).** When plans are paired by file rather than by subject marker, every paired plan in the 5.8 window returns its result within 7 minutes, and the same holds across the whole history. The 06b E6 maximum came from a marker pair that crossed rounds.

## Limits

- Commit and document text only. The classifier measures where markers sit, not effort, cost or the quality of the research.
- Elapsed minutes are author timestamps; a plan and its result written in one sitting and committed minutes apart reads as near-zero latency whatever the work behind it.
- The two unresolved plans are reported, not repaired; a later receipt under another name would be a naming question, not part of this measurement.
- The history window follows first-parent order (`git log --first-parent --reverse`); the repository has one merge (`8de4b36`) and no plan file was added on its side branch.

## Next

1. If the saturation question stays open, the next measurement is the classifier vocabulary itself (which marker words fire per section), not a finer split.
2. Add a result or receipt JSON naming rule for the two 2026-12-07 plans in a separate, preregistered round, or leave them listed as unresolved.
