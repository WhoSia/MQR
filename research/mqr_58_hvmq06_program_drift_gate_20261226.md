# MQR 5.8 — HV-MQ-06 Programme Verification-Drift Gate

2026-12-26 · Research continuation, OPEN. AI-assisted research through the authorized WhoSia account; no historical authorship claim.

Base: main `34cc90b`; precommit: [`data/mqr_58_hvmq06_program_drift_plan_20261226.json`](../data/mqr_58_hvmq06_program_drift_plan_20261226.json) (commit `55e8455`), with receipt in [`data/mqr_58_hvmq06_program_drift_results_20261226.json`](../data/mqr_58_hvmq06_program_drift_results_20261226.json), gate in [`language/real/experiments/hvmq06_program_drift_gate.py`](../language/real/experiments/hvmq06_program_drift_gate.py), controls in [`language/real/experiments/test_hvmq06_program_drift_gate.py`](../language/real/experiments/test_hvmq06_program_drift_gate.py) (34 tests), and seed HV-MQ-06.

## Question and measurement surface

HV-MQ-06 asks why a research programme keeps moving from its founding-scale question to measurement, calibration and verification sub-problems. Its proposed explanation is a cost structure: a bounded sub-problem returns a residue quickly while the original question stays open. The seed also quotes the owner's 2026-10-31 remark that the work looked like instrumentation ("계측 같다").

This note measures the observable commit-level side of that question on MQR's own history. It does not test the reward mechanism behind the pattern. The concrete question is whether the 5.8 commit stream at baseline `34cc90b` carries the drift signature the cost-structure reading expects: verification steps in long unbroken runs, rare returns to the founding-scale question, and relapse after each return.

## Frozen window and classification

The window starts at the 5.8 constitution commit `0d3e883` (2026-11-29) and ends at the baseline head `34cc90b` (2026-12-26). It holds 161 commits. The precommit fixes the window, the threshold `K = 6` and seven expectations before the gate runs on it.

Only the commit subject is read, and each subject is placed in one class. ORIGIN_RETURN means the subject names the founding-scale question or a programme-level constitution opening (markers include "founding question", "alternative science", "open horizon", "intellectual essentials", "research intent", "macro inquiry", "research portfolio", and the regex for `open ... 5.4` through `5.8`). VERIFICATION_STEP means the subject names a bounded measurement, calibration, identification, derivation, test, receipt or correction step (markers include "preregister", "prerecord", "implement", "script", "exact", "counterexample", "witness", "calibration", "identifiab", "bounded", "finite", "kernel", "cumulant", "pulsar", "correct", "retain"). The remaining subjects are NEUTRAL. ORIGIN_RETURN is tested first, and a NEUTRAL commit breaks a verification run.

The status rule is categorical. `VERIFICATION-DRIFT` means the longest consecutive VERIFICATION_STEP run is at least `K = 6` (two three-beat verification cycles); `WATCH` means 5; otherwise `CLEAR`. No weighted sum is computed. The receipt carries counts, run lengths, inter-origin gaps and one status.

## Preregistered expectations and measured result

| ID | Precommit expectation | Measured | Result |
|---|---|---|---|
| E1 | status VERIFICATION-DRIFT (max verification run ≥ 6) | VERIFICATION-DRIFT; max run 28 | PASS |
| E2 | origin returns < 10% of the window | 9 / 161 = 0.055901 | PASS |
| E3 | last origin return ≥ 6 commits before head | 31 commits since `0390639` (2026-12-16) | PASS |
| E4 | at least one inter-origin gap ≥ 24 commits | max gap 65 | PASS |
| E5 | origin returns are isolated: median gap ≥ 6 | median gap 2.0 | FAIL |
| E6 | ≥ 10 commits carry a preregistration verb | 22 | PASS |
| E7 | window holds exactly 161 commits | 161 | PASS |

The six matching expectations record a clear drift shape. Of 161 commits, 119 are VERIFICATION_STEP (73.9%), 9 are ORIGIN_RETURN (5.6%) and 33 are NEUTRAL (20.5%). The longest verification run spans 28 consecutive commits on 2026-12-07 (`c673966..59e0d5f`). The trailing verification run is 0 because the head commit `34cc90b` is NEUTRAL. Within the 31 commits after the last origin return (2026-12-23 to 12-26), 17 are VERIFICATION_STEP, and one 12-commit run (`49121ab..9bff09e`, 12-25 to 12-26) covers the waveform-cumulant and intrinsic-profile scripts and corrections. Preregistration vocabulary appears in 22 subjects, so the preregister → implement → record machinery is routine in this window.

