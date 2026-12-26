# MQR 5.8 — Rank Gain Is Not Reliable Discrimination: Frequency-Access Witness

2026-12-24 · Research continuation, OPEN. AI-assisted research through the authorized WhoSia account; no historical authorship claim.

## Question and source boundary

The earlier pulsar case distinguished the stability of the phenomenon from its first explanation. Hewish et al. (1968), Nature 217, 709–713, DOI 10.1038/217709a0, reported distinct measurement paths for the frequency drift. Gold (1968), Nature 218, 731–732, DOI 10.1038/218731a0, proposed a rotating compact star and a possible future decrease of the repetition frequency. Gold's two-page discussion was read through a UBC teaching scan. It remains unheld in the canonical Drive bibliography; the single Google Docs acquisition ledger has been updated. See the [Hewish study note](https://app.notion.com/p/440ef561cf9281fba8a0f25556df5d2d) and [Gold study note](https://app.notion.com/p/440ef561cf92813c8b65c2a21621bf5a).

What distinguishes a newly *formulable* question from a newly *answerable* one? Use a constructed frequency-access task, not a reconstruction of the historical observation. The original work does not fit a fourth-power term or report measurements at the hypothetical channels below.

## Explicit rivals

Put x=(81 MHz / nu)^2. Let y(x) be arrival delay in seconds. M0: y=a+bx. M1: y=a'+b'x+B x^2, with nonzero B. These are nested mathematical observation models; the quadratic term is a generic misspecification direction, not a claimed physical alternative to interstellar dispersion.

At the two existing access points nu1=80.5 MHz, nu2=81.5 MHz, arbitrary B can be absorbed by the nuisance a', b'. To agree exactly with any M0 at x1,x2, a'=a+B x1 x2, b'=b−B(x1+x2). Their discrepancy at another frequency is

    Delta(x) = B(x−x1)(x−x2).

With distinct x1,x2,x3 the 3x3 Vandermonde design has full rank. Thus a third channel admits a new structurally identifiable direction. This is conventional interpolation/experimental design, not a novelty claim.

## Noise and calibration change the answer

Let each measurement error satisfy |e_i| <= eps (seconds), including unknown channel-specific offsets within that bound. Define the linear contrast

    w1=(x3−x2)/(x1−x2), w2=1−w1
    R=y3−w1 y1−w2 y2
    E=eps(1+|w1|+|w2|).

Under M0 the attainable contrast is [-E,E]. Under the fixed-B M1 it is [B k−E,B k+E], k=(x3−x1)(x3−x2). These intervals are disjoint iff |B k|>2E. This is both necessary and sufficient for separation by this contrast in the stated worst-case nuisance model. With an unrestricted nonzero B, there is no uniform positive-noise separator: choose B arbitrarily close to zero. The question must specify a scientifically meaningful minimum B or an equivalence tolerance.

With independent equal-variance zero-mean noise of standard deviation sigma, SD(R)=sigma sqrt(1+w1^2+w2^2), so the standard error of the B estimate is sigma sqrt(1+w1^2+w2^2)/|k|. This is not a p-value or a confidence bound without distribution and inference assumptions. A common additive timing offset cancels because 1−w1−w2=0. The contrast cannot cut an unbounded common quadratic calibration bias: if instrumental delay contains C x^2, measured data constrain only B+C. More channels alone do not resolve this alias.

## Executed calculation

NumPy numerical cross-check and direct interpolation arithmetic, frequency in MHz. The third channel is hypothetical. Rank=3 in all five cases. The unitless threshold column multiplies eps to give the minimum |B| for worst-case disjointness; equality is not enough.

| Third nu | k | bounded threshold | SD(B)/sigma |
|---:|---:|---:|---:|
| 81 | -0.000152426 | 26242.25 | 8035.13 |
| 60 | 0.676166 | 199.98 | 69.6797 |
| 120 | 0.296316 | 304.41 | 105.319 |
| 40 | 9.61301 | 52.45 | 18.4723 |
| 160 | 0.553124 | 221.45 | 77.0487 |

Under the equal independent channel-error assumption, a third 60 MHz channel reduces the SD(B) factor by about 115.3 relative to 81 MHz. Both have identical exact rank. A 40 MHz choice is stronger under this toy model but its physical receiver bandwidth, interference, sky temperature and calibration cost are not evaluated. It is not a prescription for the actual pulsar observation. The condition number is coordinate-scale dependent; use the contrast standard error or worst-case interval separation for the target B in the fixed normalization instead of optimizing condition number alone.

Independent numerical reproduction of SD(B)/sigma (tested with Python/NumPy):

