# MQR 5.8 Lane B — Weighted Split Conformal Under Estimated Likelihood Ratios: Exact Finite-Sample Breach, TV-Gap Bound, and TV-Inflation Repair

2027-01-02 · Lane B (distribution-free / conformal and finite-sample robustness), first 5.8 wave in this lane (board: [docs/RESEARCH_TOPIC_ROTATION.md](../docs/RESEARCH_TOPIC_ROTATION.md)) · base main `cdf3bfcb94f19ea4f0d37115060c3f4b998e60d1`.

Code: [`language/real/experiments/conformal_weight_v58.py`](../language/real/experiments/conformal_weight_v58.py) · controls: [`test_conformal_weight_v58.py`](../language/real/experiments/test_conformal_weight_v58.py) · receipt: [`data/mqr_58_conformal_weight_results_20270102.json`](../data/mqr_58_conformal_weight_results_20270102.json).

## Wave contract (declared before the numbers)

- **lane** B · **question** under covariate shift with a known likelihood ratio `w(x) = dP_test/dP_cal(x)`, weighted split conformal prediction (Tibshirani et al. 2019) covers at least `1 − α` in finite samples; what is the exact finite-sample coverage when the weights actually used are `w̃ ≠ w` — estimated from finite pilot samples, clipped, or shrunk toward uniform — and which finite-sample corrections restore coverage `≥ 1 − α`?
- **falsifier** an exact coverage below `1 − α = 3/4` for any rule with `w̃ ≠ w`, or any cell violating the TV-gap bound `coverage ≥ 1 − α − TV(Q, Q̃)`.
- **repair** TV-inflated level `α − δ` with the exact `δ = TV(Q, Q̃)` (oracle), or `α − δ̄(D) − β` with an exact Clopper–Pearson upper bound `δ̄` on `δ` built from independent pilot counts (oracle-free).
- **negative_control** no-shift split conformal (`r = q`, `w ≡ 1`) and oracle-weighted conformal stay `≥ 1 − α`; the TV-gap bound must hold in every cell; the unweighted rule under shift must fail.
- **base_commit** `cdf3bfcb94f19ea4f0d37115060c3f4b998e60d1`.
- Protocol fixed a priori: `X ∈ {0,1}` with `P_cal(X=1) = 1/4` and `P_test(X=1) = 3/4` (true weight ratio `w(1)/w(0) = 9`); the label `Y ∈ {0,…,23}` is the nonconformity score, `Y|X=0 ~ Unif{0,…,11}`, `Y|X=1 ~ Unif{12,…,23}`, same conditional law under test; `n = 24` calibration points; `α = 1/4`. With weight ratio `ρ = w̃(1)/w̃(0)` (weights matter only up to scale), the weighted set at `x` contains `y` iff `(Σ_i w̃(X_i) 1{Y_i ≥ y} + w̃(x)) / (Σ_i w̃(X_i) + w̃(x)) > α`. Every probability is an exact `Fraction` summed over integer multinomial counts; no sampling.

## Result (receipt JSON)

**Controls hold.** Oracle weights under shift: **0.833455 ≥ 0.75**. No-shift unweighted (`r = q = 1/4`, `w ≡ 1`): **0.777916 ≥ 0.75**. Unweighted under shift: **0.380118 < 0.75** (the shift is real and needs weights). The TV-gap bound `coverage ≥ 1 − α − δ` holds in every cell below (minimum slack over the whole TV-ball sweep: **0.083455**).

**Falsified — weight error breaks the finite-sample guarantee.** Exact coverage `α = 1/4`, `n = 24` (ratio `ρ`, TV gap `δ = TV(Q, Q̃)`, bound `1 − α − δ`):

