//! Unit and boundary tests for the MQR 5.8 Simpson accumulator kernel.
//!
//! These tests pin the arithmetic contract the Python loader relies on. The
//! bit-for-bit comparison against the Python loop lives in
//! `language/real/experiments/test_mqr_kernels_loader.py`.

use mqr_kernels::{mqr_simpson_accumulate, simpson_accumulate, MAX_KMAX};

const U_MAX: f64 = 80.0;

fn scaled(w: f64, n: u64, kmax: usize) -> Vec<f64> {
    let h = U_MAX / n as f64;
    let h3 = h / 3.0;
    simpson_accumulate(w, n, kmax, U_MAX)
        .expect("valid arguments")
        .into_iter()
        .map(|v| v * h3)
        .collect()
}

#[test]
fn analytic_moments_at_w1() {
    // E[t^k] = (W/sqrt(2))^k (k+1)! for the Drake kernel at W: 1, sqrt2, 3, 6 sqrt2, 30.
    let m = scaled(1.0, 100_000, 4);
    let s2 = std::f64::consts::SQRT_2;
    let expected = [1.0, s2, 3.0, 6.0 * s2, 30.0];
    for (k, want) in expected.iter().enumerate() {
        let rel = (m[k] - want).abs() / want;
        assert!(rel < 1e-10, "k={k} got {} want {want} rel {rel}", m[k]);
    }
}

#[test]
fn small_n_matches_hand_evaluated_simpson() {
    // n = 2, kmax = 0, u_max = 1, w arbitrary (k = 0 ignores t).
    let h = 1.0 / 2.0;
    let acc = simpson_accumulate(3.5, 2, 0, 1.0).unwrap();
    let base1 = 0.5 * (-0.5f64).exp();
    let base2 = 1.0 * (-1.0f64).exp();
    let mut want = 0.0f64;
    want += 1.0 * 0.0 * 1.0; // i = 0
    want += 4.0 * base1 * 1.0; // i = 1
    want += 1.0 * base2 * 1.0; // i = 2
    assert_eq!(acc[0].to_bits(), want.to_bits());
    let scaled_want = want * h / 3.0;
    assert_eq!((acc[0] * h / 3.0).to_bits(), scaled_want.to_bits());
}

#[test]
fn small_n_matches_hand_evaluated_second_moment() {
    // n = 2, kmax = 1, u_max = 1, w = 1, check the k = 1 accumulation order.
    let h = 1.0 / 2.0;
    let s2 = std::f64::consts::SQRT_2;
    let acc = simpson_accumulate(1.0, 2, 1, 1.0).unwrap();
    let b1 = 0.5 * (-0.5f64).exp();
    let b2 = 1.0 * (-1.0f64).exp();
    let t1 = (1.0 * 0.5) / s2;
    let t2 = (1.0 * 1.0) / s2;
    let mut want1 = 0.0f64;
    want1 += 4.0 * b1 * 1.0;
    want1 += 1.0 * b2 * 1.0;
    let mut want2 = 0.0f64;
    want2 += 4.0 * b1 * t1;
    want2 += 1.0 * b2 * t2;
    assert_eq!(acc[0].to_bits(), want1.to_bits());
    assert_eq!(acc[1].to_bits(), want2.to_bits());
    let _ = h;
}

#[test]
fn simpson_error_shrinks_with_n() {
    let e = |n: u64| {
        let h = U_MAX / n as f64;
        let m = simpson_accumulate(1.0, n, 0, U_MAX).unwrap()[0] * h / 3.0;
        (m - 1.0).abs()
    };
    let e100 = e(100);
    let e1000 = e(1000);
    assert!(e1000 < e100 / 1_000.0, "e100={e100} e1000={e1000}");
}

#[test]
fn deterministic_bits_across_calls() {
    let a = simpson_accumulate(0.25, 20_000, 4, U_MAX).unwrap();
    let b = simpson_accumulate(0.25, 20_000, 4, U_MAX).unwrap();
    let ab: Vec<u64> = a.iter().map(|v| v.to_bits()).collect();
    let bb: Vec<u64> = b.iter().map(|v| v.to_bits()).collect();
    assert_eq!(ab, bb);
}

#[test]
fn rejects_bad_arguments() {
    assert!(simpson_accumulate(1.0, 0, 4, U_MAX).is_err());
    assert!(simpson_accumulate(1.0, 10, MAX_KMAX + 1, U_MAX).is_err());
    assert!(simpson_accumulate(f64::NAN, 10, 4, U_MAX).is_err());
    assert!(simpson_accumulate(1.0, 10, 4, f64::INFINITY).is_err());
}

#[test]
fn ffi_wrapper_roundtrip_and_error_codes() {
    let mut out = [0.0f64; 5];
    let code = unsafe { mqr_simpson_accumulate(1.0, 2_000, 4, U_MAX, out.as_mut_ptr()) };
    assert_eq!(code, 0);
    let rust = simpson_accumulate(1.0, 2_000, 4, U_MAX).unwrap();
    for k in 0..=4 {
        assert_eq!(out[k].to_bits(), rust[k].to_bits());
    }
    // null pointer and oversized kmax -> 2; rejected arguments -> 1.
    let null_ptr = std::ptr::null_mut();
    assert_eq!(unsafe { mqr_simpson_accumulate(1.0, 10, 4, U_MAX, null_ptr) }, 2);
    assert_eq!(
        unsafe { mqr_simpson_accumulate(1.0, 10, (MAX_KMAX + 1) as u32, U_MAX, out.as_mut_ptr()) },
        2
    );
    assert_eq!(unsafe { mqr_simpson_accumulate(1.0, 0, 4, U_MAX, out.as_mut_ptr()) }, 1);
}
