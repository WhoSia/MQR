# MQR 5.8 — A Third Cumulant of the Pulse Profile: Independent Check and Access Ladder

2026-12-25 · Research continuation, OPEN. AI-assisted research through the authorized WhoSia account; no historical authorship claim.

Base: main `13548160a6139fece0c9b71a5b7964dd3a7681da`. The frequency-access witness file ([`mqr_58_frequency_access_noise_witness_20261224.md`](mqr_58_frequency_access_noise_witness_20261224.md)) was receiving concurrent edits on 2026-12-25, so this independent check and extension are recorded in a separate file rather than editing it. Precommit: [`data/mqr_58_waveform_cumulant_plan_20261225.json`](../data/mqr_58_waveform_cumulant_plan_20261225.json). Receipt: [`data/mqr_58_waveform_cumulant_results_20261225.json`](../data/mqr_58_waveform_cumulant_results_20261225.json). Script: [`language/real/experiments/waveform_cumulant_access_v58.py`](../language/real/experiments/waveform_cumulant_access_v58.py).

## Question and boundary

The 2026-12-25 witness showed that changing the observable from arrival centroid to pulse variance makes the propagation parameter A separable from an intrinsic source delay B when the intrinsic variance q is common across frequencies, and gave a counterexample when q(f) is free. Two questions remain: do the printed frequency-access and kernel-moment numbers reproduce, and does a third cumulant of the profile change the separation? The model is the same constructed one (x=(81 MHz/ν)², W=A x², Drake 1971 p.76 kernel h(t)=u exp(−u)/(2W), u=√(2t/W)). It is not a reconstruction of the historical observation; the original data are not held.

## Independent reproduction (FACT)

Exact rational arithmetic (`fractions.Fraction`) for 80.5 and 81.5 MHz and the five candidate third channels; the printed six-figure table reproduces within its own rounding.

| Third ν (MHz) | k | bounded threshold | SD(B)/σ | max relative difference to printed |
|---:|---:|---:|---:|---:|
| 81 | −0.000152425954 | 26242.25 | 8035.13 | 3.0e−7 |
| 60 | 0.676165769 | 199.9751 | 69.67967 | 2.4e−5 |
| 120 | 0.29631618 | 304.4064 | 105.3187 | 1.2e−5 |
| 40 | 9.61301404 | 52.45436 | 18.47230 | 8.3e−5 |
| 160 | 0.553123573 | 221.4523 | 77.04866 | 1.1e−5 |

The 8.3e−5 column maximum is the two-decimal rounding of the printed `52.45`; k agrees to 7.7e−7 relative and SD(B)/σ to 2.5e−6. All 18 covariance cases (3 directions × 6 λ values, 5 frequencies each) reproduce the printed winner values (max relative difference 1.9e−6), and 40 MHz remains the minimum-variance channel in every case: no reversal. The 40-vs-60 MHz crossover reproduces as λ = 417141.706632 (printed 417141.7066). The 12 same-chain-versus-calibration variance pairs agree with the inverse of the 2×2 information matrix exactly (difference 0); N=10000, M=1 gives 9.0001 and M=100 gives 0.0901.

For the delay kernel, exact integration gives E[t]=6W, E[t²]=90W², E[t³]=2520W³, E[t⁴]=113400W⁴, hence central moments 54W², 1332W³, 68472W⁴ and fourth cumulant 59724W⁴. Composite Simpson quadrature in u over [0,80] (400,000 intervals) agreed to a maximum relative error of 2.0e−13. The two-moment counterexample (A=.1, B=.2, q=1 vs A′=.05, B′=.5, q′(f)=1+54(.1²−.05²)x⁴) matched centroid and variance identically (difference 0.0) at 80.5, 81.5 and 60 MHz, with q′ ≥ 1.3855 > 0.

## Third cumulant: what it buys, what it does not (COMPUTATIONAL)

With an independent intrinsic pulse profile of frequency-dependent mean, variance q(f) and third cumulant c(f), cumulants add:

    κ3,obs(f) = c(f) + 1332 A³ x⁶.

