# MQR 5.8 — Primary Pulsar Sources Read Against the 5.8 Constructed Model: Richards & Comella (1969) and Drake (1971)

2026-12-29 · Source reading record, OPEN. AI-assisted research through the authorized WhoSia account; no historical authorship claim.

Base: main `10086e53`. This note reads the two held primary sources for the pulsar motivation of the 5.8 frequency-access, waveform-cumulant and Eq. (1) correction records ([frequency access](mqr_58_frequency_access_noise_witness_20261224.md), [waveform cumulant](mqr_58_waveform_cumulant_access_20261225.md), [Eq. 1 correction](mqr_58_eq1_kernel_correction_20261226.md)) and states what the printed sources do and do not license for the constructed model. It is read-only with respect to Notion and Drive.

## Custody and what was read

| Source | Bibliographic | Drive file (10_PAPERS) | Size / SHA-256 | Read |
|---|---|---|---|---:|
| Richards & Comella (1969) | *The Period of Pulsar NP 0532*, Nature 222, 551–552 (10 May 1969), DOI 10.1038/222551a0 | `Richards & Comella (1969) — The Period of Pulsar NP 0532.pdf`, ID `1zaR5lNLtLcy28AAOlpwqxP38z_yoGd0O` | 215,765 B / `1440d5b3…f8c2206` | both pages (2-page publisher scan, no text layer; read visually) |
| Drake (1971) | *Radio Observations of the Crab Nebula Pulsar*, in *The Crab Nebula* (Davies & Smith eds.), IAU Symposium No. 46, 73–83, DOI 10.1017/S0074180900007233 | `Drake (1971) — Radio Observations of the Crab Nebula Pulsar.pdf`, ID `1hJBUj6zDoUgigUSSMYrhwECOQPvuWO-y` | 1,012,525 B / `0d6c52a5…6c061317` | all 12 PDF pages (text layer); pp. 76, 77, 79, 83 also checked visually |

Both SHA-256 values match the hashes recorded in the 2026-12-26 holdings update (`mqr_58_waveform_cumulant_access_20261225.md`). Rankin et al. (1970), *ApJ* 162, 707, the paper Drake cites as the origin of Eq. (1), was not opened here; statements attributed to it below are marked [UNVERIFIED] and come only from Drake's citations of it or MQR's earlier record.

## Richards & Comella (1969): a timing paper, not a scattering paper

The two-page Nature letter reports period measurements of NP 0532 made at the Arecibo 1,000-foot reflector at 196.5, 318, 320, 327 and 430 MHz (Table 1, epochs 28 Oct 1968 – 22 Feb 1969). Its results:

- Barycentric period at reference epoch 1968 November 15.27511 (Julian Date 2440175.77511): **0.033091121 s** (± 7 in the last place), UTC.
- Least-squares linear fit rate of change of period: **+36.48 ± 0.04 ns (UTC)/day**; residuals (Fig. 2) show no obvious trend that would give a non-zero second derivative.
- Observing method: filter bandwidths were chosen as (df/dt)_f × (1 ms), the dispersion sweep rate at that frequency over 1 ms; the filtered signal was integrated for typically 1 ms and sampled at 1,000 or 2,000 samples/s; averages of 18,000–36,000 pulses in runs of 10–20 min.

There is no pulse-shape model, no scattering kernel and no frequency-dependent width in this paper. Its only broadening statement is in the companion "Simultaneous Optical and Radio Observations of NP 0532" section (p. 552): radio pulses at 424 ± 0 MHz with 600 kHz bandwidth were broadened by about 5 ms by dispersion across the receiver band and a 1 ms receiver time constant, "so that little information on the intrinsic widths is available" (p. 552). The optical half-power widths quoted there (1.5 and 2.6 ms for main pulse and subpulse, Lick 120-inch photomultiplier) are optical, not radio, intrinsic widths.

What it gives the 5.8 model: the rotation period and its derivative — the numbers that convert any delay parameter W into a fraction of the pulse period. It is not a source for Eq. (1) or for any frequency law.

## Drake (1971): what the review reports for pulse broadening

Drake's symposium review (pp. 73–83) summarises the radio properties of the Crab pulsar and the pulse-broadening interpretation. The relevant statements, with page numbers:

- **Profile components** (p. 74, Fig. 1 = Rankin et al. 1970 mean shape at 430 MHz): main pulse lasting some 250 μsec, a similar somewhat less intense interpulse, and a broad weak precursor; the interval between the main and interpulse centroids is 13.37 ± 0.03 msec (the same as the optical interval to within 32 μsec).
- **Frequency-dependent broadening** (pp. 75–76, Fig. 3a = Rankin et al. 1970): pulse shapes at 74, 111, 196, 318 and 430 MHz; the well-defined brief high-frequency components broaden at lower frequencies and the precursor's relative strength increases. DM = 56.78 ± 0.02 pc cm⁻³ (31 May 1969); the precursor is very weak or unobservable at 611 MHz.
- **The fit** (p. 76): "Rankin et al. (1970) tried to fit various models of radio frequency dependent broadening functions to a hypothetical pulse shape … they assumed that the pulse shape observed at 430 MHz was very nearly the intrinsic pulse shape at the pulsar. Among broadening functions they have tried are the Gaussian function, a truncated exponential, and a half Gaussian function. The function which works best is

      x e^{-x} (x ≥ 0)   where   x = √2 Δt/W .   (1)

  This function gives the intensity that would be observed at time increment Δt after t = 0, if the signal at the source is a delta function at t = 0. W = A₀ (f₀/f)^δ where A₀ and δ are to be determined from the observations. f = radio frequency."