```python
import numpy as np
for f in [81., 60., 120., 40., 160.]:
    x = (81 / np.array([80.5, 81.5, f])) ** 2
    A = np.vander(x, 3, increasing=True)
    assert np.linalg.matrix_rank(A) == 3
    k = (x[2] - x[0]) * (x[2] - x[1])
    w1 = (x[2] - x[1]) / (x[0] - x[1])
    w2 = 1 - w1
    factor = np.sqrt(1 + w1*w1 + w2*w2) / abs(k)
    assert np.isclose(factor, np.linalg.norm(np.linalg.inv(A)[-1,:]))
    print(f, k, 2*(1+abs(w1)+abs(w2))/abs(k), factor)
```

## Transfer to question-directed science

The generative successor of the discovery is not a mere additional variable in a theory. A question can be newly representable (e.g. nonzero B), structurally reachable (rank gain), practically distinguishable at a declared scale and noise budget, or identifiable only after acquisition of an independently calibrated capability. These four statuses differ even with the same observation model. In historical context, Gold's suggestion of secular frequency drift similarly created a target for longer-baseline timing and a separate energy-balance question; this historical analogy is not a formal equivalence proof.

The negative result matters to MQR: a controller choosing actions exclusively by count of structurally newly identifiable questions ranks these five candidate channels alike and misses quantitatively different scientific reach. A controller choosing by nominal precision alone may choose an inaccessible or uncalibrated channel. A controller choosing many same-chain observations cannot resolve the B versus C alias. A successor acquisition contract needs a target effect scale, calibration-dependence map, physically attainable access, and a separate observation precision budget. None of these is supplied merely by rank.

## Next direction (prospective subjective V/D/F/I/K, not probabilities)

| Candidate | V | D | F | I | K | reason |
|---|---:|---:|---:|---:|---:|---:|---|
| derive arbitrary correlated-error contrast and calibration-bias cut | .90 | .90 | .85 | .90 | .85 | decides which additional channels really separate the rivals |
| read actual early period-derivative observational follow-up to Gold | .92 | .80 | .65 | .84 | .65 | historical evidence distinct from toy delay model; source custody needed |
| reproduce original frequency trace numerically | .76 | .70 | .35 | .55 | .40 | no underlying original time series; digitization only approximates |
| promote to new generation or terminology | .25 | .25 | .80 | .20 | .25 | no new scientific authority; hold |

The first two candidates are nondominated and address separate debts. No forced rank scalar or new phase. Actual instrument cost, robust physical calibration and later observational evidence are unresolved. No general proof of scientific generativity, novelty or historical priority is claimed. No CI or synthetic historical data were created. 

## Prospective extension — correlated noise and calibration access (2026-12-25)

Base: main 6a370cfbd7ba6c0e16eaadfefa5139d5ac70e1c6; previous frequency-access calculation above. Research choice: correlation/calibration (V/D/F/I/K=.90/.90/.85/.90/.85) and historical timing follow-up (.92/.80/.65/.84/.65) remain separate live tracks. Re-fitting historical figures is parked because original samples are absent.

Question: when a question becomes structurally identifiable, can the choice of extra access reverse under plausible nuisance directions? In the synthetic three-channel set, retain the previous contrast weights and test covariance Sigma/sigma^2 = I + lambda v v^T, first v=ones, then v=(0,0,1) (new-channel independent excess), then v=(1,-1,0) (opposing old-channel errors), lambda in {0,1,10,100,1000,10000}. Check actual SD(B) from d^T Sigma d against direct component expression; common offset must cancel. Compare winners among 81,60,120,40,160 MHz for each case. A reversal requires strictly different maximizing precision choice, not merely a change in scale. If these fixed scenarios yield no reversal, report the negative result. Also analytically derive the condition for reversal between arbitrary channels with unequal noise. No physical receiver cost claim.

For alias y=a+bx+(B+C)x^2, test repeated same-chain measurements versus an independent calibration observable z=C+eta, with independent N identical observations of B+C and M calibration observations. Check Var(Bhat)=sigma_y^2/N+sigma_z^2/M, and exact rank under missing calibration, even at arbitrarily large N. Include countercase z=C+D with unbounded unknown D: rank alone on the enlarged nuisances cannot identify B. Falsifier: an observationally distinguishable pair contradicts the asserted null direction, or the variance computed from the design does not agree with the formula. Use reproducible arithmetic, no synthetic historical observations. No universal theorem or novelty claimed.

## Result — 18 covariance scenarios, calibration and failure boundaries (2026-12-25)

For d=(-w1,-w2,1)/k, Bhat=d^T y. Any known positive-semidefinite covariance Sigma gives Var(Bhat)=d^T Sigma d; the unique contrast is fixed by the three-channel design. For Sigma=sigma^2(I+lambda vv^T), the normalized variance is ||d||^2+lambda(d^T v)^2. Common offset v=(1,1,1) cancels identically. Correlation need not always harm a contrast: an anticorrelated or common-mode direction is assessed by its projection, not by pairwise correlation alone.

