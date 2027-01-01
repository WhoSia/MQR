#!/usr/bin/env python3
"""Controls for the t-null module of the studentized gap statistic (MQR 5.8, 2027-01-02)."""
import json
import math
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

try:
    import mpmath
except ImportError:  # the 50-digit cross-check is optional
    mpmath = None

import studentized_gap_v58 as s  # noqa: E402
from eprocess_gap_v58 import LAMBDAS, e_process, pre_window_var  # noqa: E402

RECEIPT = REPO_ROOT / "data" / "mqr_58_studentized_gap_results_20270102.json"


class NullLawTest(unittest.TestCase):
    def test_studentized_squared_is_the_pipeline_square(self):
        returns = [0.01, -0.02, 0.015, 0.005, 0.03, -0.011]
        v = pre_window_var(returns, 5, 4)
        self.assertAlmostEqual(s.studentized_squared(returns, 5, 4, dt=2.0), returns[5] ** 2 / (2.0 * v), places=15)

    def test_studentized_squared_keeps_the_pre_gap_boundary(self):
        with self.assertRaises(ValueError):
            s.studentized_squared([0.1, 0.1, 0.2], 2, 5)
        with self.assertRaises(ValueError):
            s.studentized_squared([0.01, 0.02, 0.03], 2, 2, dt=0.0)

    def test_threshold_hits_the_level_exactly(self):
        for alpha in s.ALPHAS:
            got = e_process([s.one_step_threshold(alpha)])[1]
            self.assertLess(abs(got / (1.0 / alpha) - 1.0), 1e-12)

    def test_threshold_grows_as_alpha_shrinks(self):
        self.assertGreater(s.one_step_threshold(0.01), s.one_step_threshold(0.05))

    def test_f_tail_meets_chi_square_when_nu_is_large(self):
        th = s.one_step_threshold(0.05)
        chi2_one = math.erfc(math.sqrt(th / 2.0))  # P(chi^2_1 >= th)
        self.assertLess(abs(s.f_tail(th, 99999) / chi2_one - 1.0), 1e-3)

    def test_small_windows_exceed_alpha_at_one_step(self):
        for nu in (1, 2):
            self.assertGreater(s.f_tail(s.one_step_threshold(0.05), nu), 0.05)
        for nu in (1, 2, 4):
            self.assertGreater(s.f_tail(s.one_step_threshold(0.01), nu), 0.01)
        self.assertLess(s.f_tail(s.one_step_threshold(0.05), 4), 0.05)

    def test_denominator_mass_is_the_chi_square_cdf(self):
        self.assertAlmostEqual(s.denominator_mass(0.375, 4), 0.4421745996289252, places=14)
        masses = [s.denominator_mass(0.375, nu) for nu in (1, 4, 99)]
        self.assertEqual(masses, sorted(masses, reverse=True))

    def test_bad_inputs_are_refused(self):
        for call in (lambda: s.f_tail(0.0, 4), lambda: s.f_tail(1.0, 0), lambda: s.denominator_mass(0.5, 4),
                     lambda: s.one_step_threshold(1.0), lambda: s.truncated_moment(-0.1, 4, 10.0)):
            with self.assertRaises(ValueError):
                call()

    def test_truncated_moment_grows_with_the_cutoff(self):
        vals = [s.truncated_moment(0.0625, 4, z) for z in (10, 100, 300, 1000)]
        self.assertEqual(vals, sorted(vals))
        self.assertGreater(vals[-1], 1e15)
