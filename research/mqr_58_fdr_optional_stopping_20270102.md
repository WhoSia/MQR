# MQR 5.8 Lane D — Optional Stopping and FDR: Peeking BH Breaks, Stopped e-BH Repairs, Two Premise Boundaries

2027-01-02 · Lane D (adaptive stopping / FDR and selective inference), first 5.8 wave in this lane (board: [docs/RESEARCH_TOPIC_ROTATION.md](../docs/RESEARCH_TOPIC_ROTATION.md)) · base main `e8e9c946cef97d415ccacf769c61df5cdabf9b0c`.

Code: [`language/real/experiments/fdr_stopping_v58.py`](../language/real/experiments/fdr_stopping_v58.py) · controls: [`test_fdr_stopping_v58.py`](../language/real/experiments/test_fdr_stopping_v58.py) · receipt: [`data/mqr_58_fdr_stopping_results_20270102.json`](../data/mqr_58_fdr_stopping_results_20270102.json).

## Wave contract (declared before the numbers)

- **lane** D · **question** with m = 2 independent Bernoulli streams, one new observation per stream per look, N = 20 looks and alpha = 1/20: does BH on exact one-sided binomial p-values at every look, stopped at the first rejection, keep FDR <= alpha, and does e-BH on per-stream e-processes at a stopping time keep it?
- **falsifier** an exact global-null FDR (where FDR = FWER) above alpha = 0.05 for a procedure claimed valid.
- **repair** e-BH applied to e-processes at a stopping time of the joint filtration (after Wang & Ramdas 2022; Wang, Dandapanthula & Ramdas, arXiv:2502.08539).
- **negative_control** fixed-look BH and fixed-look e-BH must stay <= alpha; exact p-value and e-value identities must hold.
- **base_commit** `e8e9c946cef97d415ccacf769c61df5cdabf9b0c`.
- Protocol fixed a priori: BH (m = 2) rejects the smaller p at p_(1) <= alpha/2 and both at p_(2) <= alpha; e-process e_n(s) = (1/3) sum over p in {3/5, 3/4, 9/10} of (2p)^s (2(1-p))^(n-s); e-BH sorts descending, k* = max{k: e_(k) >= m/(k alpha)}, rejects the top k*. Alternative configuration: stream 1 p = 4/5, stream 2 p = 1/2 (stream 2 is the null in the FDR accumulator). Every probability is an exact `Fraction` from a lattice DP or path counting; no sampling.

## Result

