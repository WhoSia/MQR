# MQR 5.8 — Correction of the Drake (1971) Eq. (1) Kernel Reading and the 5.8 Moment Coefficients

2026-12-26 · Correction record, OPEN. AI-assisted research through the authorized WhoSia account; no historical authorship claim.

Base: main `2c046f308dd9ca579db01fff125ebd223405a65b`. This record corrects the delay-kernel reading used in [`mqr_58_frequency_access_noise_witness_20261224.md`](mqr_58_frequency_access_noise_witness_20261224.md), [`mqr_58_waveform_cumulant_access_20261225.md`](mqr_58_waveform_cumulant_access_20261225.md), [`mqr_58_intrinsic_profile_nonidentifiability_20261225.md`](mqr_58_intrinsic_profile_nonidentifiability_20261225.md), their scripts and receipts, and the pulsar paragraph of [`manuscripts/MQR_The_Generative_Role_of_Theory_argument_draft.md`](manuscripts/MQR_The_Generative_Role_of_Theory_argument_draft.md).

## What is corrected

The 2026-12-24/25 MQR 5.8 records read the Drake (1971) p.76 delay kernel as h(t) ∝ u exp(-u) with u = sqrt(2t/W), a square root over the whole 2t/W. The printed equation (Drake 1971, Eq. (1), p.76) is

    x exp(-x) (x ≥ 0), where x = √2 Δt/W,

with the radical bar over 2 only. Rankin, Comella, Craft, Richards, Campbell & Counselman (1970), *ApJ* 162, 707–725 (DOI 10.1086/150703), the original source of Eq. (1), writes the same definition ("x = 2^1/2 Δt/W"; its Fig. 6 caption adds W = 0.85 (196.5/f)^4 msec) and reports W(81.5 MHz) = 0.029 s with R = 1.7 kpc and θ = 1.1×10^-6 rad.

Normalizing in Δt: with x = √2 t/W, dt = (W/√2) dx and ∫_0^∞ x e^-x dx = 1, so

    h(t) = (√2/W) x e^-x = (2t/W²) e^(−√2 t/W),   t ≥ 0,

and x ~ Gamma(shape 2, scale 1) with density x e^-x. The old reading u = sqrt(2t/W) gave u ~ Gamma(3,1) with density u² e^-u/2 and h(t) = u e^-u/(2W), a different, heavier-tailed stretched-exponential distribution. This correction is a reading of the printed equation and its stated source, not a new physical claim.

## Independent derivation (FACT)

- Raw moments: E[t^k] = (W/√2)^k (k+1)!; for k = 1..4: √2 W, 3 W², 6√2 W³, 30 W⁴.
- Central moments: Var = W², μ3 = √2 W³, μ4 = 6 W⁴.
- Cumulants: κ_n(D_W) = a_n W^n with a_n = 2^(1−n/2)(n−1)! for n ≥ 1; a_1..a_6 = √2, 1, √2, 3, 6√2, 30.
- Mode: W/√2 ≈ 0.707107 W (x = 1). Skewness γ1 = √2 ≈ 1.414214; excess kurtosis γ2 = κ4/σ⁴ = 3.
- Characteristic function: φ(s) = (1 − i s W/√2)^(−2); upper tail h(t) ∝ exp(−√2 t/W).

Checks executed independently (Python 3.12; `scipy.integrate.quad` and composite Simpson):

1. `quad` on h(t) directly in t at W = 1 reproduces E[t^k] for k = 0..4 to ≤ 2.2e−16 relative; Var = 1, μ3 = √2, μ4 = 6, κ4 = 3 to 14 digits; φ(s) at s = 0.5, 1, 2 agrees with the closed form to 12 decimals; numerical mode 0.7071067.
2. Composite Simpson in x over [0, 80] (400,000 intervals, the repository script convention) reproduces the W = 1 cumulants to maximum relative error 5.7e−13.
3. Scaling at W = 0.1, 1, 10: mean/(√2 W) and Var/W² are 1 within 1.1e−15.
4. The 1,000,000-interval Simpson table in t over [0, 800 W] (the walkthrough recipe in the frequency-access record) gives area, mean, variance matching W = 0.1, 1, 10 to maximum relative error 1.7e−13.
5. Old-reading moments (u = sqrt(2t/W)) reproduce E[t] = 6W, E[t²] = 90W², E[t³] = 2520W³, E[t⁴] = 113400W⁴ from (W/2)^k (2k+2)!/2, confirming that the superseded numbers were computed consistently from the misread kernel.

## Old vs corrected