| family | setting | ρ | δ | coverage | bound | breach? |
|---|---|---:|---:|---:|---:|---|
| clip cap `M` | `M = 1/3` (= unweighted) | 1 | 0.5000 | 0.3801 | 0.2500 | yes |
| | `M = 2/3` | 2 | 0.3500 | 0.6212 | 0.4000 | yes |
| | `M = 1` | 3 | 0.2500 | **0.7157** | 0.5000 | yes |
| | `M = 4/3` | 4 | 0.1786 | 0.7618 | 0.5714 | no |
| | `M = 2` | 6 | 0.0833 | 0.8082 | 0.6667 | no |
| | `M = 3` (= oracle) | 9 | 0.0000 | 0.8335 | 0.7500 | no |
| mixture `λ` (`w̃ = (1−λ) + λw`) | `λ = 1/2` | 3 | 0.2500 | **0.7157** | 0.5000 | yes |
| | `λ = 5/8` | 27/7 | 0.1875 | 0.7618 | 0.5625 | no |
| | `λ = 7/8` | 33/5 | 0.0625 | 0.8082 | 0.6875 | no |
| split pilot `s` (Jeffreys plug-in) | `s = 2` | — | — | **0.7026** | — | yes |
| | `s = 3` | — | — | **0.7354** | — | yes |
| | `s = 4` | — | — | 0.7589 | — | no |
| | `s = 8` | — | — | 0.7949 | — | no |
| | `s = 16` | — | — | 0.8183 | — | no |
| in-sample plug-in, `s = 8` | `q̂` from the calibration X's | — | — | 0.8253 | — | no |

- **Clipping / shrinkage:** coverage falls monotonically with `δ` and crosses below `0.75` once `δ > ~0.19` (cap `1`, ratio 3; mixture `λ = 1/2`). Weight clipping and shrinkage toward uniform are heuristic stabilizers: neither has a guarantee, and both breach at aggressive settings.
- **Estimated weights from finite pilots (sample-split, Jeffreys-smoothed):** pilot sizes 2 and 3 breach (`0.7026`, `0.7354`); sizes 4–16 stay above `0.75` here because this cell's oracle slack is `0.083` and finite-sample estimation noise at these sizes (`δ` typically 0.05–0.15) mostly erodes slack rather than the guarantee. Cross-fitting removes the dependence but not the finite-sample error, so it is **not provably valid**. In-sample (`q̂` from the calibration covariates themselves, self-normalising) gave 0.8253 at pilot 8 — slightly *higher* than sample-split (0.7949) in this cell; sample splitting is not uniformly better, and neither is licensed.
- **TV ball worst case (adversarial target law on the grid `t = i/48` over `P̃(X=1)`):** coverage stays `≥ 0.75` until `δ* = 10/48 = 0.2083` (coverage `0.7386`) and falls to `0.3801` at `δ = 0.5`. The closed-form bound `1 − α − δ` is valid but loose here (its gap to the achieved coverage ranges 0.08–0.35): the actual crossing happens at `δ ≈ 0.2`, not at `δ = 0`.

**Repaired (provably valid, verified exactly).** *TV-inflated level*: run weighted conformal with `w̃` at level `α′ = α − δ`, `δ = TV(Q, Q̃)` (with `w̃` normalised so that `E_P w̃ = 1`, i.e. `Q̃ = w̃·P`). Proof: under `Pⁿ ⊗ Q̃` the scores are weighted-exchangeable with weight `w̃`, so the weighted conformal coverage is `≥ 1 − α′` (Tibshirani et al. 2019, Thm 2); and `TV(Pⁿ⊗Q, Pⁿ⊗Q̃) = TV(Q, Q̃) = δ`, so coverage under the true `Pⁿ⊗Q` is `≥ 1 − α′ − δ = 1 − α`. Exact checks at `α = 1/4`: `clip 4/3` (δ 0.1786 → α′ 1/14) 0.9979; `clip 3/2` (δ 0.15 → α′ 0.10) 0.9467; `clip 2` (δ 1/12 → α′ 1/6) 0.9041; `mix 5/8` (δ 0.1875 → α′ 0.0625) 0.9998; `mix 6/8` (δ 0.125 → α′ 0.125) 0.9189; `mix 7/8` (δ 0.0625 → α′ 0.1875) 0.8924 — all `≥ 0.75`.

