# MQR 5.8 — Intrinsic-Profile Freedom and the Limits of Waveform Access

2026-12-25 · Research continuation, OPEN. AI-assisted research through the authorized WhoSia account; no historical authorship claim.

Base: main `c003a1c` (after [`mqr_58_waveform_cumulant_access_20261225.md`](mqr_58_waveform_cumulant_access_20261225.md) and the frequency-access witness it reproduces). Precommit: [`data/mqr_58_intrinsic_profile_nonidentifiability_plan_20261225.json`](../data/mqr_58_intrinsic_profile_nonidentifiability_plan_20261225.json). Receipt: [`data/mqr_58_intrinsic_profile_results_20261225.json`](../data/mqr_58_intrinsic_profile_results_20261225.json). Script: [`language/real/experiments/intrinsic_profile_access_v58.py`](../language/real/experiments/intrinsic_profile_access_v58.py).

## Question and boundary

The preceding file left one explicit gap: if the intrinsic cumulants at every order are free functions of frequency, no fixed finite list of profile moments identifies A by itself, and "the general finite-order existence argument is not proved and remains open." This file closes that gap for the constructed model, asks what a bounded-cumulant assumption buys in its place, and states the assumption under which identification follows from a single cumulant order. Same constructed setup: x(f) = (81 MHz/f)², W = A x², Drake (1971) p.76 kernel h(t) = (2t/W²) exp(−√2 t/W) with u = √2 t/W; the observed waveform at frequency f is the intrinsic profile P_f convolved with D(A x²). It is not a reconstruction of any observation and the original data are not held. (Corrected 2026-12-26: the 2026-12-25 text used u = √(2t/W); see [mqr_58_eq1_kernel_correction_20261226.md](mqr_58_eq1_kernel_correction_20261226.md).)

## Model (constructed; not physical validation)

Cumulants of an independent sum add. The Drake kernel (x = √2 t/W ~ Gamma(2,1) with density x exp(−x)) has exact raw moments E[t^k] = (W/√2)^k (k+1)!, hence cumulants κ_n(D_W) = a_n W^n with a_n = 2^{1−n/2}(n−1)! = √2, 1, √2, 3, 6√2, 30 for n = 1..6 (exact values in Q(√2); composite Simpson quadrature in u over [0,80] agrees to a maximum relative error of 2.9e−13). So with intrinsic cumulants κ_n^I(f):

    κ_n^obs(f) = κ_n^I(f) + a_n A^n x(f)^{2n},   n ≥ 2,

and κ_1^obs(f) = μ(f) + √2 A x(f)². The mean (arrival time) is free at every frequency and is not used below.

## Proposition 1 — re-factorization symmetry (FACT: algebraic; COMPUTATIONAL witness)

For any A, A′ > 0, any frequency set F, and any profile family {Q_f}, set the true intrinsic profile P_f = Q_f ∗ D(A′ x²) and the rival intrinsic profile P′_f = Q_f ∗ D(A x²). Then both are proper probability distributions on [0, ∞), and at every f the observed waveform is identical:

    P_f ∗ D(A x²) = Q_f ∗ D(A′ x²) ∗ D(A x²) = Q_f ∗ D(A x²) ∗ D(A′ x²) = P′_f ∗ D(A′ x²).

The identity is at the level of the whole distribution, not a finite moment list, so every cumulant of every order agrees. Consequence: with an unconstrained frequency-dependent intrinsic profile, the observed waveform at any number of frequencies does not identify A. Data measure only the combined amplitude a_n(A^n + A′^n) x^{2n} when Q_f is frequency-independent; the split between "intrinsic" and "propagation" is a factorization convention, not an observable.

