# MQR 5.8 — HV-MQ-06b: Note-Body Classification Beside Commit Subjects and Verification Latency

2026-12-29 · Research continuation, OPEN. AI-assisted research through the authorized WhoSia account; no historical authorship claim.

Base: main `10086e53`. Precommit: [`data/mqr_58_hvmq06b_body_latency_plan_20261229.json`](../data/mqr_58_hvmq06b_body_latency_plan_20261229.json) (commit `0898e3d`), gate: [`language/real/experiments/hvmq06b_body_latency_gate.py`](../language/real/experiments/hvmq06b_body_latency_gate.py), controls: [`language/real/experiments/test_hvmq06b_body_latency_gate.py`](../language/real/experiments/test_hvmq06b_body_latency_gate.py) (30 tests), receipt: [`data/mqr_58_hvmq06b_body_latency_results_20261229.json`](../data/mqr_58_hvmq06b_body_latency_results_20261229.json) (commit `a26fbf9`). The frozen subject classifier of the HV-MQ-06 drift gate ([`hvmq06_program_drift_gate.py`](../language/real/experiments/hvmq06_program_drift_gate.py), 38 tests) is imported unchanged.

## Question and measurement surface

The 2026-12-26 HV-MQ-06 gate classified commit subjects in the 5.8 window at baseline `34cc90b` and returned VERIFICATION-DRIFT (longest verification run 28, origin returns 9/161, E5 mismatch; [note](mqr_58_hvmq06_program_drift_gate_20261226.md)). Its two top next directions are measured here:

1. **Note-body classification.** If the subject classifier is read as a description of the research that was done, the `research/mqr_58_*.md` note bodies and the research documents touched by window commits should carry the same class as the one-line title or subject they sit under. Two corpora are used: every `research/mqr_58_*.md` note present at the window head (title = H1 heading, body = everything after it), and every (commit, `research/**/*.md`) pair where a baseline commit adds or modifies a markdown document.
2. **Verification latency.** The HV-MQ-06 cost-structure reading predicts that a bounded sub-problem returns a residue quickly while the founding question stays open. Latency is measured from each preregistration commit (`preregister`/`prerecord`) to its paired result commit (`record`/`results`/`receipt`), in commits and in elapsed author time; two data-file pairing rules (`*_plan_*` → `*_results_*`, strict and relaxed) are the registered sensitivity check for the subject-marker pairing.

The frozen windows are extended from the baseline head `34cc90b` to the current head `10086e53` (8 new commits): both the extended full window and the extension alone are reported.

## Frozen windows

| Window | Range | Commits | V / O / N | Max V run | Status |
|---|---|---:|---|---:|---|
| baseline | `0d3e883..34cc90b` (11-29..12-26) | 161 | 119 / 9 / 33 | 28 | VERIFICATION-DRIFT |
| extension | `34cc90b..10086e53` (12-27..12-28, 8 commits after baseline) | 8 | 3 / 1 / 4 | 1 | CLEAR |
| full | `0d3e883..10086e53` | 169 | 122 / 10 / 37 | 28 | VERIFICATION-DRIFT |

The extension is the HV-MQ-06 round itself (`55e8455` prereg, `d6ed7f3` gate script, `a936e2f` controls, `6ab8962` receipt, `64f421f` note, `6b08632` test, `a4ecb78` docs, `10086e5` docs). It breaks the verification runs (max run 1) and ends with one ORIGIN_RETURN (`10086e5`, "anti-drift" marker in the H33 docs rule), so the full-window origin gaps gain a trailing 38-commit gap and `commits_since_last_origin` falls from 31 to 0. The full-window status is still carried by the baseline run of 28 (VERIFICATION-DRIFT). The gate's own `preregistration_commits` count is 22 baseline / 24 full; the latency rule below uses the narrower `preregister`/`prerecord` subject regex frozen in the precommit and finds 21 baseline / 22 full.

## Preregistered expectations and measured result