*Oracle-free finite-sample version*: with independent pilot counts `K_q ~ Bin(n₂, q)` (calibration covariates) and `K_r ~ Bin(m, r)` (unlabelled test covariates), let `δ̄(D)` be the max of `|r′ − f(q′)|` over the exact Clopper–Pearson rectangle `(q′, r′)` at level `1 − β` (rational grid `j/200`, `β = 1/20`) and set `α′(D) = α − δ̄(D) − β`. On the rectangle event (probability `≥ 1 − β`), coverage is `≥ 1 − α′ − δ ≥ 1 − α + β`, so overall coverage is `≥ (1 − β)(1 − α + β) ≥ 1 − α`. Exact enumeration over pilot and calibration draws: `α = 1/4`, pilot 16 → coverage **1.0**, but **vacuous (full set) in 100%** of draws; `α = 1/2`, pilot 24 → coverage **0.9918**, vacuous 44.5%; `α = 1/2`, pilot 32 → coverage **0.9772**, vacuous 12.4%. The provable oracle-free repair is valid but pays for it: at `α = 1/4` a 95% confidence rectangle from 16+16 pilots is wider than the error budget, so the level collapses to zero. The honest price statement: with `δ̄` from Clopper–Pearson, non-vacuous use at `α = 1/4` needs pilot sizes of order 10² (the vacuous fraction is a property of the pilot law only; no coverage sum needed to count it).

**Cross-lane check (lane D — multiple targets on one calibration set).** In a separate 3-level cell (`K = 3`, `n = 8`, `α = 1/4`, `P_0 = (1/6, 1/2, 1/3)`, `P_1 = (1, 0, 0)`, oracle weights) the exact marginal coverage is 0.8606 `≥ 0.75`, but two independent test points on one calibration set are both covered only with probability `E[c(D)²] = 0.7467 < 0.75`. Running each at the Bonferroni level `α/2 = 1/8` gives marginal 0.9305 and simultaneous 0.8709 `≥ 0.75`. Marginal weighted-conformal validity does not survive multiplicity without a level correction (lane D; exact enumeration over the 165 positive count cells of the 4-category lattice).

**Heuristic vs provable, kept apart.** Provable finite-sample: oracle weights (Tibshirani 2019); TV-inflated `α − δ`; data-driven `α − δ̄ − β`. Heuristic only: weight clipping, shrinkage toward uniform, tempered/power weights, sample-split or in-sample plug-in density ratios, cross-fitting by itself.

## Prior art and custody