- **Parameters** (p. 77): "when δ = 4 and A₀ = 0.85 at f₀ = 196 MHz. A value δ = 4 gives the best fit to the data, although 3.5 < δ < 4.5 is about as good." Salpeter (1969) argues δ should equal 4 "in a wide range of circumstances". The Fig. 3b model includes "the broadening caused by dispersion and radiometer effects" together with the x e^{-x} broadening of the 430 MHz average shape.
- **Low-frequency fate** (p. 77): at sufficiently low frequency the smeared radiation becomes the compact continuous source; the pulsar "will no longer be recognized by the characteristic pulsed radiation of a pulsar".
- **Angular size** (p. 79): "The theory gives the relation θ²_scat = 8c Δt/R between Δt and the apparent size of the source θ_scat, where R is the distance to the pulsar. At 81 MHz this relation predicts a value of θ_scat = 1.1 × 10⁻⁶ radian." Bell & Hewish (1967) measured 1 ± 0.5 × 10⁻⁶ rad. Drake gives no numerical value of R.
- **Remarks in discussion** (p. 83): the broadening "is non-linear in frequency and so observations at two frequencies are not enough".
- **References** (p. 83): Rankin et al. (1970), *Astrophys. J.* **162**, 707; Richards and Comella (1969), *Nature* **222**, 551.

## The 5.8 constructed model and the printed conditions

The 5.8 records build a constructed additive-cumulant model: propagation delay with density h(t) = (√2/W) x e^{-x} = (2t/W²) e^{-√2 t/W} (x = √2 t/W, Gamma(2,1) in x, mean √2 W, variance W², cumulants κ_n = a_n W^n), written as W = A x² with x = (81 MHz/f)² (so δ = 4 fixed and f_ref = 81 MHz), convolved with an independent intrinsic pulse profile whose mean, variance q(f) and higher cumulants c(f) may depend on frequency. The model assumes "an unwrapped isolated pulse with integrable normalized profile" (`mqr_58_frequency_access_noise_witness_20261224.md`, line 125). Its identifiability claims are about that constructed world.

| Item | MQR 5.8 constructed model | Printed source condition | Status |
|---|---|---|---|
| Kernel form | h(t) = (√2/W) x e^{-x}, x = √2 t/W, t ≥ 0 | Drake Eq. (1) p. 76: x e^{-x}, x = √2 Δt/W (radical over 2 only); intensity at Δt after a delta-function source | FACT (p. 76 inspected visually) |
| Provenance | cited as Drake (1971) Eq. (1) | Eq. (1) is Drake's report of a Rankin et al. (1970) fit; "the function which works best" among Gaussian, truncated exponential and half-Gaussian, assuming the 430 MHz observed shape is very nearly intrinsic | boundary: fitted phenomenology reported in a review |
| Frequency law | x = (81/f)², W = A x²: δ = 4 exactly at f_ref = 81 MHz | W = A₀(f₀/f)^δ with δ fitted: 4 best, 3.5 < δ < 4.5 about as good; A₀ = 0.85 at f₀ = 196 MHz | boundary: MQR fixes δ = 4 and moves the reference to 81 MHz |
| Reference scale | A is the free coefficient at 81 MHz | A₀ = 0.85 at f₀ = 196 MHz → A = 0.85 × (196/81)^4 = 29.14 ms at W(81 MHz) (28.72 ms at 81.5 MHz with f₀ = 196.5) | INFERENCE; 0.85 has no unit printed on p. 77 — ms taken from the Fig. 3a/3b axes [unit UNVERIFIED from that sentence] |
| Reference frequency | 81 MHz (channels 80.5, 81.5, 60, 40, 120, 160 MHz) | fitted profiles at 74, 111, 196, 318, 430 MHz | boundary: no MQR frequency is among the fitted profiles; f₀ = 196 vs 196.5 MHz is a 1.0% shift in W [Rankin caption 196.5 UNVERIFIED] |
| Intrinsic profile | free frequency-dependent mean a + bx, variance q(f), cumulants c(f) | one profile, the 430 MHz average shape, convolved; no frequency-dependent intrinsic shape | boundary: MQR's free intrinsic cumulants extend beyond Drake |
| Other broadening | not included; only kernel + intrinsic profile | Fig. 3b model includes dispersion and radiometer broadening as well | boundary |
| Pulse train | "unwrapped isolated pulse" / single-pulse centroid | periodic 33.09 ms (Richards & Comella 1969); main pulse ~250 μsec, interpulse, precursor; main–interpulse 13.37 ± 0.03 ms | see the period check below |
| Angular size check | θ = sqrt(8cW/R) with W(81.5) = 28.72 ms, R = 1.7 kpc → 1.146 × 10⁻⁶ rad | Drake p. 79: θ²_scat = 8cΔt/R, θ = 1.1 × 10⁻⁶ rad at 81 MHz; no R value printed | R = 1.7 kpc comes from Rankin et al. per MQR's record [UNVERIFIED]; Drake's numbers imply R ≈ 1.87 kpc for W = 29.14 ms (1.84 kpc for 28.72 ms), consistent with the 2-figure 1.1 × 10⁻⁶ |