| Case | Intrinsic-profile assumption | What identification follows |
|---|---|---|
| L1 (published) | q common across frequencies | variance differences at two frequencies give A; three centroids give B |
| L2 | q(f) free, c common across frequencies | differences of κ3,obs at two frequencies cancel c and give A |
| L3 | q(f) and c(f) both free | not identified: a three-moment counterexample exists |
| L4 | intrinsic profile symmetric (c=0 at every frequency), q free | one frequency suffices: A = (κ3,obs/(1332 x⁶))^{1/3} |

Executed numbers. With c=0 and A=.1, κ3,obs is 1.4347 at 80.5 MHz and 48.8101 at 60 MHz, and the inversion returns A=0.1 exactly. Between A=.1 and A′=.05 under c=0 the third moment gap is 42.7088 at 60 MHz and 1.2554 at 80.5 MHz, so the published two-moment counterexample is separated by a third moment if the intrinsic profile is symmetric.

When c(f) is free, the counterexample survives in a sharper form: take c′(f) = 1332(A³−A′³)x⁶, giving 1.2554, 1.0825, 42.7088 and 5541.3 at 80.5, 81.5, 60 and 40 MHz, alongside q′ = 1.4256, 1.3855, 5.4681 and 115.51. At each frequency a zero-mean two-point intrinsic distribution realizes that (q′, c′) exactly (probabilities p = 0.3270, 0.3425, 0.0710, 0.0437; mean, variance and third moment verified to 9.1e−13), and the total κ3,obs then equals the A model to 1.8e−12 absolute. A quadrature convolution witness confirms the addition in the other direction: a Gaussian intrinsic profile (W=1, q=.25) gives mean 6.0, variance 54.25 and third central moment 1332.0 (relative error ≤ 3.6e−10), and the skewed two-point profile at 60 MHz gives κ3,obs 48.81007 against the A model's 48.81007 (relative difference 9.0e−12).

## Interpretation (INFERENCE, bounded)

What makes a waveform observable discriminate is not the number of moments read off it but which property of the intrinsic pulse is assumed. Frequency-invariance of the variance (L1) and symmetry of the profile (L4) are different kinds of assumptions: symmetry needs only one frequency and leaves q free. If the intrinsic cumulants at every order are free functions of frequency, no fixed finite list of moments identifies A by itself; shifting intrinsic cumulants by the propagation difference reproduces the observed moments. Moment 3 is explicit here; the general finite-order existence argument is not proved and remains open.

Scope limits: the Drake kernel and δ=4 scaling are historical motivation, not verified physics; the intrinsic profile is constructed; periodic pulses, instrument response, intrinsic evolution and scattering-law deviations are unmodeled; no original observational data were used. No general theorem, novelty claim, physical validation or phase promotion.

## Next direction (prospective subjective V/D/F/I/K, not probabilities)

| Candidate | V | D | F | I | K | reason |
|---|---:|---:|---:|---:|---:|---|
| general finite-moment non-identifiability with bounded-cumulant conditions | .85 | .85 | .80 | .82 | .80 | turns the moment-3 counterexample into a stated limit |
| read actual early timing and scattering sources (Richards & Comella 1969 and the Drake context) | .90 | .78 | .60 | .82 | .60 | historical evidence distinct from the toy kernel; source custody missing |
| fit real multi-frequency pulse profiles | .80 | .75 | .30 | .50 | .30 | data not held in this session |
| promote to a new generation or terminology | .20 | .20 | .80 | .15 | .25 | no new scientific authority; hold |

## Reproduction

    python3 language/real/experiments/waveform_cumulant_access_v58.py > data/mqr_58_waveform_cumulant_results_20261225.json

Python 3.12; standard library only except an optional numpy pass for the convolution witness (skipped with a note if numpy is absent).

## Continuation

The open general finite-order question is taken up in [`mqr_58_intrinsic_profile_nonidentifiability_20261225.md`](mqr_58_intrinsic_profile_nonidentifiability_20261225.md): a re-factorization symmetry for a free intrinsic profile, the bounded-cumulant partial-identification interval, and recovery of A from any single frequency-invariant cumulant order.
