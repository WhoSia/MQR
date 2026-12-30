# MQR 5.8 — HV-MQ-06c Commit-Reference Erratum: `e073d6c` and `ecfe76d` Do Not Resolve

2026-12-31 · Erratum (metadata only). No measurement, receipt field or note sentence is altered.

## Finding (FACT)

- [`data/mqr_58_hvmq06c_section_file_latency_results_20261230.json`](../data/mqr_58_hvmq06c_section_file_latency_results_20261230.json) (added at commit `9b6272b`, lines 5–6) records `"prereg_commit": "e073d6c"` and `"tool_commit": "ecfe76d"`.
- [`research/mqr_58_hvmq06c_section_and_file_latency_20261230.md`](mqr_58_hvmq06c_section_and_file_latency_20261230.md) line 5 cites the same two hashes for the precommit and the gate.
- Neither short SHA resolves: `git cat-file -t e073d6c` → `Not a valid object name` (same for `ecfe76d`, in the local clone and for every ref fetched from `origin`), and the GitHub API answers HTTP 422 "No commit found for SHA" for both (`repos/WhoSia/MQR/commits/e073d6c`, `.../ecfe76d`).

## Correct references (FACT)

The HV-MQ-06c series pushed to `main` is:

| role | recorded (dangling) | pushed commit | blob identity with HEAD |
|---|---|---|---|
| prereg `data/mqr_58_hvmq06c_section_file_latency_plan_20261230.json` | `e073d6c` | **`840b968`** "Preregister HV-MQ-06c Section-Level Note Classes And File-First Latency Rule" | `a1035f8ec30caaf7dbf90d3c992fe1a4e2d54ce2` at both |
| gate `language/real/experiments/hvmq06c_section_file_latency_gate.py` and controls `test_hvmq06c_section_file_latency_gate.py` | `ecfe76d` | **`9199378`** "Add HV-MQ-06c Section And File-First Latency Gate" | gate `f862b535ce9fd86d0c991a33c02b8d2b73725c0e`, test `5140605bd604e56d7c27805964239285fba9b37a` at both |
| receipt and note | — | **`9b6272b`** "Record HV-MQ-06c Section And File-First Latency Results" | adds both files |

So the files the receipt names are byte-identical to the ones added at `840b968` (prereg) and `9199378` (gate + controls). [`test_hvmq06c_dsp074_frozen_verify.py`](../language/real/experiments/test_hvmq06c_dsp074_frozen_verify.py) asserts the blob equality, the three subjects and that the recorded hashes are absent.

## Likely cause (INFERENCE)

The receipt and note were written in the authoring clone, where the prereg and gate commits carried ids `e073d6c` / `ecfe76d`; the three patches were then replayed onto `main` with `git am` (DSP-074 apply), which rewrites commit ids to `840b968` → `9199378` → `9b6272b` (author times 12:32:47Z, 12:35:49Z, 12:42:41Z). The recorded hashes were not refreshed after the replay. The single-commit receipt of that round was not affected this way in any other HV-MQ-06 file: `mqr_58_hvmq06` and `06b` receipts carry no commit-hash fields.

## What is not changed

- The HV-MQ-06c receipt, its `verification` and `measurement` (MISMATCH 6/8; E1 and E4 FAIL) and the 06c note stay as recorded; this erratum only supplies the resolving commit ids. Cite `840b968`, `9199378`, `9b6272b` when pointing at these files.