Executed all 18 frozen covariance cases, five frequencies each (90 matrix quadratic forms); direct matrix and rank-one forms agreed. **Negative result:** 40 MHz remained the minimum-variance candidate throughout. Below SD(B)/sigma at the winner; no reversal in the declared symmetric families.

| lambda | common | new-channel excess | opposing old-channel errors |
|---:|---:|---:|---:|
| 0 | 18.4723 | 18.4723 | 18.4723 |
| 1 | 18.4723 | 18.4726 | 31.9945 |
| 10 | 18.4723 | 18.4752 | 84.6488 |
| 100 | 18.4723 | 18.5016 | 261.8838 |
| 1000 | 18.4723 | 18.7629 | 826.2931 |
| 10000 | 18.4723 | 21.2000 | 2612.3805 |

A reversal is possible if two candidate receivers have different covariance matrices: 40 loses to 60 iff d40^T Sigma40 d40 > d60^T Sigma60 d60. With independent equal baseline errors and added variance lambda*sigma^2 solely at 40 MHz, the crossover against unchanged 60 MHz is lambda=(69.6796668^2−18.4722973^2)*9.613014^2=417141.7066. This is a post-run analytic sensitivity calculation, not a frozen experimental success or empirical receiver estimate. The 40 MHz advantage is robust to the tested noise families; inference that it is optimal in nature is unwarranted.

Same-chain replication versus calibration: take y_i=B+C+e_i and z_j=C+eta_j. Independent zero-mean noises, known variances sigma_y^2 and sigma_z^2; B,C fixed. Bhat=ybar−zbar. Var(Bhat)=sigma_y^2/N+sigma_z^2/M; checked by inverting the two-parameter information matrix for 12 N/M pairs, every result agreed. With sigma_y=1, sigma_z=3, N=10000 and M=1, variance=9.0001, versus 0.0901 at M=100. Without z, null vector (1,-1) is unchanged by arbitrarily many y rows. If z=C+D with unconstrained D, null vector (1,-1,1) remains: additional data can still be a failed independent calibration. Repeating z at fixed D does not remove a systematic error.

The philosophical pressure is that measurement capability should be characterized by the distinctions it exposes under the *whole* model of signal, environment, instrument and reference, not by the mere number of measurements or by a scalar information score. Current scope: finite linear observation model and known covariance; physical data and unknown covariance remain open.

## Prospectively declared physical-method transfer (2026-12-25)

Historical donor: Drake (1971), Radio Observations of the Crab Nebula Pulsar, pp. 73–83, doi:10.1017/S0074180900007233; selected pp. 73–79 and Fig. 3 read, p.76 equation visually checked, not full-study or original Rankin dataset. Richards & Comella (1969) primary timing paper is now held in Drive `10_PAPERS` as `Richards & Comella (1969) — The Period of Pulsar NP 0532.pdf` (Drive ID `1zaR5lNLtLcy28AAOlpwqxP38z_yoGd0O`, 215,765 B, SHA-256 `1440d5b381630e9d51aace7517e5b14f8ec17f73b0a51fbafed9fe77af8c2206`, Nature 222, 551–552, DOI 10.1038/222551a0, publisher scan; p.1 timing values checked; promoted from `00_INTAKE` on 2026-12-26). Drake (1971) is likewise held in `10_PAPERS` as `Drake (1971) — Radio Observations of the Crab Nebula Pulsar.pdf` (Drive ID `1hJBUj6zDoUgigUSSMYrhwECOQPvuWO-y`). Drake reviews frequency-dependent pulse broadening from multipath propagation. Explore whether changing the observable from merely arrival-time centroid to pulse *shape* makes a previously aliased question answerable. Under his reported kernel intensity proportional to x exp(-x), x = √2 Δt/W (square root over 2 only; corrected 2026-12-26, the 2026-12-25 draft wrote sqrt(2t/W)), W proportional to f^-4, normalize in t and derive first two moments. Test via independent quadrature for W=0.1,1,10 in arbitrary time units. Falsifier: moment formula disagreement beyond relative 1e-4 or counterexample to proposed identifiability under explicitly stated assumptions. Test counterexample with unknown intrinsic frequency-dependent mean and variance; no general inference from apparent shape alone. The physical account motivates, but does not certify, the constructed model.

## Result — a different observable can separate a propagation effect from a source delay