## Period check: the isolated-pulse assumption at the reference band

With Drake's fitted scaling, W(81 MHz) = 29.14 ms and W(81.5 MHz) = 28.72 ms (the first from p. 77's f₀ = 196 MHz, the second from MQR's 196.5 MHz record). The kernel's mode is W/√2 ≈ 20.6 ms and its mean is √2 W ≈ 41.2 ms (40.6 ms at 81.5 MHz). The rotation period measured by Richards & Comella (1969) is 33.091121 ms, so at MQR's reference frequencies:

- W/P = 0.87–0.88, the kernel mode is 0.62 P, and the mean delay √2 W/P = 1.22–1.25 exceeds one period;
- the main-to-interpulse separation of 13.37 ms is less than W;
- Drake's Fig. 3b model profiles at 73.8 and 111.5 MHz are visibly smeared across more than a period, and Drake notes that at low enough frequency the pulsed radiation becomes a continuous source.

So the "unwrapped isolated pulse" of the constructed model is not the observation regime of the donor's 81 MHz point: at the very frequencies where MQR evaluates it, the scattering delay is comparable to or larger than the 33 ms period and the wrap-around is not negligible. This is an INFERENCE that combines Drake's fitted parameters with Richards & Comella's period; it does not alter the conditional identifiability results inside the constructed model, and it does not claim the source supports any real-data fit.

## What the sources also give, and do not give

- Given: a period and period derivative that fix the time scale (Richards & Comella 1969); three-component morphology, 74–430 MHz broadening profiles, the empirical x e^{-x} fit with δ = 4 ± 0.5, A₀ = 0.85 at 196 MHz, the dispersion measure, the angular-size relation, and the observational caution that two frequencies are not enough.
- Not given: any first-principles derivation of x e^{-x}; any measurement below 73.8 MHz; any observed pulse profile at 80.5, 81.5, 60, 40, 120 or 160 MHz; any statement of the pulsar distance; any support for frequency-dependent intrinsic moments; any treatment of the pulse-train wrap-around within the fitted kernel; any data from the Rankin et al. (1970) tables (not held here; not checked).
- The 5.8 records already label the kernel and δ = 4 "historical motivation, not verified physics". This reading confirms that label and adds the period-scale boundary above.

## Scope limits

Two sources read in full (Drake text layer plus four visually checked pages; Richards & Comella visual scan of two pages). No independent re-analysis of Rankin et al. (1970) data, of the original profiles, or of the optical/radio simultaneous experiment. Values marked [UNVERIFIED] were not printed in the inspected pages. No new theorem, no general theory, no originality or empirical certification claim; no phase promotion.

## Next direction (prospective subjective V/D/F/I/K, not probabilities)

| Candidate | V | D | F | I | K | reason |
|---|---:|---:|---:|---:|---:|---|
| reformulate the 5.8 convolution model on a periodic pulse train and test which identifiability claims survive wrap-around | .84 | .82 | .70 | .80 | .72 | the period check shows the isolated-pulse idealisation fails at the reference band |
| treat δ as a free parameter in 3.5..4.5 and check sensitivity of the variance/third-cumulant identification | .76 | .74 | .82 | .70 | .84 | source gives a range, not an exact 4 |
| obtain and read Rankin et al. (1970) to verify the attributed values (x = 2^1/2 Δt/W, f₀ = 196.5, W(81.5) = 0.029 s, R = 1.7 kpc) | .80 | .70 | .55 | .70 | .58 | currently second-hand through Drake and MQR's record |
| apply the same source-bridge reading to another historical donor line | .70 | .68 | .70 | .64 | .76 | repeatable custody pattern |
| promote to a new phase or terminology | .20 | .20 | .80 | .15 | .25 | no new scientific authority; hold |

## Reproduction

    sha256sum Drake_1971.pdf Richards_Comella_1969.pdf   # compare with the Drive 10_PAPERS hashes listed above
    python3 -c "print(0.85*(196/81)**4, 0.85*(196.5/81.5)**4)"   # W at 81 and 81.5 MHz in ms

Python 3.12; arithmetic of the scaling and period ratios in the table above uses the printed values only.