| ID | Precommit expectation | Measured | Result |
|---|---|---|---|
| E1 | full window holds 169 commits and status VERIFICATION-DRIFT | 169, VERIFICATION-DRIFT (max run 28) | PASS |
| E2 | extension holds 8 commits and status CLEAR | 8, CLEAR (max run 1) | PASS |
| E3 | baseline note bodies VERIFICATION_STEP share ≥ 0.60 | 24/31 = 0.774194 | PASS |
| E4 | baseline title–body 3-class agreement ≥ 0.60 | 17/31 = 0.548387 | FAIL |
| E5 | full-window marker-rule median commit gap ≤ 3 | 3.0 (IQR 2.0..5.75, max 10) | PASS |
| E6 | full-window marker-rule max elapsed < 1440 min | 2513.6167 min (41.89 h) | FAIL |

4 of 6 matched; E4 and E6 are recorded as measured and are not repaired post hoc. The gate exits 1 on this MISMATCH.

## Note-body classification

### Document-level corpus (31 notes at baseline `34cc90b`)

Confusion matrix, rows title class (H1 heading), columns body class (frozen classifier applied to the body text):

| Title \ Body | ORIGIN_RETURN | VERIFICATION_STEP | NEUTRAL | row total |
|---|---:|---:|---:|---:|
| ORIGIN_RETURN | 1 | 0 | 0 | 1 |
| VERIFICATION_STEP | 2 | 16 | 0 | 18 |
| NEUTRAL | 4 | 8 | 0 | 12 |
| column total | 7 | 24 | 0 | 31 |

Agreement 17/31 = 0.548387 (E4 FAIL). Body classes: VERIFICATION_STEP 24 (0.774, E3 PASS), ORIGIN_RETURN 7, NEUTRAL 0. Title classes: VERIFICATION_STEP 18, NEUTRAL 12, ORIGIN_RETURN 1. The body distribution (24/31 VERIFICATION_STEP) sits close to the subject distribution of the same window (119/161 = 0.739), so the drift composition does reappear at body level; what fails is the exact per-document agreement. No body is NEUTRAL: every 4–18 KB research note contains at least one verification marker.

The 14 mismatches (all listed; "line" is the 1-based file line of the first body line that contains a marker of the body class; the quote is that line, clipped at 200 characters):

