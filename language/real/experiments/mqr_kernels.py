#!/usr/bin/env python3
"""ctypes loader for the std-only Rust hot-path kernel crate `crates/mqr-kernels`.

The two 5.8 pulsar-kernel scripts spend most of their pure-compute time in
the same composite-Simpson accumulator loop: `_drake_moments_quad` in
`intrinsic_profile_access_v58.py` (n = 100000, nine calls) and
`kernel_cumulants` in `waveform_cumulant_access_v58.py` (n = 400000, one
call). `crates/mqr-kernels` compiles that loop as a `cdylib` with no external
crates. This module finds the built shared library (`libmqr_kernels.so`,
`libmqr_kernels.dylib` or `mqr_kernels.dll`) under
`crates/mqr-kernels/target/{release,debug}/`, calls `mqr_simpson_accumulate`
through `ctypes`, and returns the raw Simpson accumulators. When the library
is missing or `MQR_KERNELS=0`, it falls back to the original pure-Python loop
(`simpson_accumulate_py`), so the scripts reproduce the frozen receipts on any
checkout with or without a Rust build.

The kernel replays the Python loop's binary64 operation order; on one host the
returned floats are bit-identical to `simpson_accumulate_py`
(`test_mqr_kernels_loader.py`). The caller scales the accumulators itself
(`v * h / 3` or `v * (h / 3)`), unchanged from the Python original.

Standard library only.
"""
from __future__ import annotations

import ctypes
import math
import os
import sys
from pathlib import Path

KERNELS_ENV = "MQR_KERNELS"
LIB_ENV = "MQR_KERNELS_LIB"
MAX_KMAX = 64
_LIB_NAMES = ("libmqr_kernels.so", "libmqr_kernels.dylib", "mqr_kernels.dll")

_LIB = None
_LOAD_TRIED = False
_LOAD_ERROR = None


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[3]


def _candidate_paths():
    override = os.environ.get(LIB_ENV)
    if override:
        yield Path(override)
    root = _repo_root() / "crates" / "mqr-kernels" / "target"
    for profile in ("release", "debug"):
        for name in _LIB_NAMES:
            yield root / profile / name


def _load_library():
    """Return the loaded cdylib or None; the result (and any error) is cached."""
    global _LIB, _LOAD_TRIED, _LOAD_ERROR
    if _LOAD_TRIED:
        return _LIB
    _LOAD_TRIED = True
    for path in _candidate_paths():
        if not path.is_file():
            continue
        try:
            lib = ctypes.CDLL(str(path))
            fn = lib.mqr_simpson_accumulate
            fn.argtypes = (ctypes.c_double, ctypes.c_uint64, ctypes.c_uint32,
                           ctypes.c_double, ctypes.POINTER(ctypes.c_double))
            fn.restype = ctypes.c_int
        except (OSError, AttributeError) as exc:
            _LOAD_ERROR = f"{path}: {exc}"
            continue
        _LIB = lib
        _LOAD_ERROR = None
        return _LIB
    return None


def available() -> bool:
    """True when MQR_KERNELS is not '0' and the kernel library is loaded."""
    if os.environ.get(KERNELS_ENV, "1").strip() == "0":
        return False
    return _load_library() is not None


def load_error() -> str | None:
    """Last library load error message, or None when loaded / not tried."""
    return _LOAD_ERROR


def reset_cache() -> None:
    """Forget the cached library handle (tests change MQR_KERNELS between calls)."""
    global _LIB, _LOAD_TRIED, _LOAD_ERROR
    _LIB = None
    _LOAD_TRIED = False
    _LOAD_ERROR = None


def simpson_accumulate_py(w: float, n: int, kmax: int, u_max: float = 80.0) -> list[float]:
    """Original pure-Python composite-Simpson accumulator loop (the fallback).

    Same loop, in the same order, as `_drake_moments_quad` (n = 100000) and the
    quadrature of `kernel_cumulants` (n = 400000) before the kernel was added:
    the integrand is u exp(-u) with moment variable t = w u / sqrt(2).
    """
    h = u_max / n
    acc = [0.0] * (kmax + 1)
    root2 = math.sqrt(2.0)
    for i in range(n + 1):
        u = i * h
        weight = 1.0 if i in (0, n) else (4.0 if i % 2 else 2.0)
        base = u * math.exp(-u)
        t = w * u / root2
        p = 1.0
        for k in range(kmax + 1):
            acc[k] += weight * base * p
            p *= t
    return acc


def simpson_accumulate(w: float, n: int, kmax: int, u_max: float = 80.0) -> list[float]:
    """Raw Simpson accumulators acc[0..=kmax]: cdylib when available, else Python."""
    if isinstance(n, bool) or not isinstance(n, int) or n < 1:
        raise ValueError("n must be an int >= 1")
    if isinstance(kmax, bool) or not isinstance(kmax, int) or not 0 <= kmax <= MAX_KMAX:
        raise ValueError(f"kmax must be an int in 0..{MAX_KMAX}")
    w = float(w)
    u_max = float(u_max)
    if not math.isfinite(w) or not math.isfinite(u_max):
        raise ValueError("w and u_max must be finite")
    if os.environ.get(KERNELS_ENV, "1").strip() == "0":
        return simpson_accumulate_py(w, n, kmax, u_max)
    lib = _load_library()
    if lib is None:
        return simpson_accumulate_py(w, n, kmax, u_max)
    out = (ctypes.c_double * (kmax + 1))()
    code = lib.mqr_simpson_accumulate(w, n, kmax, u_max, out)
    if code != 0:
        raise ValueError(f"mqr_simpson_accumulate rejected the arguments (code {code})")
    return [out[k] for k in range(kmax + 1)]