- Tibshirani, Barber, Candès & Ramdas (2019), *Conformal Prediction Under Covariate Shift*, NeurIPS 2019, arXiv:1904.06019 — weighted conformal, Cor. 1, Thm 2 (weighted exchangeability); read in arXiv HTML.
- Lei & Candès (2021), *Conformal Inference of Counterfactuals and Individual Treatment Effects*, JRSS-B 83(5):911–938, arXiv:2006.06138, Prop. 1 — with `ŵ ≠ w`, `Δ_w = (1/2) E_P|ŵ − w|` and coverage `≥ 1 − α − Δ_w`; read in arXiv HTML. Our `δ = TV(Q, Q̃)` is the self-normalised form of `Δ_w` (`Q̃ = w̃P/E_P w̃`), so the TV-gap bound verified here is their Prop. 1 applied to the normalised weights; no new theorem is claimed.
- Barber, Candès, Ramdas & Tibshirani (2023), *Conformal Prediction Beyond Exchangeability*, Ann. Statist. 51(2):816–845, arXiv:2202.13415 — coverage gap bounded by weighted total-variation terms (Thm 2); read in search excerpt/project Euclid text. The bound verified here is the likelihood-ratio specialisation, derived directly by coupling `Pⁿ⊗Q̃` and `Pⁿ⊗Q`.
- Wang & Goel (2026), *Weight Clipping for Robust Conformal Inference under Unbounded Covariate Shifts*, arXiv:2605.02072 — CLISF clipped density-ratio fitting and CWCP, inflation by an estimated clipping bias `Δ_B = E_P[(w* − B)^+]` plus a finite-sample error `ε`; abstract and Theorems 3.4, 4.1, 4.4 in arXiv HTML. Our clipping table and inflation are the exact discrete counterpart; their bound uses the un-normalised weight L1 bias, ours the normalised TV gap.
- Pournaderi (2026), *Sharp training-conditional coverage for conformal prediction under covariate shift*, arXiv:2609.33456 — training-conditional (PAC) coverage with estimated ratios and a discrepancy/TV inflation; abstract and introduction read. Pournaderi (2026), arXiv:2611.20052 — asymptotic process limits with estimated weights; search excerpt only.
- Moussa (2026), *Auditing conformal prediction under distribution shift*, Int. J. Data Sci. Anal., DOI 10.1007/s41060-026-01363-8 — Prop. 1 restates the `1 − α − (1/2)E_P|w − w̃|` validity gap for any fixed set; search excerpt only.
- Yang, Kuchibhotla & Tchetgen Tchetgen (2024), JRSS-B 86(4):943–965, arXiv:2203.01761 — doubly robust calibration under covariate shift (asymptotic); search excerpt only.
- Li (2026), Zenodo DOI 10.5281/zenodo.23590547 — robust WCP under estimated density ratios with a χ² tilt-error ambiguity set; search snippet only (page returned HTTP 403, not read).

All sources were read from arXiv HTML/abstracts/search excerpts only; none is held in Drive, so custody is NOT_HELD and no out-of-repo edits were made this run. Candidate acquisitions for `00_MISSING_LITERATURE`: Lei & Candès (2021) arXiv:2006.06138; Wang & Goel (2026) arXiv:2605.02072; Pournaderi (2026) arXiv:2609.33456; Tibshirani et al. (2019) arXiv:1904.06019.

## Scope and non-claims

Binary covariate `X`, one 24-level discrete score, one shift (`q = 1/4 → r = 3/4`), one calibration size (`n = 24`), `α = 1/4` (and `α = 1/2` for the data-driven repair demo); the general statements (weighted-exchangeability coverage, TV gap, TV inflation) are not restricted to this grid, only the numbers are. No claim that the 3-level cell or the pilot sizes generalise; no claim of tightness of the TV bound (it is loose by 0.08–0.35 here); no claim that clipping is always bad (it did not breach at caps ≥ 4/3 in this cell) nor that cross-fitting helps or hurts in general. No empirical data, no new theorem, no novelty claim. The oracle-free repair's vacuity at `α = 1/4`, pilot 16 is reported as a finding, not hidden.

Reproduce: `python3 -m unittest language/real/experiments/test_conformal_weight_v58.py` (14 tests); full experiments suite 589 tests OK (skipped 5), was 575 OK (skipped 5) on `cdf3bfcb`. Receipt regenerated by `python3 language/real/experiments/conformal_weight_v58.py` (≈2.8 s).

## Anti-local-minimum checklist

- Named an assumption that the last repair still rests on? Y — lane D's stopped e-BH rests on a global e-process; the analogous premise here is that the likelihood ratio is known exactly, and the wave tests precisely that premise.
- Would a sharp adversary change a conclusion? Y — clipping, shrinkage, small pilots and the TV-ball worst case all breach 0.75.
- Is there an unvisited lane with a nondominated candidate? Y — lane C (Pareto / missing-data identification) is still unvisited; lane B was fresh this wave.
- Compared against prior art for the fresh lane? Y — Tibshirani et al. 2019; Lei & Candès 2021; Barber et al. 2023; Wang & Goel 2026; Pournaderi 2026; Moussa 2026.
- Testing a claim, not tuning a parameter? Y — falsifier and bound fixed before computation.
