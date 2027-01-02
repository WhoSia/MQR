# MQR — Methods of Quantitative Realism

**Current conversation:** MQR 48 (2026-11-29 KST). **Current research phase: MQR 5.8 — Question-Directed Scientific Inquiry: Identifiability, Capability Acquisition & the Genesis of New Experiments.** OPEN under the user-authorized substantive promotion policy; all six 5.6 frontiers and 5.7 debts retained. No general theory, originality or empirical certification. Conversation numbers are not scientific versions. GitHub Actions[bot] must not author or commit repository changes.

**Active constitution:** [5.8 Question-Directed Inquiry](research/MQR_5_8_QUESTION_DIRECTED_INQUIRY_CONSTITUTION.md) · [Initial mathematical and computational core](research/mqr_58_question_directed_access_20261129.md) · [Notion canonical Lab](https://app.notion.com/p/3c8ef561cf92815693b6fcf6de9955f7) (5.8 heading).

**Immediate predecessor:** [5.7 Access-Relative Structures](research/MQR_5_7_ACCESS_RELATIVE_STRUCTURES_CONSTITUTION.md), retained as prior research program and evidence.

**Predecessor constitution:** [5.6 Possible Inquiry constitution](research/MQR_5_6_POSSIBLE_INQUIRY_CONSTITUTION.md) · [Notion 5.6 canonical page](https://app.notion.com/p/426ef561cf928188a17df5cf9f65d732). Prior [5.5 constitution](research/MQR_5_5_GENESIS_CONSTITUTION.md) and [Notion 5.5](https://app.notion.com/p/425ef561cf9281489e52ddaf1c70028d), [5.4 constitution](research/MQR_5_4_OPEN_HORIZON_CONSTITUTION.md) and [Notion 5.4](https://app.notion.com/p/414ef561cf9281118f47daa04cc330b1) remain preserved. Historical sections retain their contemporaneous statements. The repository and Notion Lab root use different expansions of MQR; no renaming asserted.


MQR investigates how scientific and mathematical knowledge becomes possible, what limits its authority, and how inquiry can generate new concepts, observables, explanations, and questions. Its ambition is not a narrow history of particular discoveries or an ever-growing taxonomy of audit gates. It asks how fallible contact with a world can support scientific understanding and how inquiry can advance when its original problem representation is inadequate.

The historical trajectory runs from measurement and observational equivalence (0.X), through scientific individuality and cross-domain lawhood (1.X), evidence transport and prospective validation (3.X), fallible reference standards and physical identifiability (4.X), to sustained philosophical and historical inquiry (5.0–5.1). This is a *selective thematic reconstruction*, not a certification that every intervening version or result has been revalidated.

## Current state — 2027-01-02 (HEAD `d777c72d`)

- **Phase 5.8 stays active** (pointer table: [`doctrine/CURRENT.md`](doctrine/CURRENT.md)); each 5.8 wave declares its contract before the result (lane · question · falsifier · repair · negative control · base commit).
- **Topic rotation board (owner direction, 2027-01-02):** [`docs/RESEARCH_TOPIC_ROTATION.md`](docs/RESEARCH_TOPIC_ROTATION.md) — lanes A (e-processes) · B (conformal/finite-sample) · C (Pareto/MNAR) · D (adaptive stopping/FDR) · E (numerical verification) · F (counterexample hunting); at most 2 consecutive deep waves per lane, a fresh lane at least every 4 waves.
- **Latest waves (newest first):**
  - Q473 lane F — minimal exact counterexamples to stratum pooling (Simpson tie at N=8, reversal at N=9, bias decomposition repair) and conjunctive likelihood ratios (4-atom support, unique N=8 law, Fréchet guarantee) — [note](research/mqr_58_minimal_evidence_counterexamples_20270102.md);
  - Q470 lane C — binary MNAR odds-ratio sensitivity: sharp stratum bounds, pooled marginal-table shortcut breach, exact dominance breakdown — [note](research/mqr_58_mnar_pooled_sensitivity_20270102.md);
  - Q467 lane B — weighted split conformal under estimated, clipped or shrunk likelihood ratios: exact finite-sample coverage, TV-gap bound, repair — [note](research/mqr_58_conformal_weight_shift_20270102.md);
  - Q461 lane D — BH under optional stopping vs e-BH at a stopping time — [note](research/mqr_58_fdr_optional_stopping_20270102.md);
  - Q441 lane A — studentized gap e-process t-null breach, capped-F repair — [note](research/mqr_58_eprocess_gap_studentized_20270102.md).
- **Tests at HEAD:** `python3 -m unittest language/real/experiments/test_minimal_evidence_counterexamples_v58.py` → 17 tests OK; the full experiments suite ran 622 tests OK (skipped 5) at the lane F wave (from 605 OK on `7c50e3f`).

## Canonical workspace

- [MQR 5.0 research notebook](https://app.notion.com/p/400ef561cf9281f9bba6cfc7cfbe7686)
- [MQR 5.0 retrospective inquiry](https://app.notion.com/p/401ef561cf9281f883a5fd1861ab348d)
- [Research OS chat archive protocol](https://docs.google.com/document/d/1gqzYreWnyFvel5dxBDYZAGa2zSDCwj5Pjzsvh8b-kG0/edit)
- [MQR Drive — retired-code and branch archive](https://drive.google.com/drive/folders/1t38uCfyYGH2qKo9HPqA-ufA0qKnf3oqg)
- [Verbatim earlier README — HEAD 73991906](https://docs.google.com/document/d/1Pcd0uKBncfxCJW84n5l8bRTbKz1ReI_KExmFem1Q1mg/edit)
- [Historical Git tree/path/SHA inventory — HEAD 73991906](https://docs.google.com/document/d/1GY2iX-213sKZlAtqYVjMhxa_LvFq7QzGHG5qUGPDzro/edit)

## Repository and authorship boundary

The README describes current research; legacy code, workflows and historical artifacts are not automatically active 5.1 projects. Retirement requires a byte-complete Drive archive and restoration check before human-authored deletion. GitHub Actions must remain read-only and never commit as `github-actions[bot]`.

**Status:** Active research question and constructed counterexample; independent conceptual-generation advantage and physical validation **not yet established**. No new universal theorem or finalized manuscript asserted.

## Map

[`data/`](data) · [`docs/`](docs) · [`doctrine/`](doctrine) · [`experiments/`](experiments) · [`language/`](language) · [`notes/`](notes) · [`protocols/`](protocols) · [`research/`](research) · [`tools/`](tools) · [`writing/`](writing)

## Start here

[AGENTS.md](AGENTS.md) · [CLAUDE.md](CLAUDE.md)

## Earlier README

The full chronology that used to be on this page is unchanged in [README at aeb02441](https://github.com/WhoSia/MQR/blob/aeb0244179b87db7fdcacf9643febec6af76ec63/README.md). "Current" labels there describe their own dates.
