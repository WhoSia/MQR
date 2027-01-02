# MQR Research Topic Rotation Guide — Depth + Diverse Topic Rotation

Status: LIVE GUIDANCE (owner direction, 2027-01-02). Pointer row: `doctrine/CURRENT.md`.

Owner direction (2027-01-02 KST): go deep on every wave, and keep rotating the topic lane so that depth never hardens into a local minimum. One rule, one live location: this file.

## Topic lanes (rotation board)

| Lane | Name | Typical falsifier / repair |
|---|---|---|
| A | Sequential / anytime-valid inference and e-processes | optional stopping, e-values, confidence sequences |
| B | Distribution-free / conformal and finite-sample robustness | conformal coverage, exchangeability breaks, rank tests |
| C | Multi-objective / Pareto and missing-data / MNAR identification | sharp bounds, sensitivity, selection mechanisms |
| D | Adaptive stopping / FDR and selective inference | e-BH vs BH under stopping, post-selection coverage |
| E | Real-language / cross-domain numerical verification and negative controls | exact re-derivation, concordance, quadrature vs simulation |
| F | Mathematical counterexample hunting | minimal exact counterexamples to stated claims |

## Wave contract (declare before results)

Every substantive wave declares in its research note, before the result:
`lane` (A–F) · `question` · `falsifier` (explicit number or threshold) · `repair` (what would fix a breach) · `negative_control` · `base_commit`.
The receipt JSON carries the same fields plus exact test counts before and after.

## Rotation rule

- Same lane at most **2 consecutive deep waves**. A third needs the anti-local-minimum checklist below and a recorded V/D/F/I/K reason why that lane is still the best next wave.
- Every wave includes at least one **cross-lane check** (usually lane E: exact arithmetic, independent re-derivation, or a control that must fail).
- At least once per **4 deep waves**, open a **fresh lane** with no prior MQR experiment (first wave = exact derivation + controlled computation + negative control).
- Pivot to a fresh lane when any trigger fires:
  1. Two consecutive waves only re-tune parameters (c, lambda, seed) of the same statistic.
  2. The next question is "tune X" instead of "which assumption fails".
  3. The repair already has a valid theorem; what remains are vignettes.
  4. Three consecutive waves touch the same code module.
  5. Another lane's candidate Pareto-dominates the same-lane candidate on V/D/F/I/K.
- A lane may be parked with a one-line reason; parked lanes stay on the board.

## Anti-local-minimum checklist (answer Y/N in the wave note)

- [ ] Named an assumption that the last repair still rests on?
- [ ] Would a sharp adversary change a conclusion (not only a constant)?
- [ ] Is there an unvisited lane with a nondominated candidate?
- [ ] Compared against prior art for the fresh lane (literature-first policy)?
- [ ] Testing a claim, not tuning a parameter?

## Minimum falsification / negative-control bar (per wave)

1. Falsifiable question and explicit falsifier written before the result.
2. Analytical derivation (exact law or bound); exact rational arithmetic where feasible; floats labeled as such.
3. One control that must fail (e.g. an invalid baseline exceeding alpha) and one that must hold (repaired procedure <= alpha).
4. Honest verdict — falsified / repaired / confirmed / partial — with scope and non-claims.
5. Receipt JSON + unittest control file; exact test counts before and after.
6. Cleanup: no scratch files left in the tree.

## Board record (append newest first)

| Date | Wave | Lane | Question | Verdict | Note |
|---|---|---|---|---|---|
| 2027-01-02 | Q473 | F | minimal exact counterexamples to two evidence-combination claims: stratum pooling (Simpson) with 8/9-person tie and reversal witnesses, bias repair, and conjunctive likelihood ratios (4-atom support, unique 8-count law, Frechet guarantee) | falsified + repaired | `research/mqr_58_minimal_evidence_counterexamples_20270102.md` |
| 2027-01-02 | Q470 | C | binary MNAR odds-ratio sensitivity: sharp stratum bounds, pooled marginal-table shortcut breach, exact dominance breakdown | falsified + repaired | `research/mqr_58_mnar_pooled_sensitivity_20270102.md` |
| 2027-01-02 | Q467 | B | weighted split conformal under estimated, clipped or shrunk likelihood ratios: exact finite-sample coverage, TV-gap bound, TV-inflation repair | falsified + repaired | `research/mqr_58_conformal_weight_shift_20270102.md` |
| 2027-01-02 | Q461 | D | BH under optional stopping vs e-BH at a stopping time; running-max and staggered local-filtration boundaries | falsified + repaired | `research/mqr_58_fdr_optional_stopping_20270102.md` |
| 2027-01-01 | Q441 | A | studentized gap e-process t-null breach; capped-F repair | falsified + repaired | `research/mqr_58_eprocess_gap_studentized_20270102.md` |

## Machine-readable board

```json
{"schema":"mqr.topic-rotation/v1","lanes":["A","B","C","D","E","F"],
 "max_consecutive_deep_waves_per_lane":2,"fresh_lane_every":4,
 "wave_fields":["lane","question","falsifier","repair","negative_control","base_commit"]}
```
