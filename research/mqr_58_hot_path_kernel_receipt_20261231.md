# MQR 5.8 — Hot-Path Kernel Receipt: std-only Rust Simpson Accumulator (`crates/mqr-kernels`)

2026-12-31 · Implementation and measurement receipt; no new preregistered claim. Base: main `018f12a`.

Code: [`crates/mqr-kernels/`](../crates/mqr-kernels/README.md) (`rlib` + `cdylib`, std only, no dependencies, no build script). Loader: [`language/real/experiments/mqr_kernels.py`](../language/real/experiments/mqr_kernels.py) (`ctypes`, `MQR_KERNELS=0` fallback to the original pure-Python loop). Callers wired: `_drake_moments_quad` in [`intrinsic_profile_access_v58.py`](../language/real/experiments/intrinsic_profile_access_v58.py) and the quadrature of `kernel_cumulants` in [`waveform_cumulant_access_v58.py`](../language/real/experiments/waveform_cumulant_access_v58.py). Benchmark: [`language/real/experiments/bench_mqr_kernels.py`](../language/real/experiments/bench_mqr_kernels.py).

## Profile first (cProfile on the committed scripts, 2026-12-31, Python 3.12.16)

| script | total (cProfile) | hot function | cumtime | calls |
|---|---:|---|---:|---:|
| `waveform_cumulant_access_v58.py` | 0.904 s | `kernel_cumulants` composite-Simpson loop, n = 400000, kmax = 4 | 0.539 s | 1 |
| | | `convolution_witness` / `_joint_moments` (numpy) | 0.353 s | 2 |
| `intrinsic_profile_access_v58.py` | 0.642 s | `_drake_moments_quad`, n = 100000, kmax = 4 | 0.628 s | 9 |

The two Python loops are the top pure-compute cost (900,009 `math.exp` calls in intrinsic_profile; 400,001 in waveform). The numpy convolution witness is already vectorized (its pairwise summation order is not the Python loop's) and was left unchanged.

## Before → after (x86_64 Linux, glibc, single process; min of 5 reps; script wall median of 3)

| workload | Python ms | kernel ms | speedup | parity |
|---|---:|---:|---:|---|
| `_drake_moments_quad(W=1.0, n=100000, kmax=4)`, one call | 37.62 | 0.60 | 62.4× | exact |
| 9 `_drake_moments_quad` calls (main + `swap_witness`) | 332.9 | 5.36 | 62.1× | exact |
| `kernel_cumulants()` quadrature n = 400000, kmax = 4 | 149.9 | 2.43 | 61.7× | exact |
| 30 seeded synthetic `(w, n, kmax, u_max)` cases | 49.90 | 0.84 | 59.5× | exact |
| whole script: `intrinsic_profile_access_v58.py` | 392.7 | 36.6 | 10.7× | exact |
| whole script: `waveform_cumulant_access_v58.py` | 348.1 | 204.6 | 1.70× | exact |

`parity = exact` means the hex digest of every returned float (and of each script's stdout JSON, `0212c20337e451ad…` and `c7be39d39e58dfdc…` — the SHA-256 prefixes of the frozen receipts) was identical in the two modes. The waveform script wall clock is now dominated by its numpy convolution block; the kernel removes the quadrature cost only.

## Parity evidence

- `cargo test --offline --manifest-path crates/mqr-kernels/Cargo.toml` — 7 tests: analytic moments `E[t^k] = (w/√2)^k (k+1)!`, hand-evaluated n = 2 bits, O(h⁴) error scaling, determinism, argument validation, FFI codes.
- `python3 -m unittest language/real/experiments/test_mqr_kernels_loader.py` — 6 tests: seeded 27-case `float.hex()` equality, script stdout identical with kernel vs `MQR_KERNELS=0`, validation, fallback.
- `python3 -m unittest language/real/experiments/test_v58_pulsar_receipts.py` — the frozen 2026-12-25 receipts reproduce field for field both with the kernel and with `MQR_KERNELS=0`.
- Full suite `python3 -m unittest discover -s language/real/experiments -p 'test_*.py'` — OK with the kernel and with `MQR_KERNELS=0`.

The kernel replays the Python loop's binary64 operations in the same order (`weight * base * p` left-associative; Rust contracts no FMA without `mul_add`) and calls the platform libm `exp`/`sqrt` that CPython's `math` binds. Bit-exactness is therefore a same-host statement.

## Build and platform caveats (honest)

- This environment had no system C compiler or linker: the release cdylib was built with `cargo build --offline --release` using a `zig cc` linker wrapper from PyPI `ziglang` 0.17.1 (`CARGO_TARGET_X86_64_UNKNOWN_LINUX_GNU_LINKER`); rustc/cargo 1.101.0, `cargo clippy --offline --all-targets -- -D warnings` clean.
- On another host with a different libm, `exp` may differ in the last bit, so the exact-equality receipt tests could fail there when the crate is built; `MQR_KERNELS=0` restores the pure-Python path and CI (which does not build `crates/`) runs the fallback only.
- `.github/workflows/` is untouched: the existing `Real-Language CI` triggers on `language/real/**`, builds `language/real/Cargo.toml` and runs its `.real` fixtures; it does not build `crates/mqr-kernels` or run the Python suites. The crate is optional at runtime and the fallback keeps every receipt reproducible on a checkout without a Rust build.
- `target/` and `Cargo.lock` are ignored by `crates/mqr-kernels/.gitignore` and are not committed.
