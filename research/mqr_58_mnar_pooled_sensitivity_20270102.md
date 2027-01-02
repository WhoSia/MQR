# MQR 5.8 Lane C — Binary MNAR Odds-Ratio Sensitivity: Sharp Stratum Bounds, the Pooled-Table Breach, and an Exact Dominance Breakdown

2027-01-02 · Lane C (multi-objective / Pareto and missing-data / MNAR identification), first 5.8 wave in this lane (board: [docs/RESEARCH_TOPIC_ROTATION.md](../docs/RESEARCH_TOPIC_ROTATION.md)) · base main `8491e58e42c4f847bfddc2837d53b7a430c18cd5`.

Code: [`language/real/experiments/mnar_sensitivity_v58.py`](../language/real/experiments/mnar_sensitivity_v58.py) · controls: [`test_mnar_sensitivity_v58.py`](../language/real/experiments/test_mnar_sensitivity_v58.py) · receipt: [`data/mqr_58_mnar_pooled_sensitivity_20270102.json`](../data/mqr_58_mnar_pooled_sensitivity_20270102.json).

## Wave contract (declared before the numbers)

- **lane** C · **question** under the stratum-conditional marginal sensitivity model MSM(Λ) (Tan 2006; Zhao, Small & Bhattacharya 2019) for a binary outcome with missingness — within each covariate stratum `x` the selection odds ratio `OR_x = odds(R=1|Y=1,x)/odds(R=1|Y=0,x)` lies in `[1/Λ, Λ]` — what is the sharp interval for the marginal prevalence `θ = P(Y=1)`; is the pooled marginal-table shortcut (plugging the pooled missingness `π̄` and complete-case rate `q̄` into the binary sharp-bound formula with the same `Λ`) a valid and sharp bound; and when is an observed complete-case ranking of two arms robust to MSM(Λ)?
- **falsifier** an explicit stratum design and an admissible law (`OR_x ∈ [1/Λ, Λ]` in every stratum) whose `θ` lies outside the pooled interval `[θ⁻(Λ; π̄, q̄), θ⁺(Λ; π̄, q̄)]`; or two arms with `odds(q_a)/odds(q_b) > Λ` while `θ_a⁻(Λ) ≤ θ_b⁺(Λ)`.
- **repair** the stratum-average sharp bound `(1−ρ)[θ_0⁻, θ_0⁺] + ρ[θ_1⁻, θ_1⁺]`, attained by explicit extremal laws (`OR_x = Λ` at `θ_x⁻`, `OR_x = 1/Λ` at `θ_x⁺`); the exact dominance criterion `θ_a⁻(Λ) > θ_b⁺(Λ)` with the breakdown `Λ*` solving the equality exactly.
- **negative_control** `Λ → ∞` collapses both rules to the same Manski bounds exactly; at `Λ = 1` with equal `π` the two rules agree; with `q_0 = q_1` the pooled rule is exact for every `Λ`; extremal laws have `OR = Λ` (lower) and `OR = 1/Λ` (upper) by two derivations; every admissible lattice point lies inside the sharp interval.
- **base_commit** `8491e58e42c4f847bfddc2837d53b7a430c18cd5`.
- Protocol fixed a priori: `X ∈ {0,1}` with known `P(X=1) = ρ`; stratum-observed `π_x = P(R=1|x)`, `q_x = P(Y=1|R=1,x)`; `u_x = P(Y=1,R=0|x) ∈ [0, 1−π_x]`; then `θ_x = π_x q_x + u_x` and `OR_x = q_x(1−π_x−u_x)/((1−q_x) u_x)`. Both MSM inequalities are linear in `u_x` and give `u_x ∈ [q_x(1−π_x)/(Λ(1−q_x)+q_x), Λ q_x(1−π_x)/(Λ q_x+1−q_x)]`. Headline design `ρ = 1/3`, `(π_0, q_0) = (1/10, 1/10)`, `(π_1, q_1) = (9/10, 9/10)`, `Λ = 2`; scans over the tenths grid `π, q ∈ {1/10,…,9/10}` at `ρ = 1/2`. Every probability is an exact `Fraction`; no sampling.

