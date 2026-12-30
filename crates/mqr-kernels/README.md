# mqr-kernels — std-only hot-path kernel for the MQR 5.8 Simpson loop

One numeric kernel, no external crates (`rlib` + `cdylib`):

```
mqr_simpson_accumulate(w, n, kmax, u_max, out) -> 0 ok | 1 rejected args | 2 bad pointer/kmax
```

It accumulates the five moments of the Drake delay kernel `u exp(-u)` on `[0, u_max]`
with moment variable `t = w u / sqrt(2)` — the composite-Simpson loop shared by

- `language/real/experiments/intrinsic_profile_access_v58.py::_drake_moments_quad`
  (n = 100000, kmax = 4, nine calls), and
- `language/real/experiments/waveform_cumulant_access_v58.py::kernel_cumulants`
  (n = 400000, kmax = 4, one call).

`language/real/experiments/mqr_kernels.py` finds the built library under
`crates/mqr-kernels/target/{release,debug}/` and calls it through `ctypes`; when it is
missing or `MQR_KERNELS=0`, the loader runs the original pure-Python loop. The callers
keep their own final scaling (`v * h / 3` or `v * (h / 3)`), so the receipts do not move.

## Parity

The kernel replays the Python loop's binary64 operations in the same order (`weight * base * p`
associates left in both languages; Rust does not contract `a * b + c` into an FMA without
`mul_add`). `exp` and `sqrt(2.0)` resolve to the platform libm that CPython's `math` binds, so on
one host the accumulators are bit-identical to the Python loop.

Checked by:

- `cargo test --offline --manifest-path crates/mqr-kernels/Cargo.toml` — analytic moments
  `E[t^k] = (w/√2)^k (k+1)!`, hand-evaluated n = 2 bits, Simpson O(h⁴) error scaling, FFI codes.
- `python3 -m unittest language/real/experiments/test_mqr_kernels_loader.py` — seeded random cases
  (`float.hex()` equality) and script stdout identical with kernel vs `MQR_KERNELS=0` (skipped when
  the cdylib is not built; the fallback then runs alone).
- `python3 -m unittest language/real/experiments/test_v58_pulsar_receipts.py` — the frozen
  2026-12-25 receipts reproduce field for field, with or without the kernel.

## Build

```sh
cargo build --offline --release --manifest-path crates/mqr-kernels/Cargo.toml
cargo test  --offline --manifest-path crates/mqr-kernels/Cargo.toml
cargo clippy --offline --manifest-path crates/mqr-kernels/Cargo.toml --all-targets -- -D warnings
```

No system C compiler is needed if a `zig cc` wrapper is available as the linker
(`CARGO_TARGET_X86_64_UNKNOWN_LINUX_GNU_LINKER`, PyPI `ziglang`). The crate has no build script
and no dependencies; `target/` and `Cargo.lock` are ignored.

## Measured before → after (2026-12-31, x86_64 Linux, single process, min of 5 reps)

| workload | Python ms | kernel ms | speedup | parity |
|---|---:|---:|---:|---|
| `_drake_moments_quad(W=1, n=100000, kmax=4)`, one call | 37.62 | 0.60 | 62.4× | exact |
| 9 `_drake_moments_quad` calls (main + swap_witness) | 332.9 | 5.36 | 62.1× | exact |
| `kernel_cumulants()` quadrature n = 400000, kmax = 4 | 149.9 | 2.43 | 61.7× | exact |
| 30 seeded synthetic `(w, n, kmax, u_max)` cases | 49.90 | 0.84 | 59.5× | exact |
| whole script: `intrinsic_profile_access_v58.py` | 392.7 | 36.6 | 10.7× | exact |
| whole script: `waveform_cumulant_access_v58.py` | 348.1 | 204.6 | 1.70× | exact |

The waveform script now spends most of its wall time in the optional numpy `convolution_witness`
block (unchanged: numpy is already vectorized and its pairwise summation order is not the Python
loop's). `parity` means the hex digest of all returned floats (or of the script's stdout JSON)
was identical between the two runs; `exact` is bit-exact.
