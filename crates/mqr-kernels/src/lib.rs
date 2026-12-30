//! MQR 5.8 hot-path kernels (std only, no external crates).
//!
//! One numeric kernel replays the composite-Simpson accumulator shared by
//! `language/real/experiments/intrinsic_profile_access_v58.py`
//! (`_drake_moments_quad`, n = 100000) and
//! `language/real/experiments/waveform_cumulant_access_v58.py`
//! (`kernel_cumulants`, n = 400000):
//!
//! ```text
//! h = u_max / n
//! acc[0..=kmax] = 0
//! for i in 0..=n:
//!     u = i * h
//!     w = 1 if i in (0, n) else (4 if i odd else 2)
//!     base = u * exp(-u)
//!     t = W * u / sqrt(2)
//!     p = 1
//!     for k in 0..=kmax:
//!         acc[k] += w * base * p
//!         p *= t
//! ```
//!
//! The Python callers scale the returned accumulators afterwards (`v * h / 3`
//! in `kernel_cumulants`, `v * (h / 3)` in `_drake_moments_quad`), so the
//! kernel stops at the raw accumulators and the caller keeps its own rounding.
//!
//! # Parity
//!
//! The loop performs the same IEEE-754 binary64 operations in the same order
//! as the Python loop: `w * base * p` associates left in both languages, and
//! Rust never contracts `a * b + c` into a fused multiply-add unless `mul_add`
//! is written. `exp` and `sqrt(2.0)` call the platform libm, the same functions
//! CPython's `math` module binds, so on one host the accumulator bits equal the
//! Python loop's bits. The Python loader
//! (`language/real/experiments/mqr_kernels.py`) checks nothing at run time: the
//! bit-exactness is locked by `language/real/experiments/test_mqr_kernels_loader.py`
//! and by the frozen 5.8 receipts re-run in `test_v58_pulsar_receipts.py`.

/// Largest `kmax` accepted; the 5.8 receipts use `kmax <= 4`.
pub const MAX_KMAX: usize = 64;

/// Composite-Simpson raw accumulators `acc[0..=kmax]` for the Drake delay
/// kernel `u exp(-u)` on `[0, u_max]` with moment variable `t = W u / sqrt(2)`.
///
/// Returns `Err` for a non-finite `w`/`u_max`, `n == 0`, `n` not exactly
/// representable as `f64`, or `kmax > MAX_KMAX`.
pub fn simpson_accumulate(
    w: f64,
    n: u64,
    kmax: usize,
    u_max: f64,
) -> Result<Vec<f64>, &'static str> {
    if !w.is_finite() || !u_max.is_finite() {
        return Err("w and u_max must be finite");
    }
    if n == 0 {
        return Err("n must be >= 1");
    }
    if (n as f64) as u64 != n {
        return Err("n must be exactly representable as f64");
    }
    if kmax > MAX_KMAX {
        return Err("kmax exceeds MAX_KMAX");
    }
    let mut acc = vec![0.0f64; kmax + 1];
    let h = u_max / (n as f64);
    let root2 = std::f64::consts::SQRT_2;
    for i in 0..=n {
        let u = (i as f64) * h;
        let weight = if i == 0 || i == n {
            1.0
        } else if i % 2 == 1 {
            4.0
        } else {
            2.0
        };
        let base = u * (-u).exp();
        let t = (w * u) / root2;
        let mut p = 1.0f64;
        for slot in acc.iter_mut() {
            *slot += weight * base * p;
            p *= t;
        }
    }
    Ok(acc)
}

/// C ABI wrapper for `simpson_accumulate`.
///
/// Writes `kmax + 1` accumulators to `out` and returns `0` on success.
/// Returns `2` for a null `out` or `kmax > MAX_KMAX` (nothing written) and
/// `1` for any other rejected argument.
///
/// # Safety
///
/// `out` must point to `kmax + 1` writable, properly aligned `f64` values.
#[no_mangle]
pub unsafe extern "C" fn mqr_simpson_accumulate(
    w: f64,
    n: u64,
    kmax: u32,
    u_max: f64,
    out: *mut f64,
) -> i32 {
    if out.is_null() {
        return 2;
    }
    let kmax = kmax as usize;
    if kmax > MAX_KMAX {
        return 2;
    }
    match simpson_accumulate(w, n, kmax, u_max) {
        Ok(values) => {
            // SAFETY: the caller guarantees `out` has room for kmax + 1 f64s.
            std::ptr::copy_nonoverlapping(values.as_ptr(), out, values.len());
            0
        }
        Err(_) => 1,
    }
}