## Result (receipt JSON)

**Sharp stratum bounds and attainment.** For a binary outcome the MSM(Λ) feasible set is the interval `u_x ∈ [u_x⁻, u_x⁺]`, so `θ_x⁻ = π_x q_x + u_x⁻`, `θ_x⁺ = π_x q_x + u_x⁺`, and the marginal interval is the `ρ`-weighted average of the stratum intervals. Extremal laws bind the odds ratio: `OR_x = Λ` at `θ_x⁻` and `OR_x = 1/Λ` at `θ_x⁺` (checked by the 2×2 cross-product and by Bayes' odds ratio). Headline (`Λ = 2`, `ρ = 1/3`):

| stratum | `π_x` | `q_x` | `u_x` interval | `θ_x` interval | `OR` at `θ⁻` / `θ⁺` |
|---|---:|---:|---|---|---|
| x = 0 | 1/10 | 1/10 | [9/190, 9/55] | [109/1900, 191/1100] = [0.0574, 0.1736] | 2 / 1/2 |
| x = 1 | 9/10 | 9/10 | [9/110, 9/95] | [981/1100, 1719/1900] = [0.8918, 0.9047] | 2 / 1/2 |

**Controls hold.** `Λ = 1`: the sharp bound collapses to the weighted complete-case rate `(1−ρ)q_0 + ρq_1 = 11/30`. With equal `π` at `Λ = 1` pooled and stratified coincide (1/2). `Λ → ∞`: pooled limit equals the Manski bound `[83/300, 91/100]` exactly. With `q_0 = q_1` the pooled rule equals the stratified rule (`[5/12, 7/12]` in the control cell); equal-`q` scans give 0 mismatches at every `Λ`. Exhaustive lattice check (below): 0 mismatches.

**Falsified — the pooled marginal-table shortcut is not implied by MSM(Λ), and can be disjoint from the truth.** Headline `Λ = 2` (marginals `π̄ = 11/30`, `q̄ = 83/110`):

| rule | interval | width |
|---|---|---:|
| sharp (stratified average) | [21037/62700, 26167/62700] = [0.3355, 0.4173] | 0.0818 |
| pooled shortcut (`θ±(Λ; π̄, q̄)`) | [9047/13700, 15853/19300] = [0.6604, 0.8214] | 0.1610 |

The two intervals are **disjoint**: both attained endpoints (explicit admissible laws, all `OR_x ∈ {2, 1/2}`) lie below the pooled minimum; gap `P_min − S_min = 0.3248`. Scan of all `9^4 = 6561` tenth-grid designs at `ρ = 1/2` (`invalid` = pooled misses an admissible `θ`; `loose` = pooled strictly contains sharp; `exact` = equal):

| `Λ` | invalid | loose | exact | max invalid gap |
|---:|---:|---:|---:|---:|
| 1 | 5184 | 0 | 1377 | 0.3200 |
| 2 | 5112 | 720 | 729 | 0.2829 |
| 3 | 4892 | 940 | 729 | 0.2479 |
| 5 | 4640 | 1192 | 729 | 0.1964 |
| 10 | 4380 | 1452 | 729 | 0.1300 |
| 100 | 4012 | 1820 | 729 | 0.0206 |

At `Λ = 1` (MAR within strata) pooling already fails in 5184 designs: it returns the pooled complete-case rate `q̄` while the sharp value is `Σ P_x q_x`. For `Λ ≥ 2` the `exact` 729 are precisely the designs with `q_0 = q_1`.

**Pooling map — when does the shortcut survive?** (i) `q_0 = q_1`: exact for every `Λ` (`θ±` are linear in `π` at fixed `q`; 0 mismatches). (ii) `π_0 = π_1`: never invalid — `θ⁺` is concave and `θ⁻` convex in `q`, so by Jensen the pooled interval strictly contains the sharp one whenever `q_0 ≠ q_1` (648 loose / 81 exact of 729; max looseness 0.0919 at `Λ = 2`, 0.1491 at `Λ = 5`). Example `π = 1/2`, `q ∈ {1/10, 9/10}`, `Λ = 2`: sharp [391/836, 445/836] = [0.4677, 0.5323], pooled [5/12, 7/12] = [0.4167, 0.5833] — valid but not sharp (the pooled endpoints are unattainable). (iii) both `π` and `q` differ: invalid is possible; as `Λ → ∞` both rules approach the same Manski bound `[Σ P_x π_x q_x, Σ P_x π_x q_x + 1 − π̄]` and the gap vanishes. The non-collapsibility is visible in the pooled odds ratio: over the admissible set of the headline design it ranges over `[256387/23814, 298966/9963] = [10.77, 30.01]` while every `OR_x ∈ [1/2, 2]`.

**Envelope bound (valid, unattainable).** The naive envelope `[min_x θ_x⁻, max_x θ_x⁺]` for the headline gives `[109/1900, 1719/1900] = [0.0574, 0.9047]` against the sharp `[0.3355, 0.4173]`; its upper end is not attained by any mixture (sharp max 0.4173).

**Cross-lane check (lane E): exhaustive lattice and independent re-derivation.** Toy cell `Λ = 3`, `π = q = 1/2`, grid `d = 8`: 5 lattice points, 3 admissible (`u = 1/8, 2/8, 3/8`), `θ ∈ [3/8, 5/8]` equals the bounds, 0 mismatches between `OR ∈ [1/3, 3]` and `u ∈ [u⁻, u⁺]`. Headline strata on `d = 2090` (both endpoints on the lattice): x0 1882 points, 244 admissible; x1 210 points, 28 admissible; min/max `θ` equal the bounds exactly, 0 mismatches. `OR` from the 2×2 cross-product and by Bayes' rule agree at every lattice point and at both extremal laws.

**Pareto / dominance cross-check — exact breakdown vs naive odds margin.** With MSM(Λ) per arm, `θ_a > θ_b` is robust iff `θ_a⁻(Λ) > θ_b⁺(Λ)`. Arms `A = (π, q) = (1/4, 3/4)` and `B = (1/4, 1/4)`: the exact breakdown is `Λ* = 21/5 = 4.2` (there `θ_A⁻ = θ_B⁺ = 1/2`); dominance holds at `Λ = 4` (57/112 > 55/112) and fails at `Λ = 5` (15/32 < 17/32). The naive odds-margin rule — dominant iff `odds(q_A)/odds(q_B) > Λ`, here 9 — would claim dominance up to `Λ = 9`, overstating the breakdown by `15/7`. Quarter-grid scan (arms with `q_a > q_b`, naive-pass cells): `Λ = 5` → 9 pass, 1 breach; `Λ = 2, 3, 4` → 27, 9, 9 pass, 0 breach. The naive margin is neither an upper nor a lower bound on `Λ*`: among the 14 quarter-grid pairs with rational breakdowns it overstates (`21/5`, `39/7` vs 9) and understates (`33` vs 9) the exact breakdown.

## Prior art and custody

- Tan (2006), *A distributional approach for causal inference using propensity scores*, JASA 101(476):1619–1637, DOI 10.1198/016214506000000023 — marginal sensitivity model; abstract read.
- Rosenbaum (2002), *Observational Studies* (2nd ed.) — odds-ratio bound `Γ` on selection odds; the binary-outcome MSM here is the same one-parameter odds-ratio class. Read only via the secondary descriptions in the sources below.
- Zhao, Small & Bhattacharya (2019), *Sensitivity analysis for inverse probability weighting estimators via the percentile bootstrap*, JRSS-B 81(4):735–761, arXiv:1711.11286 — Definition 3.1 states MSM(Λ) for missing data **for all x, y** (conditional on x); the pooled shortcut breaks exactly this conditionality.
- Dorn & Guo (2023; online 2022), *Sharp sensitivity analysis for inverse propensity weighting via quantile balancing*, JASA 118(544):2645–2657, DOI 10.1080/01621459.2022.2069572 — sharpness of the MSM bound and the worst-case odds-ratio tilting; the binary closed form is the two-point case of their quantile balancing. No new theorem is claimed here.
- Greenland, Robins & Pearl (1999), *Confounding and collapsibility in causal inference*, Statistical Science 14(1):29–46, DOI 10.1214/ss/1009211805 — odds-ratio non-collapsibility (their Table 1: conditional 2.67 vs marginal 2.25); the pooled-table breach is its masking under a selection model.
- Horowitz & Manski (2000), JASA 95(449):77–84, DOI 10.1080/01621459.2000.10473902; Manski (2005), *Partial identification with missing data: concepts and findings*, Int. J. Approx. Reasoning 39(2–3):151–165, DOI 10.1016/j.ijar.2004.10.006; Molinari (2010), *Missing treatments*, JBES 28(1):82–95, DOI 10.1198/jbes.2009.07161 — sharp worst-case bounds with missing data (the `Λ → ∞` control).
- Groenwold, Donders, Roes, Harrell & Moons (2012; online 2011), *Dealing with missing outcome data in randomized trials and observational studies*, Am. J. Epidemiol. 175(3):210–217, DOI 10.1093/aje/kwr302 — non-collapsibility in complete-case analyses with missing outcomes; search excerpt only.

All sources were read from search excerpts/abstracts (and arXiv HTML where available) only; bibliographic fields were checked against Crossref. None is held in Drive, so custody is NOT_HELD and no out-of-repo edits were made. Candidate acquisitions for `00_MISSING_LITERATURE`: Zhao, Small & Bhattacharya (2019) arXiv:1711.11286; Dorn & Guo (2023) DOI 10.1080/01621459.2022.2069572; Greenland, Robins & Pearl (1999) DOI 10.1214/ss/1009211805; Tan (2006) DOI 10.1198/016214506000000023; Horowitz & Manski (2000) DOI 10.1080/01621459.2000.10473902.

## Scope and non-claims

One binary outcome, one binary covariate with known `P(X=x)`, two strata, population (identified-set) bounds with exact `Fraction` arithmetic. The sharp stratum formula is elementary linear programming for a binary outcome and is a specialisation of the MSM literature above — the contribution is the exact pooling breach and its map, the attainment witness and the dominance breakdown comparison, not a new theorem. No claim beyond the binary outcome and the stated two-stratum designs; no claim about covariate-dependent `Λ` (the model here uses one common `Λ`), no claim about finite-sample confidence intervals for the identified set, no claim that pooling is always wrong (exact under equal `q`, valid-but-loose under equal `π`, exact at `Λ → ∞`). No empirical data. `Λ` choice/calibration is out of scope.

Reproduce: `python3 -m unittest language/real/experiments/test_mnar_sensitivity_v58.py` (16 tests, 3.6 s); the full experiments suite ran 605 tests OK (skipped 5), was 589 OK (skipped 5) on `8491e58e`. Receipt regenerated by `python3 language/real/experiments/mnar_sensitivity_v58.py` (≈2.7 s).

## Anti-local-minimum checklist

- Named an assumption that the last repair still rests on? Y — lane B's TV-inflated conformal level rests on known likelihood ratios; the analogue here is that MSM(Λ) holds **within strata** and whether the odds-ratio class survives marginalisation (pooling); the wave tests exactly that closure and its dominance use.
- Would a sharp adversary change a conclusion (not only a constant)? Y — pooling is anti-conservative in a region of designs (headline intervals disjoint, gap 0.3248) and the naive odds-margin dominance rule overstates the exact breakdown (9 vs 21/5); it also switches direction (understates 33 vs 9).
- Is there an unvisited lane with a nondominated candidate? Y — lane C is fresh this wave (first 5.8 lane C experiment); lanes E and F remain unvisited.
- Compared against prior art for the fresh lane? Y — Tan 2006; Rosenbaum 2002; Zhao et al. 2019; Dorn & Guo 2023; Greenland et al. 1999; Horowitz & Manski 2000.
- Testing a claim, not tuning a parameter? Y — falsifier and bounds fixed before computation.