- **Negative controls hold.** Fixed-look BH: global-null FWER 0.040961 <= 0.05; partial-null FDR 0.012373. Fixed-look e-BH: 0.002597 and 0.002337. Exact null identities: e_0 = 1, E0[e_n] = 1 and E[e_(n+1) | s] = e_n exactly (unittest).
- **Falsified — peeking BH is not anytime-valid.** Stopping at the first look where BH rejects: exact global-null FWER/FDR 0.104404 > 0.05 (2.09x). Under (p1, p2) = (4/5, 1/2) the partial-null FDR is 0.034704 (still below 0.05 at this grid; the global-null error is the reported breach) and P(any rejection by N) rises from 0.808260 to 0.857768 (+4.95 pp). Repeated looks buy detection at 2.09x the allowed false-discovery error.
- **Repaired — stopped e-BH with global e-processes.** On {j rejected by e-BH at a bounded stopping time tau}, R >= k* and e_j >= m/(k* alpha), so 1{j rejected}/R <= alpha e_j/m; summing over H0 and using the optional-stopping theorem E0[e_(j,tau)] = 1 gives FDR <= alpha |H0|/m <= alpha. Exact DP: global-null FWER 0.016874 <= 0.05; partial-null FDR 0.007849 <= 0.05; P(any rejection by N) at (4/5, 1/2) is 0.530989 versus 0.413215 for fixed-look e-BH (+11.78 pp) at no FDR cost.
- **Boundary 1 — the running maximum is not an e-value.** For the single-stream e-process under p = 1/2, the exact law of M = sup over n <= 20 of e_n gives E0[M] = 4.022157 (> 1, so the e-BH premise fails by 4x) while Ville still bounds each tail: P(M >= 10) = 0.042900 <= 0.1, P(M >= 20) = 0.021117 <= 0.05, P(M >= 40) = 0.008446 <= 0.025. e-BH applied to running maxima has exact global-null FWER 0.016981 <= 0.05 here (no size breach observed), but the proof budget alpha E[M] = 0.201108 is void: declared unlicensed; use a stopping time, not a post-hoc look maximum.
- **Boundary 2 — a local e-process at a global stopping time is not an e-value.** Staggered Rademacher streams U_1, U_2, ... i.i.d. +-1 with Y1_n = U_n and Y2_n = U_(n+1) (each marginal stream i.i.d. R(1/2); M_n = prod (1 + U/2) = 3^(heads)/2^n). tau_N = min({1 <= n <= N: Y2_n = -1} union {N}) is a stopping time of the joint filtration and of stream 2's own filtration but not of stream 1's. Exact path counting: E0[M1(tau_N)] = 2 - (3/4)^(N-1) (1.25 at N = 2, 1.995772 at N = 20, tending to 2) while E0[M2(tau_N)] = 1. The level set still behaves: P(M1(tau_20) >= 20) = 9/2048 = 0.004395 <= 0.05. Stopped e-BH run on this staggered model has exact ever-reject 0.015298 (N = 20) and 0.030998 (N = 300) <= 0.05 — again a premise failure (E > 1) without a realized e-BH size breach in this design. The repair is a global e-process (independent streams make local e-processes global; otherwise the causal condition of Wang et al.).

## Prior art and custody

Wang & Ramdas (2022), *False discovery rate control with e-values*, JRSS-B 84(3):822-852 (arXiv:2009.02824) — e-BH definition read in arXiv HTML. Wang, Dandapanthula & Ramdas, *Anytime-valid FDR control with the stopped e-BH procedure*, arXiv:2502.08539 v3 (to appear in Statistics & Probability Letters) — abstract, Theorem 2.4, Assumption 3.1, Supp.5.5 (their d = 1 staggered example uses tau = 1 + 1{Y2_1 = 1} and gets E = 1.25) and Supp.6.2 read in arXiv HTML. Howard et al. (2021, Lemma 3) cited only as referenced there, not read. Both read from arXiv HTML only; not held in Drive, so custody stays NOT_HELD and the shared acquisition queue was not edited (out-of-repo edits excluded this run). Our tau_N extends the 1.25 case; no novelty claimed.

## Scope and non-claims

Independent-stream Bernoulli null p = 1/2, m = 2, N = 20, alpha = 0.05, one pre-declared e-process mixture — not a theorem for composite nulls, m > 2 or dependent streams. The stopped e-BH statement itself is general for global e-processes at bounded stopping times (the proof above is general); only the numbers are grid-specific. The staggered construction is a counterexample to the premise, not a demonstrated e-BH FDR breach. No empirical data, no power claim beyond this grid.

Reproduce: `python3 -m unittest language/real/experiments/test_fdr_stopping_v58.py` (12 tests); the full experiments suite ran 575 tests OK (skipped 5). Before this wave: 563 tests OK (skipped 5) on `e8e9c946`.

## Anti-local-minimum checklist

- Named an assumption the last repair still rests on? Y — lane A's capped-F e-process is a martingale on its own filtration; whether stopped e-BH composes with e-processes is the analogous assumption tested here (local versus global filtration).
- Would a sharp adversary change a conclusion? Y — two premise failures (running maximum, local filtration) found and recorded.
- Unvisited lane with nondominated candidate? Y — lanes B (conformal/finite-sample) and C (Pareto/MNAR identification) still have no 5.8 experiment.
- Compared against prior art? Y — Wang & Ramdas (2022); Wang et al. (arXiv:2502.08539).
- Testing a claim, not tuning a parameter? Y — falsifiers fixed before computation.
