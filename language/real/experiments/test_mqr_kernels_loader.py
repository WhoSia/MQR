#!/usr/bin/env python3
"""Parity and fallback tests for the ctypes kernel loader (mqr_kernels.py).

Run: python3 -m unittest language/real/experiments/test_mqr_kernels_loader.py

The Rust crate `crates/mqr-kernels` is optional at test time: when its cdylib
is not built (e.g. a CI checkout that only runs the Python gates) the loader
returns the original pure-Python loop and the parity tests are skipped; the
dispatch tests still pass through the fallback. When the library is built, the
kernel and the Python loop must agree bit for bit (float.hex() equality).
"""
from __future__ import annotations

import math
import os
import random
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import mqr_kernels  # noqa: E402


def _hex(values: list[float]) -> list[str]:
    return [v.hex() for v in values]


class _EnvCase(unittest.TestCase):
    def setUp(self) -> None:
        self._saved = os.environ.get(mqr_kernels.KERNELS_ENV)
        mqr_kernels.reset_cache()

    def tearDown(self) -> None:
        if self._saved is None:
            os.environ.pop(mqr_kernels.KERNELS_ENV, None)
        else:
            os.environ[mqr_kernels.KERNELS_ENV] = self._saved
        mqr_kernels.reset_cache()


class FallbackTest(_EnvCase):
    def test_env_zero_forces_python_loop(self) -> None:
        os.environ[mqr_kernels.KERNELS_ENV] = "0"
        mqr_kernels.reset_cache()
        self.assertFalse(mqr_kernels.available())
        got = mqr_kernels.simpson_accumulate(0.25, 200, 3, 80.0)
        want = mqr_kernels.simpson_accumulate_py(0.25, 200, 3, 80.0)
        self.assertEqual(_hex(got), _hex(want))

    def test_tiny_n_python_reference_values(self) -> None:
        # n = 2, kmax = 0, u_max = 1: Simpson on three points, weights 1, 4, 1.
        acc = mqr_kernels.simpson_accumulate_py(1.0, 2, 0, 1.0)
        base1 = 0.5 * math.exp(-0.5)
        base2 = 1.0 * math.exp(-1.0)
        want = 4.0 * base1 + base2
        self.assertAlmostEqual(acc[0], want, places=12)
        self.assertEqual(len(acc), 1)

    def test_validation(self) -> None:
        for bad in (0, -1, True, 1.5):
            with self.assertRaises(ValueError):
                mqr_kernels.simpson_accumulate(1.0, bad, 4)  # type: ignore[arg-type]
        for bad_k in (-1, 65, True):
            with self.assertRaises(ValueError):
                mqr_kernels.simpson_accumulate(1.0, 10, bad_k)  # type: ignore[arg-type]
        for bad_w in (float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                mqr_kernels.simpson_accumulate(bad_w, 10, 4)


class KernelParityTest(_EnvCase):
    def setUp(self) -> None:
        super().setUp()
        os.environ.pop(mqr_kernels.KERNELS_ENV, None)
        mqr_kernels.reset_cache()
        if not mqr_kernels.available():
            self.skipTest("crates/mqr-kernels cdylib not built; fallback only")

    def test_seeded_random_cases_bit_exact(self) -> None:
        rng = random.Random(20261231)
        cases = [(1.0, 100000, 4, 80.0), (1.0, 400000, 4, 80.0), (0.0, 7, 2, 1.0)]
        for _ in range(24):
            w = rng.choice([0.001, 0.01, 0.05, 0.1, 0.25, 0.7, 1.0, 2.5, 9.0])
            n = rng.choice([1, 2, 3, 10, 101, 1000, 5432, 20000])
            kmax = rng.randint(0, 6)
            u_max = rng.choice([1.0, 7.5, 80.0])
            cases.append((w, n, kmax, u_max))
        for w, n, kmax, u_max in cases:
            got = mqr_kernels.simpson_accumulate(w, n, kmax, u_max)
            want = mqr_kernels.simpson_accumulate_py(w, n, kmax, u_max)
            self.assertEqual(_hex(got), _hex(want), f"case w={w} n={n} kmax={kmax} u_max={u_max}")

    def test_drake_quad_script_function_matches_reference(self) -> None:
        import intrinsic_profile_access_v58 as ip
        got = ip._drake_moments_quad(1.0, 4, n=1000)
        acc = mqr_kernels.simpson_accumulate_py(1.0, 1000, 4, 80.0)
        h3 = (80.0 / 1000) / 3.0
        self.assertEqual(_hex(got), _hex([v * h3 for v in acc]))

    def test_script_stdout_identical_kernel_vs_fallback(self) -> None:
        env_kernel = {k: v for k, v in os.environ.items() if k != mqr_kernels.KERNELS_ENV}
        env_py = dict(env_kernel, **{mqr_kernels.KERNELS_ENV: "0"})
        for name in ("intrinsic_profile_access_v58.py", "waveform_cumulant_access_v58.py"):
            with self.subTest(script=name):
                a = subprocess.run([sys.executable, str(HERE / name)], capture_output=True,
                                   text=True, check=True, env=env_kernel, timeout=180)
                b = subprocess.run([sys.executable, str(HERE / name)], capture_output=True,
                                   text=True, check=True, env=env_py, timeout=180)
                self.assertEqual(a.stdout, b.stdout)


if __name__ == "__main__":
    unittest.main()