**Correction (2026-12-26).** The 2026-12-25 text of this section read Drake's Eq. (1) as x=sqrt(2t/W) and printed h(t)=u exp(-u)/(2W) with u=sqrt(2t/W), an induced Gamma(3,1) density u^2 exp(-u)/2, E[t]=6W, Var(t)=54W^2, table means 0.6/6/60, table variances 0.54/54/5400, convolution mean a+bx+(B+6A)x^2, variance q+54A^2 x^4, counterexample B'=.5, q'(f)=1+54(.1^2-.05^2)x^4 and the matching JS recipe. The printed equation on Drake p.76 puts the square root over 2 only, x = √2 Δt/W, and Rankin et al. (1970) writes x = 2^(1/2) Δt/W; the numbers below supersede those old values. The complete old-vs-corrected table and the source check are in [`mqr_58_eq1_kernel_correction_20261226.md`](mqr_58_eq1_kernel_correction_20261226.md).

The donor's p.76 kernel has density h(t) = (√2/W) x exp(-x) = (2t/W^2) exp(-√2 t/W), x = √2 t/W, t>=0. With dt = (W/√2) dx the induced x density is x exp(-x), Gamma(shape 2, scale 1), with E[x]=2, E[x^2]=6 and Var(x)=2. Hence E[t] = √2 W and Var(t) = W^2. This is an independent normalization and moment derivation; the intensity form x exp(-x) with x = √2 t/W is Drake's Eq. (1) itself, and Rankin et al. (1970) states the same definition. Simpson quadrature in t (one million intervals over [0,800W]) reproduced all three scales; max relative error 1.7e-13, below the committed 1e-4 tolerance.

| W | area | mean | variance |
|---:|---:|---:|---:|
| 0.1 | 1.000000000 | 0.141421356 | 0.010000000 |
| 1 | 1.000000000 | 1.414213562 | 1.000000000 |
| 10 | 1.000000000 | 14.142135624 | 100.000000000 |

Constructed physical-method transfer: x=(81/f)^2; W=A x^2 under precisely delta=4. Suppose independent intrinsic pulse time and propagation delay, an unwrapped isolated pulse with integrable normalized profile, common intrinsic variance q, and centroid a+bx+B x^2 absent scattering. The convolution has mean a+bx+(B+√2 A)x^2 and variance q+A^2 x^4. Centroids alone cannot separate B and A even with arbitrarily many frequencies. Variances at two distinct frequencies identify A>=0 if q is common; a third distinct centroid frequency identifies the remaining three coefficients and hence B. The two-moment observation gives a new distinction **without changing the underlying world model**. Real periodic pulses, intrinsic profile evolution, instrument response and scattering law deviations may invalidate these assumptions. Drake reports a range around delta=4, not exact universality; for delta close to 4 the centroid-only fit may be poorly conditioned rather than exactly singular.

Counterexample: A=.1, B=.2, q=1 and A'=.05, B'=0.2+√2(0.1-0.05)=0.2707106781, q'(f)=1+(.1^2-.05^2)x^4=1+0.0075x^4 produce exactly equal first and second moments at every f. Both permitted variances are positive (min 1.00714 at 81.5 MHz over the checked points). Checked 80.5,81.5,60 MHz; equal moments to 2.2e-16. This defeats the claim without a frequency-invariant intrinsic variance restriction, but does not assert equality of the complete pulse shapes. A measurement programme must also ask which assumptions make the new observable a discriminator. An independent estimate of the intrinsic waveform (e.g. high-frequency reference with a justified transfer) is a possible route, not an automatic proof.

Reproduction recipe (JS, ordinary double precision):
```js
for (const W of [.1,1,10]) {
  const n=1000000,h=800*W/n,m=[0,0,0],s2=Math.sqrt(2);
  for(let i=0;i<=n;i++) {
    const t=i*h,p=(2*t/(W*W))*Math.exp(-s2*t/W);
    const w=(i===0||i===n)?1:i%2?4:2;
    for(let j=0;j<3;j++) m[j]+=w*p*t**j;
  }
  const area=m[0]*h/3,mean=m[1]/m[0],v=m[2]/m[0]-mean**2;
  if(Math.max(Math.abs(area-1),Math.abs(mean/(s2*W)-1),
    Math.abs(v/(W*W)-1))>1e-4) throw Error('moment mismatch');
  console.log(W,area,mean,v);
}
```

**Macro implication (bounded inference):** A theory can create a new observational target (waveform variance, rather than simply time of arrival) and specify conditions under which it defeats an ambiguity. That is meaningfully different from choosing another location in an existing observation space. It connects the 5.8 inquiry core with the Generative Role of Theory manuscript. The principle is conventional inverse-problem and moment reasoning; the philosophical project is to explain how such changes in scientific practice form new questions and warrant, not assert mathematical novelty. Next: independently examine the historical primary timing and scattering papers; compare waveform-aware inference to physical nuisance models. Do not promote to 5.9 from this result.
