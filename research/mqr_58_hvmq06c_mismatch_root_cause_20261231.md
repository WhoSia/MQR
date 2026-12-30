# MQR 5.8 — HV-MQ-06c Mismatch Root Cause: Classifier Vocabulary on Prose, Not Section Length

2026-12-31 · Diagnostic record (not a new preregistered test). AI-assisted work through the authorized WhoSia account; no historical authorship claim.

Base: main `018f12a`. Record explained: [`data/mqr_58_hvmq06c_section_file_latency_results_20261230.json`](../data/mqr_58_hvmq06c_section_file_latency_results_20261230.json) (commit `9b6272b`, verify exit code 1, MISMATCH 6/8). Diagnostic tool: [`language/real/experiments/hvmq06c_vocabulary_diagnosis.py`](../language/real/experiments/hvmq06c_vocabulary_diagnosis.py), controls: [`language/real/experiments/test_hvmq06c_vocabulary_diagnosis.py`](../language/real/experiments/test_hvmq06c_vocabulary_diagnosis.py), receipt: [`data/mqr_58_hvmq06c_vocabulary_diagnosis_20261231.json`](../data/mqr_58_hvmq06c_vocabulary_diagnosis_20261231.json). No frozen gate, prereg, marker list, receipt or note is edited; the frozen verify is pinned by [`test_hvmq06c_dsp074_frozen_verify.py`](../language/real/experiments/test_hvmq06c_dsp074_frozen_verify.py).

## What was recorded

`python3 language/real/experiments/hvmq06c_section_file_latency_gate.py verify --repo . --prereg data/mqr_58_hvmq06c_section_file_latency_plan_20261230.json` returned MISMATCH 6/8: E1 (baseline section NEUTRAL share 0.045455 < 0.25) and E4 (interpretation ORIGIN_RETURN share 0.0625 < 0.20) FAIL, the other six PASS. Re-running the frozen gate on the frozen prereg reproduces the stored `verification` and `measurement` field for field.

## Diagnosis tool and result

The tool re-classifies the same 31 baseline `research/mqr_58_*.md` notes (198 sections at `34cc90b`) with the frozen classifier and with two boundary-aware match rules over the same marker lists, same ORIGIN-first priority and same section splitter:

| rule | ORIGIN | VERIFICATION | NEUTRAL | NEUTRAL share | E1 (≥ 0.25) | interpretation ORIGIN share | E4 (≥ 0.20) |
|---|---:|---:|---:|---:|---|---:|---|
| frozen (raw substring, as frozen) | 8 | 181 | 9 | 0.045455 | FAIL | 0.0625 | FAIL |
| start_boundary `(?<![a-z0-9])` | 8 | 179 | 11 | 0.055556 | FAIL | 0.0625 | FAIL |
| whole_word `\b…\b` | 7 | 174 | 17 | 0.085859 | FAIL | 0.0625 | FAIL |

The other recorded gate values also hold under the boundary rules: header ORIGIN share − receipt ORIGIN share = 0.064516 − 0.000 = 0.064516 (E2 PASS); receipt VERIFICATION share 1.000 / 1.000 / 0.961538 (25 of 26; E3 PASS ≥ 0.60).

## Root cause 1 — the verification vocabulary is the prose's ordinary technical vocabulary

`VERIFICATION_MARKERS` holds 65 raw substring stems frozen on commit subjects (short imperative titles) in HV-MQ-06. On note prose a ~1,000-character measurement section nearly always contains one. Over the 198 sections the most frequent frozen hits are `exact` 72, `result` 57, `measure` 51, `check` 50, `finite` 49, `script` 47, ` test` 43, `measurement` 43, `calibration` 42, `proof` 33, `reproduc` 28, `bounded` 27 — 1,144 section-marker hits in total (one section can hit several markers). So 181 of 198 sections (91.4 %) read VERIFICATION_STEP. Splitting whole bodies into sections (HV-MQ-06c) does not lower that base rate: the E1 hypothesis that marker saturation is a length effect is refuted; the saturation is the vocabulary's domain.

## Root cause 2 — substring matching adds a bias, but not the failure

Because the stems are matched as raw substrings, a marker also fires inside another word. The largest gaps (section hits, frozen → start_boundary): `script` 47 → 6 (41 sections, almost all from `manuscript`), `resolved` 13 → 4, `prove` 18 → 12, `identifiab` 13 → 9, `finite` 49 → 45, `compute` 7 → 4, `bounded` 27 → 24. Total section hits fall only from 1,144 to about the value implied by V = 179 + ORIGIN overlap. Even after word-start or whole-word matching the NEUTRAL share reaches 5.6 % / 8.6 %, far below the 25 % E1 threshold, and the interpretation ORIGIN share stays 2/32 = 0.0625 under every rule. Boundary repair cannot rescue E1 or E4; the threshold is not close.

## Root cause 3 — the origin vocabulary is a founding-question phrase list the notes do not use

The 33 `ORIGIN_RETURN_MARKERS` are multi-word phrases tied to founding-question wording plus one regex `\bopen [a-z -]{0,20}5\.[4-8]\b`, which no section matches. Only seven phrases fire anywhere in the 198 sections: `alternative science` 3, `alternative-science` 2, `cross-level` 2, `founding question` 1 (header only), `meta-paradigm` 1, `architecture of possible` 1, `different sciences` 1 — eight sections across all types. Two of the 32 interpretation sections carry one (0.0625), one of them on `alternative-science`. A corpus that writes "founding question" once cannot show a 20 % origin-return share at that level; the HV-MQ-06 cost-structure reading (bounded residues return, the founding question stays open) is neither confirmed nor refuted by this measurement.

## Exact limitation

- This is a diagnostic, not a hypothesis test. It sets no threshold and cannot turn E1/E4 into PASS; changing the vocabulary, the matching rule or the threshold after the run would be a new operationalization and needs its own preregistered round. The prereg expectations remain FAIL as recorded.
- Scope: the 31 `research/mqr_58_*.md` notes at `34cc90b`, English prose, heading-typed sections, with the 06b/06c section splitter imported unchanged.
- What a follow-up (HV-MQ-06d candidate) would have to preregister: a vocabulary stated for note prose rather than commit subjects (for example a boundary-aware match and a separate origin lexicon for prose), with its own failure condition — not a post-hoc edit of HV-MQ-06c.

## Reproduce

```sh
python3 language/real/experiments/hvmq06c_vocabulary_diagnosis.py --format text
python3 language/real/experiments/hvmq06c_vocabulary_diagnosis.py --format json > data/mqr_58_hvmq06c_vocabulary_diagnosis_20261231.json
python3 -m unittest language/real/experiments/test_hvmq06c_vocabulary_diagnosis.py \
                        language/real/experiments/test_hvmq06c_dsp074_frozen_verify.py
```