| Note (research/mqr_58_*.md at 34cc90b) | Title class | Body class | Line | First triggering body line (quoted) |
|---|---|---|---:|---|
| `affine_timing_bridge_and_metric_warrant_20261207` | VERIFICATION_STEP | ORIGIN_RETURN | 2 | 2026-12-07 KST · MQR 49. Builds on MQR 48 Wigner/ellipse record, 5.7 discoverable bridges and MQR 1 founding question. Prospective plan: data/mqr_58_affine_bridge_plan_20261207.json (committed before  |
| `clock_gauge_recurrence_and_explanation_20261207` | NEUTRAL | VERIFICATION_STEP | 4 | For c=(u,v), \|c\|<1, define F_c(E)=(E-u sin E+v(cos E-1))/(2π). F'_c=(1-u cos E-v sin E)/(2π)>0, and F_c(E+2π)=F_c(E)+1. It is a smooth increasing bijection R→R. For any c,d, g=F_d∘F_c^{-1} is a smooth |
| `explanatory_scope_and_population_lifts_20261207` | NEUTRAL | ORIGIN_RETURN | 14 | Subjective V/D/F/I/K: cross-level causal abstraction prior art and real type-specific independent observations [.99,.99,.84,.99,.93]; actual source-based critical scaling/finite-size data [.99,.99,.80 |
| `external_pressure_transfer_and_literature_20261203` | NEUTRAL | VERIFICATION_STEP | 2 | 2026-12-03 KST. User directs actual pruning of unnecessary missing references and automatic relevant additions. Doctrine amended, single existing Drive file ID 1NtFbOpy9Mcv_f-f_iIr6adDuZQTyWoy1. Prior |
| `generative_inquiry_and_escape_probes_20261203` | NEUTRAL | VERIFICATION_STEP | 2 | 2026-12-03 KST. Continue Beyond Anomaly 0.4. Pre-action V/D/F/I/K: model revision [.99,.99,.93,.99,.92] execute; independent physical data [.99,.99,.78,.99,.86], near symmetry [.99,.98,.94,.96,.92], h |
| `interfield_questions_and_disciplinary_legitimation_20261207` | NEUTRAL | VERIFICATION_STEP | 2 | 2026-12-07 KST · MQR 49. Prospective plan: data/mqr_58_disciplinary_genesis_history_plan_20261207.json. Historical study, not a physical experiment or a new universal causal theory. User stressed valu |
| `macro_horizon_concept_genesis_20261209` | NEUTRAL | ORIGIN_RETURN | 19 | Next nondominated options: (a) compare a mathematical representational bridge (Grosholz or Goguen/Burstall held works) with a physical historical bridge (Maxwell/Nersessian) to identify which structur |
| `pair_response_calibration_and_locality_20261207` | NEUTRAL | VERIFICATION_STEP | 2 | 2026-12-07 KST · MQR 49. Prospective plan: research/data/mqr_58_pair_response_calibration_plan_20261207.json. Reopened 4.122 P0 original Notion (https://app.notion.com/p/3feef561cf92811ab91bfd52a78966 |
| `pulsar_phenomenon_and_explanation_20261224` | NEUTRAL | ORIGIN_RETURN | 20 | A new practice can license a new local contrast without licensing its entire interpretation, and its first theoretical account can fail without erasing the question. Both N-rays and pulsars demand cla |
| `question_directed_access_20261129` | NEUTRAL | VERIFICATION_STEP | 2 | 2026-11-29 KST. User asks to build a coherent substantive research direction, not merely repeat narrow experiments. Plan: research/data/mqr_58_question_access_priority_20261129.json. Priorities V/D/F/ |
| `relational_interface_and_mediation_20261216` | VERIFICATION_STEP | ORIGIN_RETURN | 2 | 2026-12-16 · MQR 49. Precommitted plan: data/mqr_58_relational_interface_plan_20261216.json (d1e63385). Executed source: language/real/experiments/relational_interface_v58.mjs; results: data/mqr_58_re |
| `study_note_quality_and_rg_repair_20261208` | NEUTRAL | VERIFICATION_STEP | 2 | 2026-12-08 KST, MQR 49. User requested continued learning and quality check, not a global doctrine change. Read current Paper Study Library quality loop. Reopened seven shared notes: Anderson, Lange ( |
| `task_relative_question_significance_20261203` | NEUTRAL | VERIFICATION_STEP | 2 | 2026-12-03 KST. Plan: research/data/mqr_58_task_relative_significance_plan_20261203.json. Prospective V/D/F/I/K: question relevance [.99,.99,.95,.98,.94], Faraday historical cross-check [.99,.96,.78,. |
| `wigner_geometry_timing_and_structural_explanation_20261207` | NEUTRAL | ORIGIN_RETURN | 5 | Study canonical page https://app.notion.com/p/42eef561cf9281e7b4affb190796d2c5 ; Wigner 1960 DOI 10.1002/cpa.3160130102, held retyped nine-page PDF (39,951 bytes, SHA256 ea41c389238a9da40bb310482c6b2d |

Mismatch classes: NEUTRAL title → VERIFICATION_STEP body 8; NEUTRAL → ORIGIN_RETURN 4; VERIFICATION_STEP → ORIGIN_RETURN 2. In every NEUTRAL-title case the H1 heading is a bare topic name (`MQR 5.8 — <topic>`) without action vocabulary, so the keyword classifier finds nothing in the title while the body carries the vocabulary. In the two VERIFICATION_STEP → ORIGIN_RETURN cases the header line itself names the founding question or the alternative-science lineage ("MQR 1 founding question"; "alternative-science lineage").

### Extension documents (32 notes at `10086e53`)

The extension adds `research/mqr_58_hvmq06_program_drift_gate_20261226.md` (the HV-MQ-06 note). With it the corpus has 32 notes: agreement 17/32 = 0.53125, mismatches 15. The added note is NEUTRAL by its H1 title and ORIGIN_RETURN by its body, first triggered at line 17 (the sentence quoting the classifier's own `ORIGIN_RETURN` definition: "Only the commit subject is read, and each subject is placed in one class. ORIGIN_RETURN means the subject names the foun…"). Title counts O 1 / V 18 / N 13; body counts O 8 / V 24 / N 0.

### Commit-touched research documents (baseline)

62 (commit, `research/**/*.md`) pairs from 60 commits (status A or M): subject class rows, body class columns:

| Subject \ Body | ORIGIN_RETURN | VERIFICATION_STEP | NEUTRAL | row total |
|---|---:|---:|---:|---:|
| ORIGIN_RETURN | 8 | 0 | 0 | 8 |
| VERIFICATION_STEP | 9 | 31 | 0 | 40 |
| NEUTRAL | 5 | 9 | 0 | 14 |
| column total | 22 | 40 | 0 | 62 |

Agreement 39/62 = 0.629032; 23 mismatches (NEUTRAL → VERIFICATION_STEP 9, VERIFICATION_STEP → ORIGIN_RETURN 9, NEUTRAL → ORIGIN_RETURN 5). Again no body is NEUTRAL. The 9 VERIFICATION_STEP → ORIGIN_RETURN cases include repeated edits of `MQR_5_8_Beyond_Anomaly_working_manuscript.md` (a paragraph on closure under composition carries the word "founding" or "alternative-science" vocabulary) and argument drafts (`### 1. The founding question` is a heading line inside the body). The 23 mismatches, all listed:

| # | Commit | Subject class → body class | Document touched | Line | First triggering body line (quoted) |
|---:|---|---|---|---:|---|
| 17 | `e051861` | NEUTRAL → VERIFICATION_STEP | `mqr_58_task_relative_question_significance_20261203.md` | 2 | 2026-12-03 KST. Plan: research/data/mqr_58_task_relative_significance_plan_20261203.json. Prospective V/D/F/I/K: question relevance [.99,.99,.95,.98,.94], Faraday historical cross-check [.99,.96,.78,. |
| 25 | `a1ac648` | NEUTRAL → VERIFICATION_STEP | `mqr_58_concept_transfer_and_model_revision_20261203.md` | 2 | 2026-12-03 KST. Continue Beyond Anomaly 0.3. Pre-execution decision research/data/mqr_58_concept_transfer_plan_20261203.json: transfer [.99,.99,.90,.99,.92], near symmetry [.99,.98,.94,.96,.92], expan |
| 41 | `566f931` | NEUTRAL → VERIFICATION_STEP | `MQR_5_8_Beyond_Anomaly_working_manuscript.md` | 3 | **Working manuscript 0.6 — MQR 5.8, 2026-12-03. Not submitted or peer reviewed.** |
| 47 | `3fcfd83` | NEUTRAL → VERIFICATION_STEP | `mqr_58_grouped_representation_and_iteration_20261204.md` | 2 | 2026-12-04 KST. Pre-action plan: research/data/mqr_58_grouped_representation_plan_20261204.json. V/D/F/I/K external group transfer [.99,.99,.85,.99,.92] execute; grammar revision [.99,.99,.91,.98,.91] |
| 48 | `db11533` | NEUTRAL → VERIFICATION_STEP | `MQR_5_8_Beyond_Anomaly_working_manuscript.md` | 3 | **Working manuscript 0.7 — MQR 5.8, 2026-12-04. Not submitted or peer reviewed.** |
| 53 | `5e68a9d` | NEUTRAL → ORIGIN_RETURN | `MQR_5_8_Beyond_Anomaly_working_manuscript.md` | 122 | Success within an experimental practice does not establish closure under enlargement or composition of practices. The coupled-mode and interleaving constructions exhibit two precise ways in which new |
| 57 | `c48f741` | VERIFICATION_STEP → ORIGIN_RETURN | `mqr_58_wigner_geometry_timing_and_structural_explanation_20261207.md` | 5 | Study canonical page https://app.notion.com/p/42eef561cf9281e7b4affb190796d2c5 ; Wigner 1960 DOI 10.1002/cpa.3160130102, held retyped nine-page PDF (39,951 bytes, SHA256 ea41c389238a9da40bb310482c6b2d |
| 58 | `5f1d336` | VERIFICATION_STEP → ORIGIN_RETURN | `MQR_5_8_Beyond_Anomaly_working_manuscript.md` | 132 | Success within an experimental practice does not establish closure under enlargement or composition of practices. The coupled-mode and interleaving constructions exhibit two precise ways in which new |
| 62 | `bf5dce7` | VERIFICATION_STEP → ORIGIN_RETURN | `mqr_58_affine_timing_bridge_and_metric_warrant_20261207.md` | 2 | 2026-12-07 KST · MQR 49. Builds on MQR 48 Wigner/ellipse record, 5.7 discoverable bridges and MQR 1 founding question. Prospective plan: data/mqr_58_affine_bridge_plan_20261207.json (committed before |
| 71 | `e016881` | VERIFICATION_STEP → ORIGIN_RETURN | `MQR_5_8_Beyond_Anomaly_working_manuscript.md` | 140 | Success within an experimental practice does not establish closure under enlargement or composition of practices. The coupled-mode and interleaving constructions exhibit two precise ways in which new |
| 79 | `849c350` | VERIFICATION_STEP → ORIGIN_RETURN | `MQR_5_8_Beyond_Anomaly_working_manuscript.md` | 142 | Success within an experimental practice does not establish closure under enlargement or composition of practices. The coupled-mode and interleaving constructions exhibit two precise ways in which new |
| 105 | `07e3358` | VERIFICATION_STEP → ORIGIN_RETURN | `mqr_58_explanatory_scope_and_population_lifts_20261207.md` | 14 | Subjective V/D/F/I/K: cross-level causal abstraction prior art and real type-specific independent observations [.99,.99,.84,.99,.93]; actual source-based critical scaling/finite-size data [.99,.99,.80 |
| 109 | `0968f86` | NEUTRAL → VERIFICATION_STEP | `mqr_58_rg_and_causal_abstraction_20261208.md` | 2 | 2026-12-08 KST · MQR 49. Prospective plan 4b4d7e89a094f6e3bc3304bf33763c9c26fb978d. Directly reopened 5.6 macro access lifts, inherited 5.4 hidden spin effective interactions and 5.8 calibrated equili |
| 113 | `1f5b761` | NEUTRAL → VERIFICATION_STEP | `mqr_58_study_note_quality_and_rg_repair_20261208.md` | 2 | 2026-12-08 KST, MQR 49. User requested continued learning and quality check, not a global doctrine change. Read current Paper Study Library quality loop. Reopened seven shared notes: Anderson, Lange ( |
| 124 | `b0d4899` | VERIFICATION_STEP → ORIGIN_RETURN | `mqr_58_relational_interface_and_mediation_20261216.md` | 2 | 2026-12-16 · MQR 49. Precommitted plan: data/mqr_58_relational_interface_plan_20261216.json (d1e63385). Executed source: language/real/experiments/relational_interface_v58.mjs; results: data/mqr_58_re |
| 126 | `fd4d2d0` | NEUTRAL → ORIGIN_RETURN | `MQR_The_Generative_Role_of_Theory_argument_draft.md` | 9 | ### 1. The founding question |
| 127 | `072a30d` | NEUTRAL → ORIGIN_RETURN | `MQR_The_Generative_Role_of_Theory_argument_draft.md` | 9 | ### 1. The founding question |
| 136 | `5a4b9f4` | VERIFICATION_STEP → ORIGIN_RETURN | `mqr_58_pulsar_phenomenon_and_explanation_20261224.md` | 20 | A new practice can license a new local contrast without licensing its entire interpretation, and its first theoretical account can fail without erasing the question. Both N-rays and pulsars demand cla |
| 147 | `1354816` | NEUTRAL → ORIGIN_RETURN | `MQR_The_Generative_Role_of_Theory_argument_draft.md` | 9 | ### 1. The founding question |
| 159 | `9bff09e` | VERIFICATION_STEP → ORIGIN_RETURN | `MQR_The_Generative_Role_of_Theory_argument_draft.md` | 9 | ### 1. The founding question |
| 160 | `34cc90b` | NEUTRAL → ORIGIN_RETURN | `MQR_The_Generative_Role_of_Theory_argument_draft.md` | 9 | ### 1. The founding question |
| 160 | `34cc90b` | NEUTRAL → VERIFICATION_STEP | `mqr_58_frequency_access_noise_witness_20261224.md` | 7 | The earlier pulsar case distinguished the stability of the phenomenon from its first explanation. Hewish et al. (1968), Nature 217, 709–713, DOI 10.1038/217709a0, reported distinct measurement paths f |
| 160 | `34cc90b` | NEUTRAL → VERIFICATION_STEP | `mqr_58_waveform_cumulant_access_20261225.md` | 5 | Base: main `13548160a6139fece0c9b71a5b7964dd3a7681da`. The frequency-access witness file ([`mqr_58_frequency_access_noise_witness_20261224.md`](mqr_58_frequency_access_noise_witness_20261224.md)) was |

## Verification latency

Rules are fixed in the precommit. **Marker rule (primary):** a commit is a result commit if its subject matches `\b(record|records|recorded|result|results|receipt|receipts)\b` and otherwise a preregistration commit if it matches `\b(preregister|preregistered|preregistration|prerecord|prerecorded)\b`; each preregistration commit is paired with the first later result commit in the same window; commit gap = index difference; elapsed = author ISO timestamp difference. **File rules (sensitivity):** the preregistration commit adds one `*_plan_*.json` file and is paired with the later-added `*_results_*.json` of the same path (strict), or with the earliest later file in the same directory and date token containing `result`/`receipt` with ≥ 12-character common prefix (relaxed).

| Window / rule | Paired | Unresolved | Commit gap: median (IQR), min..max | Elapsed min: median (IQR), min..max | Elapsed h: median, max |
|---|---:|---:|---|---|---|
| full / marker (primary) | 22 | 0 | 3.0 (2.0..5.75), 1..10 | 1.9667 (0.725..8.479), 0.0667..2513.6167 | 0.0328, 41.8936 |
| full / file strict | 19 | 3 | 2.0 (2.0..2.0), 1..4 | 0.7167 (0.45..0.858), 0.0667..6.95 | 0.0119, 0.1158 |
| full / file relaxed | 21 | 1 | 2.0 (2.0..2.0), 1..4 | 0.7167 (0.4167..0.9), 0.0667..6.95 | 0.0119, 0.1158 |
| baseline / marker | 21 | 0 | 3.0 (2.0..6.0), 1..10 | 1.9333 (0.7167..8.85), 0.0667..2513.6167 | 0.0322, 41.8936 |
| baseline / file strict | 18 | 3 | 2.0 (2.0..2.0), 1..4 | 0.6583 (0.4334..0.8125), 0.0667..1.9333 | 0.011, 0.0322 |
| baseline / file relaxed | 20 | 1 | 2.0 (2.0..2.0), 1..4 | 0.6583 (0.4083..0.8375), 0.0667..1.9333 | 0.011, 0.0322 |

Elapsed days share the same order: full marker median 0.00137 d (≈ 2 min), max 1.7456 d; full file strict median 0.0005 d (0.72 min), max 0.00483 d (6.95 min).

**Marker rule, full window (22 pairs).** 22 preregistration commits (21 baseline plus `55e8455`) and 25 result commits; 0 unresolved. The full pair list in brief (prereg index → result index, gap, minutes):

- 19 `5d896e7` → 24 `d7a795b`, 5, 2.00
- 30 `32173ef` → 40 `9ce547c`, 10, 33.92
- 36 `1a4e70c` → 40 `9ce547c`, 4, 2.55
- 42 `c99011a` → 46 `8933527`, 4, 0.75
- 59 `5deac83` → 65 `f3bda7b`, 6, 7.37
- 63 `947cc53` → 65 `f3bda7b`, 2, 0.60
- 67 `3291cdf` → 69 `cb14ed1`, 2, 0.72
- 72 `c0bf059` → 75 `b1741dc`, 3, 2.03
- 77 `aaec231` → 82 `59e0d5f`, 5, 8.85
- 80 `f5bcacf` → 82 `59e0d5f`, 2, 0.57
- 85 `ee875ac` → 87 `b2d1ea0`, 2, 0.90
- 89 `b616b6f` → 92 `cc1ab45`, 3, 1.93
- 94 `99415e6` → 104 `7b80450`, 10, 17.83
- 98 `713c941` → 104 `7b80450`, 6, 9.55
- 102 `81a45f0` → 104 `7b80450`, 2, 0.38
- 106 `4b4d7e8` → 116 `22b62a3`, 10, 2513.62
- 110 `c642e16` → 116 `22b62a3`, 6, 2495.57
- 114 `b7d7ac0` → 116 `22b62a3`, 2, 1.35
- 121 `d1e6338` → 123 `725e5a7`, 2, 0.58
- 148 `49121ab` → 149 `6853d92`, 1, 0.07
- 151 `382e54f` → 152 `c003a1c`, 1, 1.67
- 161 `55e8455` → 164 `6ab8962`, 3, 6.95

**File rules, full window.** Strict pairs 19 of 22; the 3 unresolved are index 77 `aaec231` (`data/mqr_58_disciplinary_genesis_history_plan_20261207.json`, no result file found under any name), index 94 `99415e6` (plan `research/data/mqr_58_invariance_target_plan_20261207.json`; its result file is `research/data/mqr_58_invariant_target_results_20261207.json` — name drift invariance → invariant) and index 151 `382e54f` (plan `data/mqr_58_intrinsic_profile_nonidentifiability_plan_20261225.json`; result `data/mqr_58_intrinsic_profile_results_20261225.json` — shortened name). The relaxed rule recovers 94 → 96 `6b1ea3c` (gap 2, 0.333 min) and 151 → 152 `c003a1c` (gap 1, 1.667 min), leaving only 77 unresolved. Under both file rules the longest gap is 4 commits (42 → 46) and the longest elapsed time is 6.95 min (`55e8455` → `6ab8962`, the HV-MQ-06 round itself).

## What differed from the expectation

**E4 failed (0.548 < 0.60).** The H1 heading and the body get the same class in just over half the baseline notes (17/31). The failures are not random: 12 of 14 mismatches are notes whose H1 heading is a bare topic phrase (`MQR 5.8 — Clock Gauge Recurrence and Explanation`) classified NEUTRAL, while the body carries verification (8) or origin (4) vocabulary from its first sentences; and 2 are notes whose title is VERIFICATION_STEP while the very first header line cites the founding question or the alternative-science lineage (ORIGIN_RETURN). The classifier was built for action-bearing commit subjects, not for noun-phrase headings, so the title label cannot stand in for the body. The aggregate composition (E3) does survive: 24/31 bodies are VERIFICATION_STEP, close to 119/161 subjects.

**E6 failed (2513.62 min > 1440 min).** The marker rule has two pairs at 41.9 h: `4b4d7e8` → `22b62a3` and `c642e16` → `22b62a3`. Both lines' receipt commits do not carry `record`/`result`/`receipt` in the subject, so the marker rule skipped from 12-08 to the next result-word commit on 12-09 (Wilson `record`). The file rule pairs these same preregistrations with `1a64099` (0.33 min) and `38eae6d` (0.42 min), both at gap 2. The same artifact produces the 33.9 min and 17.8 min marker pairs. In other words, the longest latency in time is a vocabulary gap of the marker rule, not a measured delay of the work; the file-based correspondence shows every preregistration whose result file can be found returning its result within 7 minutes of author time. The marker rule still passes E5: median commit gap 3 (the boundary), 22 pairs, 0 unresolved.

## Reading (INFERENCE, bounded)

- On this corpus the frozen subject classifier does not transfer cleanly to note titles: exact title–body agreement is 17/31 = 0.548 and commit-subject–document agreement is 39/62 = 0.629. Both are dominated by the same direction (NEUTRAL/VERIFICATION subject → VERIFICATION/ORIGIN body) because a multi-kilobyte body always contains markers and an H1 topic phrase usually contains none. A keyword classifier over a long body saturates: 0 of 31 note bodies and 0 of 62 touched-document bodies are NEUTRAL.
- The aggregate drift composition survives the move from subjects to bodies: VERIFICATION_STEP share is 0.774 in bodies against 0.739 in subjects; ORIGIN_RETURN is 0.226 in bodies against 0.056 in subjects (the body class is more origin-heavy because one origin marker anywhere in 6–18 KB flips the whole document).
- The "residue returns quickly" half of HV-MQ-06 is consistent with the latency data: 22 of 22 preregistrations in the full window are followed by a result-word commit, median 3 commits and 1.97 minutes in author time; by data-file pairing, 19/22 (strict) or 21/22 (relaxed) return in median 2 commits and 0.72 minutes, max 6.95 minutes. The two 41.9 h marker pairs are explained by the file evidence as pairing artifacts. The reading does not measure effort, cost or causal reward, and the file-pair naming drift (3 strict, 1 relaxed unresolved) is itself a limit on any name-based automation.

## Scope limits

Same-session precommit written after exploratory inspection of the repository (commit log, note list, candidate pairings); the registered thresholds (0.60, 3 commits, 1440 min) are declared diagnostic values without calibration. The classifier is the frozen keyword classifier over one-line subjects; applied to note bodies it saturates with no normalization and no semantic criterion. The title is the H1 heading, which differs from the commit subject; agreement is exact 3-class equality. Marker pairing uses subject vocabulary and mis-pairs when receipt commits lack `record`/`result`/`receipt` (the file rules are the sensitivity check). Elapsed time is author timestamp difference. Window is limited to the MQR 5.8 era (one lab); no weighted score; no phase promotion; no general theory, originality or empirical certification claim.

## Next direction (prospective subjective V/D/F/I/K, not probabilities)

| Candidate | V | D | F | I | K | reason |
|---|---:|---:|---:|---:|---:|---|
| classify note sections (opening header, question, receipt, interpretation) separately instead of the whole body | .78 | .80 | .78 | .74 | .78 | separates marker saturation from real class composition |
| replace the marker latency rule by a file-first rule and extend it to every plan/receipt pair in earlier eras | .72 | .74 | .82 | .68 | .84 | removes the vocabulary-gap artifact found in E6 |
| align origin-return bursts with owner instruction dates from the chat archive | .84 | .82 | .60 | .80 | .66 | carried from HV-MQ-06; tests whether bursts are prompt-driven |
| apply the same body and latency gate to NOMOS and compare the two lab streams | .70 | .74 | .80 | .60 | .78 | needs a shared marker contract |
| promote to a new phase or terminology | .20 | .20 | .80 | .15 | .25 | no new scientific authority; hold |

## Reproduction

    python3 -m unittest language/real/experiments/test_hvmq06b_body_latency_gate.py
    python3 -m unittest language/real/experiments/test_hvmq06_program_drift_gate.py
    python3 language/real/experiments/hvmq06b_body_latency_gate.py verify \
      --repo . --prereg data/mqr_58_hvmq06b_body_latency_plan_20261229.json

Python 3.12; standard library only. The verify command exits 1 on the precommitted MISMATCH (4 of 6 matched; E4 and E6 failed); the receipt freezes the measurement and the verification block.