Executed witness (corrected 2026-12-26; A = 0.10, A′ = 0.05, Q_f = δ_0, frequencies 80.5, 81.5, 60, 40 MHz). Observed cumulants κ_1..κ_4: 0.217452, 0.0131348, 0.00171371, 0.000351946 at 80.5 MHz; 0.206974, 0.0118995, 0.00147773, 0.000288861 at 81.5 MHz; 0.704598, 0.137905, 0.0583006, 0.0387963 at 60 MHz; 3.56703, 3.53436, 7.56428, 25.4830 at 40 MHz. Quadrature moments of the two-kernel sum match the analytic κ_n = a_n(A^n + A′^n)x^{2n} to a maximum relative error of 1.3e−11, with mass error ≤ 6.2e−14. With a zero-mean symmetric two-point core Q (variance 0.25) the observed cumulants shift by exactly (0, 0.25, 0, −0.125) at every frequency and the match persists (same tolerance); the intrinsic profiles remain valid and differ from each other at every frequency because A ≠ A′.

## Proposition 2 — bounded-cumulant partial identification (FACT: inequality; COMPUTATIONAL witness)

Suppose the intrinsic cumulant of order n is known only to lie in an interval of diameter W_n at each frequency (for the variance n = 2, κ_2^I ≥ 0 makes the interval one-sided). Let f_L < f_H so that Δ_n = x(f_L)^{2n} − x(f_H)^{2n} > 0. The two-frequency contrast D_n = κ_n^obs(f_L) − κ_n^obs(f_H) satisfies

    D_n = [κ_n^I(f_L) − κ_n^I(f_H)] + a_n A^n Δ_n,   |κ_n^I(f_L) − κ_n^I(f_H)| ≤ W_n,

so the data confine A^n to an interval of length 2W_n/(a_n Δ_n). Two candidate values A and A′ are separable from order n at this pair exactly when

    a_n |A^n − A′^n| Δ_n  >  2 W_n,

and the bound is tight: with allowed interval [m⁻, m⁺] of diameter W_n = m⁺ − m⁻, true κ_n^I = (m⁺, m⁻) and rival κ_n^I = (m⁻, m⁺) match the same contrast (for n = 2 the interval is [0, M]). Thus frequency-invariance (W_n = 0) is the special case that turns partial identification into a point; any nonzero bound leaves a finite resolution only.

Executed adversarial witness (order n = 2, 80.5 and 81.5 MHz, A = 0.10, A′ = 0.11, intrinsic variances in [0, M] with M = 0.000103763): true variances (M, 0) and rival (0, M) give the identical observed variance contrast 0.00109198195732244 (difference 0.0); the feasible A² interval is [0.0100, 0.0121], length 0.0021 = 2M/(a_2 Δ_2) exactly, and A′² is its upper endpoint. Selected separation thresholds W_n* (corrected 2026-12-26) for A = 0.10 against A′ = 0.05 (unit of each κ_n):

| Pair (MHz) | n = 2 | n = 3 | n = 4 |
|---|---:|---:|---:|
| 80.5, 81.5 | 0.00037058 | 9.1768e−5 | 2.7832e−5 |
| 60, 81.5 | 0.037802 | 0.022098 | 0.016989 |
| 40, 81.5 | 1.0567 | 2.9411 | 11.242 |
| 40, 160 | 1.0603 | 2.9417 | 11.243 |

Sensitivities a_n Δ_n at (80.5, 81.5) MHz are 0.098822 (n = 2), 0.20976 (n = 3), 0.59375 (n = 4); the A-interval length at A = 0.10 per unit W_n is 101.19, 317.83, 842.11. Cross-order comparison of these numbers is not unit-commensurable: a bound W_n on a higher cumulant is a different physical statement than a bound on the variance, so the table is a sensitivity, not a ranking.

## Proposition 3 — one invariant order, or one known value, suffices (COMPUTATIONAL)