The nine origin returns sit at indices 0, 49, 52, 118, 119, 120, 125, 128 and 129: `0d3e883` (open 5.8), `038e8b4` and `b70bed5` (12-04 founding-question reconnects), `0bde902` (12-09 macro inquiry horizon), `475a1ee` and `782d4e7` (12-15 alternative-sciences draft, founder models), `e570a59`, `c90f0ad` and `0390639` (12-16 alternative-sciences draft, intellectual essentials, founding research intent). Inter-origin gaps are [48, 2, 65, 0, 0, 4, 2, 0].

## What differed from the expectation

E5 failed. Before the run the cost-structure reading predicted origin returns would appear as rare isolated events, giving a median gap of at least 6 commits between returns. The measured median gap is 2.0.

The origin returns arrive in burst clusters: five of the nine sit on 2026-12-15 and 12-16 (indices 119–129), with consecutive gaps of 0, 0, 4, 2 and 0.

Clustering changes the picture in one detail. Origin-facing work appears in short intense bursts around an external prompt or a manuscript slot, and each burst is followed by a long verification stretch: gap 65 from 12-04 to 12-09 containing the 28-run, then 31 commits after the 12-16 burst with no origin return. The drift reading survives the failure, and the relapse form it takes is burst-then-verification rather than single-return-then-verification.

## Reading (INFERENCE, bounded)

The gate supports one narrow statement about the 5.8 corpus at baseline `34cc90b`: the verified-sub-problem stream dominates commit activity roughly thirteen to one (119 against 9), the longest unbroken verification run is 28 commits, and the founding-scale question returns in bursts. That is the commit-level signature HV-MQ-06's cost-structure reading expects.

The gate does not measure costs, rewards, effort or time. A keyword classifier over subjects can place a step without reading its content, and the 33 neutral commits include synthesis, manuscript and housekeeping steps whose roles differ. The causal claim in HV-MQ-06 stays a hypothesis that needs a different design, for example timing from a preregistration commit to its result commit, or comparing lines that stayed on a founding question with lines that drifted.

## Scope limits

Subject-keyword classifier over commit subjects only; diffs and document bodies are not read. Marker lists came from the lab's own vocabulary (5.8 constitution, `mqr_49_intellectual_essentials_and_research_intent_20261216.md`, `AGENTS.md` founding-question rule) after exploratory inspection of the commit log, so the precommit records the markers, window and criteria in the same session rather than a blind preregistration. `K = 6` is a declared diagnostic threshold and stands without empirical calibration. Neutral commits break verification runs, which under-counts drift. The window covers only the 5.8 era at baseline `34cc90b`; other eras and other labs are out of scope. No weighted score is computed.

## Next direction (prospective subjective V/D/F/I/K, not probabilities)

| Candidate | V | D | F | I | K | reason |
|---|---:|---:|---:|---:|---:|---|
| classification of `research/mqr_58_*.md` note bodies beside commit subjects | .82 | .80 | .80 | .78 | .82 | tests whether the subject classifier matches the documents it summarizes |
| verification-latency measure: commits and days from a preregistration commit to its result commit | .80 | .78 | .84 | .74 | .86 | a direct proxy for the "residue returns quickly" half of HV-MQ-06 |
| align origin-return bursts with owner instruction dates from the chat archive | .84 | .82 | .60 | .80 | .66 | tests whether bursts are prompt-driven |
| apply the same gate to NOMOS and compare the two lab streams | .70 | .74 | .80 | .60 | .78 | needs a shared marker contract; NOMOS already has its own origin-drift gate |
| promote to a new phase or terminology | .20 | .20 | .80 | .15 | .25 | no new scientific authority; hold |

## Reproduction

    python3 -m unittest language/real/experiments/test_hvmq06_program_drift_gate.py
    python3 language/real/experiments/hvmq06_program_drift_gate.py verify \
      --repo . --until 34cc90b --prereg data/mqr_58_hvmq06_program_drift_plan_20261226.json

Python 3.12; standard library only. The verify command exits 1 on the precommitted MISMATCH (6 of 7 matched; E5 failed), and the controls freeze that baseline result.
