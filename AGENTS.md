# MQR agent rules

## Contribution policy — user authorization, 2026-12-24

GPT and Claude may directly write, test, commit and push coherent research increments through the authenticated WhoSia account. The previous whole-reachable-history author/committer and workflow-actor audit is retired as a prerequisite for ordinary writes. Verify the connected account and read back the new commit SHA and actual recorded authorship; do not impersonate a human, manufacture authorship or falsify execution provenance. This does not authorize GitHub Actions bots to author repository changes. Keep scientific validation and source custody separate from commit authorization.

## What MQR is (owner direction, 2026-10-22)
MQR is a long-horizon history-and-philosophy-of-science programme on measurement, calibration, concept formation and the conditions of scientific reasoning. It is not a paper factory: "0.x–4.x are the nourishment for 5.x" (owner, 2026-10-22). Keep all founding questions live; do not let a locally convenient sub-question replace the founding question.

## Doctrine hygiene (why this file exists)
`doctrine/CURRENT.md` is 183 KB of stacked superseding clauses. Do not add another stacked block. Before adding a rule, update the small pointer table at the top of `doctrine/CURRENT.md` (active phase · contribution policy · literature queue · study-note depth, each with its date) and put the old wording in `doctrine/HISTORY.md`. One rule, one live location.

## Working rules
- `main` only. No branch sprawl (owner, 2026-09-25). Commit small coherent units as `WhoSia <71053804+WhoSia@users.noreply.github.com>`; no AI attribution trailer; GitHub Actions and bots never author commits (owner, 2026-10-04).
- Evidence labels: FACT / INFERENCE / UNVERIFIED. Never invent a metadata field (date, model name, time, citation number) that was not verified (export-fidelity rule, 2026-10-10).
- Literature is a learning resource, not a novelty veto (see Literature-first policy in doctrine). Papers are attacked and borrowed from; never treat a paper's authority as our argument.
- The single missing-literature queue is the Google Doc `00_MISSING_LITERATURE`; no parallel ledger. Study notes: adapt depth to the paper, label PARTIAL when partial.
- Writing: no AI-flat patterns; do not dress a routine step in a new "Court" name; descriptive headings, no artificial sequential loop numbers.
- Cleanup: "깨끗한 사람은 남기고 간 자리도 깨끗하다" — staged retirement files, scratch downloads and temporary analysis outputs leave the tree once the receipt is saved.

## Code defaults (owner direction, 2026-12-25)
- Lazy-senior reuse first: prefer existing repo code, the standard library and an already-installed dependency before writing a new helper, wrapper or abstraction. Delete unused helpers instead of keeping them "for later". No speculative frameworks or config layers.
- Keep it safe: boundary validation, error handling, security boundaries and small tests stay mandatory; "lazy" never means skipping checks.
- Native speed only where measured: rewrite a path in Rust (or another native language) only when profiling shows it is the hot path, and record the measured before/after numbers in the receipt. No full rewrite by language taste.
- Hot-path kernel: `crates/mqr-kernels` (std-only `cdylib`, Simpson accumulator for the 5.8 pulsar-kernel quadrature) is loaded by `language/real/experiments/mqr_kernels.py`; `MQR_KERNELS=0` returns to the pure-Python loop (parity and numbers: `research/mqr_58_hot_path_kernel_receipt_20261231.md`).

## Scope and upkeep (owner, 2026-12-25)

- After each commit run `git log -1 --format='%an <%ae> | %cn <%ce>%n%B'` and check identity and trailers. Fetch before pushing, push fast-forward only, and never rewrite history without the owner's approval.
- `README.md` holds the current state only. Replace the status text instead of stacking dated entries on top; history lives in Git, Drive and Notion.
- Extend an existing experiment or document before adding one. Actively work at most three lines at once; park one with a one-line reason before opening another. Parked questions stay on record.
- Before a run meant to confirm something, commit the question, the method and the result that would refute it. Report failed and negative runs next to successful ones.
- Handing work to another model: in the lab's Notion page, newest at the bottom, write sender, receiver, time, base commit and numbered requests. Re-read the page and fetch before saying what the other side did or did not do.

## Knowledge inbox

Shared by every AI working here (GPT and Claude). Chat memory does not carry over between sessions or providers; these pages do.

- Before substantive research: read the open list (「미처리 목록」) at the top of the Notion page "Research Telegram — Cross-Lab Knowledge Dispatch & Inbox". For each entry addressed to MQR, read its source, record ACK, APPLIED (with an evidence link), DEFERRED or REJECTED (with a reason) under the telegram, and remove its line from the list. Also read this project's rows in the Paper Study Notes view 「연결 대기」 (view-mode query), judge each, record a one-line judgment in its 「연결 메모」 (if it changes the next step, apply it and add this project to 「관련 연구」), then remove this project's name from 「연결 대기」.
- Before reading a paper: search "Research OS — Paper Study Library" for an existing note and extend it instead of starting a new one.
- When finishing: if a result, counterexample, correction or method would change another project's next step, append a telegram (`RT-YYYYMMDD-NNN`, following the rules on that page) and add its line to the open list. Otherwise send no telegram: if a study note or result touches another project without changing its next step, set 「연결 대기」 to that project on the study note with a one-line 「연결 메모」. Never leave a cross-project link only in a chat report.
- Without Notion access, write "Inbox unchecked" in the report.

## Shared cross-agent harness pointers (`WhoSia/dispatch-hub@f739865`, checked 2026-12-30)
- Task routing, commit identity and gate rules shared across the labs live in `WhoSia/dispatch-hub` `AGENTS.md` and `rules/HARNESS_INDEX.json` (sha256 `933bbff2723582794c01beba145f1135632d699b41fd15e7db4f6cf3351f6c9b` at `f739865b399d4c2b675cab259c9de5660880fc14`); read only the rule slice the index names for the task type.
- The Agent-Agnostic Harness rules (`KNOWLEDGE_LOOP_V1`, `SLOP_GATE_PARITY_V1`, `ARCHIVE_BEFORE_RETIRE_V1`, `DESIGN_ANTI_BUSY_V1`, `SHORTS_SEASON_3EP_V1`, `PAPER_STUDY_NOTE_V1`, `CSAT_DIGITIZATION_PIPELINE_V1`) declare `pickle_only: false` with `agent_compatibility` over claude, codex, gpt, gemini, local_ollama, human and pickle; the zero-token knowledge loop is `node tools/knowledge_query.mjs --lab MQR` and `--ledger` (Node >= 20, stdlib only).
- These pointers do not override this repository's contract (`AGENTS.md` working rules, `doctrine/CURRENT.md` pointer table, 5.8 constitution); where a shared harness rule conflicts with MQR's contract, this repository's contract prevails.

## Anti-Drift & Lean Context (H33)
- Pin at start (immutable across compactions): write 3–5 lines once — `GOAL` (exact user outcome), `KEEP/BAN` (hard constraints & exact IDs/terms), `VERIFY` (done criteria) — never paraphrase from summary memory; re-read the pinned block after any compaction/long gap.
- Log short, pointer-first: ≤1 line per step (`fact + ID/path/commit/hash + delta`); no prose recaps, pasted outputs, or stacked history (details live in Git/Drive/receipt).
- Read lean, preserve essence: load JSON/TOC/targeted diffs before full files; never trim hard constraints, exact numbers, or user prohibitions to save tokens.