If for one order n ∈ {2, 3, 4} the intrinsic cumulant is common across frequencies (κ_n^I(f) = K_n, with all other intrinsic cumulants free), the difference of observed κ_n at two frequencies cancels K_n and gives A^n = Δκ_n^obs/(a_n Δ_n). With a known intrinsic third cumulant of 0 (symmetric profile), one frequency already gives A = (κ_3^obs/(√2 x⁶))^{1/3}. Executed: recovering A = 0.10 from the 80.5–81.5 MHz difference succeeds at n = 2, 3, 4 and from each of 80.5, 81.5, 60, 40 MHz singly under symmetric intrinsic profile, maximum relative error 1.4e−16.

## Combined access ladder (extends L1–L4 of the preceding file)

| Assumption on the intrinsic profile | What identification follows |
|---|---|
| none (κ_n^I(f) free at every order) | A not identified, even from the full waveform at every frequency (Proposition 1) |
| one order n ≥ 2 common across frequencies | A from two frequencies, difference of κ_n^obs (Proposition 3) |
| κ_3^I = 0 at every frequency (symmetry), variance free | A from one frequency (L4) |
| κ_n^I bounded with diameter W_n | A^n confined to interval of length 2W_n/(a_n Δ_n); separation iff a_n|A^n−A′^n|Δ_n > 2W_n (Proposition 2) |
| all intrinsic cumulants fixed and known | A from one frequency at any order with a_n ≠ 0 |

## Interpretation (INFERENCE, bounded)

What the waveform carries about A is not the number or order of moments read off it. It is a constraint on the intrinsic profile: a shared value across frequencies, a known symmetry value, or a bounded range. With no such constraint the model has an exact re-factorization symmetry — the propagation kernel can be exchanged with an equal-scaling piece of the intrinsic profile — and no amount of extra moments, or the whole distribution, breaks it. This matches the multi-frequency literature's finding at the level of a proof rather than a fit: the intra-band degeneracy of dispersion delay and scattering tail (Vohl, Oswald & Keith 2026, arXiv:2612.11090) generalizes here to a frequency-dependent intrinsic profile that mimics part of the propagation law A x². Bounded cumulants convert "unidentified" into a quantitative partial identification, which is the honest form of the claim when profile assumptions are only order-of-magnitude.

## Scope limits

Constructed additive-cumulant model; the Drake kernel and δ = 4 scaling are historical motivation, not verified physics; both models attribute the same Drake functional form to propagation; intrinsic profiles are chosen, not observed; the bounded result is a two-frequency contrast bound, not an optimal multi-frequency or full-shape estimator; cross-order comparison of W_n is not commensurable; exact cumulant identities for n ≥ 5 are recorded but not numerically witnessed by convolution; no original observational data were used. No general theorem beyond Propositions 1–3, no novelty claim, no physical validation and no phase promotion.

## Next direction (prospective subjective V/D/F/I/K, not probabilities)

| Candidate | V | D | F | I | K | reason |
|---|---:|---:|---:|---:|---:|---|
| test the re-factorization symmetry against an intrinsic profile constrained to a parametric family (e.g. one width scaling exponent β) | .84 | .82 | .75 | .82 | .76 | turns "free vs fixed" into a quantitative trade-off between profile family and A identification |
| read Vohl, Oswald & Keith (2026) and Bathula et al. (2026) to compare their simultaneous fits with Propositions 1–3 | .86 | .80 | .55 | .80 | .58 | prior art is not held; source custody missing |
| multi-frequency telescoping bound for bounded cumulants (optimal weighting across >2 frequencies) | .78 | .74 | .78 | .74 | .80 | sharpens Proposition 2 but is an estimator problem, not an identification gate |
| fit real multi-frequency pulse profiles | .80 | .75 | .30 | .50 | .30 | data not held in this session |
| promote to a new generation or terminology | .20 | .20 | .80 | .15 | .25 | no new scientific authority; hold |

## Reproduction

    python3 language/real/experiments/intrinsic_profile_access_v58.py > data/mqr_58_intrinsic_profile_results_20261225.json

Python 3.12; standard library only.
