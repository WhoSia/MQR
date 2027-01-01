# MQR 5.8 — Side-Control Receipt: Leakage-Free e-Process over the Gap Statistic Q

2027-01-01 · Implementation and boundary receipt; no new preregistered claim on the visibility note. Base: main `266cd6ef`.

Code: [`language/real/experiments/eprocess_gap_v58.py`](../language/real/experiments/eprocess_gap_v58.py) · controls: [`test_eprocess_gap_v58.py`](../language/real/experiments/test_eprocess_gap_v58.py) · receipt: [`data/mqr_58_eprocess_gap_results_20270101.json`](../data/mqr_58_eprocess_gap_results_20270101.json).

## Question and declared model

For a gap increment R over dt steps the guarded statistic is Q = R² / (dt · σ̂²), with σ̂² the unbiased sample variance of the `window` returns strictly before the gap (pre-gap only). Under the declared null the standardized increments z_i = R_i / √(dt_i · σ̂²_i) are i.i.d. N(0, 1), so each Q_i is a squared standard normal. This is a side-control for the sequential branch: an e-process from Q that stays valid at every look without reading the future.

Fixed a priori, λ ∈ {1/16, 1/8, 1/4, 3/8}:

    e_n = mean_j exp(λ_j · Q_n) · (1 − 2λ_j)^(n/2),   Q_n = Σ_{i≤n} z_i²,   e_0 = 1.

Since E0[exp(λ z²)] = (1 − 2λ)^(−1/2), every component and the uniform mixture satisfy E0[e_n] = 1; e_n is a nonnegative martingale, so Ville's inequality gives P0(sup_n e_n ≥ 1/α) ≤ α.

## Falsifiers and result

- **Boundary inputs fail closed.** dt ≤ 0, σ̂² ≤ 0 (including a flat pre-gap window), NaN/Inf in R, dt or σ̂², λ outside (0, 1/2), and negative or non-finite z² all raise ValueError; none returns a finite value. Ten recorded boundary inputs: 10/10 refused.
- **Causality (leakage 0).** For every prefix k, e_k depends only on z²_1..z²_k: replacing the later values leaves the prefix bit-identical, and e(z²_1..z²_k) equals the first k+1 entries of e(z²_1..z²_m). The pre-gap variance is unchanged by later returns or by the return at the gap index, and changes when the lookback window grows.
- **Null moment.** Numerical quadrature of E0[exp(λ z²)√(1 − 2λ)] over z ∈ [−12, 12] (h = 0.02, no sampling) gives 1 with maximum deviation 1.9e-9 across the four λ.
- **Demo sequence.** z² = [1, 0.25, 4, 0, 2.25] (Q_5 = 7.5) gives e = [1, 0.9031293805318199, 0.7264643123048986, 1.1492908057028839, 0.8809205695864798, 1.0153721974445864].

## Scope and reproduction

Arithmetic and a causality invariant only. No market data are used and no empirical anytime-valid claim is made; the λ mixture and the Gaussian null are declared, not calibrated. An endpoint-only Q still cannot show the path inside a gap, so a modest e does not certify a quiet hole. Reproduce: `python3 -m unittest language/real/experiments/test_eprocess_gap_v58.py` (16 tests OK); the full experiments suite ran 538 tests OK (skipped 5).

**Erratum (2027-01-02).** The claim above that z_i = R_i / √(dt_i · σ̂²_i) is N(0, 1) with σ̂²_i the unbiased variance of a finite pre-gap window does not hold: (w − 1) σ̂²_i / σ² ~ χ²_{w−1} gives z_i ~ t_{w−1} (z_i² ~ F_{1, w−1}), E0[exp(λ z_i²)] = +∞ for every λ > 0, and the Ville bound is breached (one-step size 0.1746 at w = 2; sequential 0.0724 at w = 5, N = 3). The z²-sequence arithmetic and its receipt above stand. See [mqr_58_eprocess_gap_studentized_20270102.md](mqr_58_eprocess_gap_studentized_20270102.md) for the derivation and the capped-F repair.
