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

## Research breadth (owner, 2027-01-02)

Go deep, but rotate topics: every substantive wave declares its lane from the six-lane board in
[docs/RESEARCH_TOPIC_ROTATION.md](docs/RESEARCH_TOPIC_ROTATION.md) — at most two consecutive deep
waves per lane, a fresh lane at least every fourth wave, a pre-declared falsifier and a negative
control per wave. Follow its pivot triggers and anti-local-minimum checklist.

## Knowledge inbox

Shared research inbox procedure moved verbatim to [docs/agents/knowledge-inbox.md](docs/agents/knowledge-inbox.md) — read it before substantive research.

## Shared cross-agent harness pointers

Moved verbatim to [docs/agents/harness-pointers.md](docs/agents/harness-pointers.md).

## Anti-Drift & Lean Context (H33)
- Pin at start (immutable across compactions): write 3–5 lines once — `GOAL` (exact user outcome), `KEEP/BAN` (hard constraints & exact IDs/terms), `VERIFY` (done criteria) — never paraphrase from summary memory; re-read the pinned block after any compaction/long gap.
- Log short, pointer-first: ≤1 line per step (`fact + ID/path/commit/hash + delta`); no prose recaps, pasted outputs, or stacked history (details live in Git/Drive/receipt).
- Read lean, preserve essence: load JSON/TOC/targeted diffs before full files; never trim hard constraints, exact numbers, or user prohibitions to save tokens.