| Quantity | Old (misread u = sqrt(2t/W), Gamma(3,1)) | Corrected (x = √2 Δt/W, Gamma(2,1)) |
|---|---|---|
| Density h(t) | u e^-u/(2W) | (2t/W²) e^(−√2 t/W) = (√2/W) x e^-x |
| Raw moments E[t^k] | (W/2)^k (2k+2)!/2 | (W/√2)^k (k+1)! |
| E[t], E[t²], E[t³], E[t⁴] | 6W, 90W², 2520W³, 113400W⁴ | √2W, 3W², 6√2W³, 30W⁴ |
| Mode | W/2 | W/√2 |
| Variance | 54W² (sd 7.348W) | W² (sd W) |
| μ3 = κ3 | 1332W³ | √2 W³ |
| μ4 | 68472W⁴ | 6 W⁴ |
| κ4 | 59724W⁴ | 3 W⁴ |
| Skewness / excess kurtosis | 3.356708 / 20.48148 | √2 / 3 |
| a_n = κ_n/W^n, n = 1..6 | 6, 54, 1332, 59724, 4107024, 395027280 | √2, 1, √2, 3, 6√2, 30 |
| Tail | exp(−√(2t/W)) | exp(−√2 t/W) |
| Frequency-access centroid | B + 6A | B + √2 A |
| Frequency-access variance | q + 54A² x⁴ | q + A² x⁴ |
| Two-moment counterexample | B′ = 0.5, q′ = 1+0.405 x⁴ | B′ = 0.2707106781, q′ = 1+0.0075 x⁴ |
| Third cumulant | c(f) + 1332A³x⁶ | c(f) + √2 A³x⁶ |
| Fourth-cumulant scattering share | 59724 A⁴ x⁸ | 3 A⁴ x⁸ |

## What changes and what survives

- **Frequency-access design, covariance, crossover and calibration sections** (frequency-access record): untouched; they do not use the broadening kernel.
- **Convolution model** (constructed): centroid a+bx+(B+√2A)x² and variance q+A²x⁴. Centroids alone still cannot separate B and A; two variances still identify A ≥ 0 when q is common; three centroids still identify a, b, B. The counterexample with free q(f) survives with B′ = 0.2+√2(0.1−0.05) = 0.2707106781 and q′(f) = 1+0.0075x⁴ > 0.
- **Third cumulant** (constructed): κ3,obs(f) = c(f) + √2 A³ x⁶. Cases L1–L4 keep their structure; the free-c(f) three-moment counterexample persists with c′(f) = √2(A³−A′³)x⁶ and updated two-point probabilities.
- **Intrinsic-profile record**: the re-factorization symmetry (Proposition 1), the bounded-cumulant interval inequality a_n|A^n−A′^n|Δ_n > 2W_n (Proposition 2) and single-order recovery (Proposition 3) are unchanged in statement; only a_n, the executed cumulants and the separation thresholds change (n = 2 thresholds divide by 54, n = 3 by 1332/√2 ≈ 941.9, n = 4 by 59724/3 = 19908). The feasible A² interval [0.0100, 0.0121] in the order-2 adversarial pair is unchanged because a_2 cancels there.
- **Scope limits, no novelty or physical-validation claim, no phase promotion** remain as stated in those records. The constructed-model status and all qualitative identifiability conclusions stand.

## Source consistency check (Rankin et al. 1970)

W(81.5 MHz) = 0.85 ms × (196.5/81.5)^4 = 28.72 ms. With R = 1.7 kpc = 5.2457×10^19 m, θ = sqrt(8cW/R) gives 1.146×10^-6 rad at W = 28.72 ms (Rankin's rounded W = 0.029 s gives 1.151×10^-6 rad; printed 1.1×10^-6 rad). The old mean 6W = 172.3 ms in the same relation would give 2.81×10^-6 rad, 2.4 times larger. The corrected mean √2 W = 40.6 ms and standard deviation W = 28.7 ms are on the printed scale. This is a consistency check of the same kind as Drake's own use of W, not a new fit.

## Audit trail (corrected vs superseded)

- The superseded statements and numbers remain in git history and are quoted in a "Correction (2026-12-26)" block in each corrected research record. They are not deleted.
- The two 2026-12-25 precommit plan files (`data/mqr_58_waveform_cumulant_plan_20261225.json`, `data/mqr_58_intrinsic_profile_nonidentifiability_plan_20261225.json`) are left as written historical precommit records; they contain the same sqrt(2t/W) wording, and this note supersedes their kernel definition. The 2026-12-25 receipts (`data/mqr_58_waveform_cumulant_results_20261225.json`, `data/mqr_58_intrinsic_profile_results_20261225.json`) were regenerated from the corrected scripts with the same paths and keys and an added `corrected` field; the old receipt contents remain in git history.
- The scripts `language/real/experiments/waveform_cumulant_access_v58.py` and `intrinsic_profile_access_v58.py` now use the corrected kernel: exact arithmetic in Q(√2) for the odd cumulant orders and Simpson quadrature in u = √2 t/W. The waveform convolution witness grid was refined (n = 12000, Gaussian truncation 8σ, M = 801) because the corrected variance is O(1) rather than 54W², so the old 6σ truncation's absolute error 1.7e−8 was no longer negligible; the receipt records the actual errors.
- This correction pass concerns the repository records only; the corresponding study-note and bibliographic holdings live in Notion and Drive and are tracked there.
