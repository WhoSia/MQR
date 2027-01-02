#!/usr/bin/env python3
"""Controls for the exact weighted-conformal estimated-weight module (MQR 5.8 lane B)."""
import itertools
import json
import math
import sys
import unittest
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import conformal_weight_v58 as c  # noqa: E402

RECEIPT = REPO_ROOT / "data" / "mqr_58_conformal_weight_results_20270102.json"


def brute_force_coverage(ratio, alpha, q, r, p0, p1, n):
    """Enumerate every calibration sequence (X_i, Y_i) and the test point, exact."""
    kk = len(p0)
    outcomes = []
    for x, p in ((0, p0), (1, p1)):
        for y in range(kk):
            px = (1 - q) if x == 0 else q
            if p[y]:
                outcomes.append((x, y, px * p[y]))
    total = F(0)
    for seq in itertools.product(outcomes, repeat=n):
        pr = F(1)
        for _, _, w in seq:
            pr *= w
        W = sum((ratio if x else 1) for x, _, _ in seq)
        for xt, pt in ((0, p0), (1, p1)):
            wx = ratio if xt else 1
            for yt in range(kk):
                if pt[yt] == 0:
                    continue
                mass = sum((ratio if x else 1) for x, y, _ in seq if y >= yt)
                covered = (mass + wx) > alpha * (W + wx) or yt == 0
                total += pr * pt[yt] * ((1 - r) if xt == 0 else r) * int(covered)
    return total


class CoverageExactnessTest(unittest.TestCase):
    def test_coverage_matches_brute_force_enumeration(self):
        kw = dict(alpha=F(1, 4), q=F(1, 4), r=F(3, 4), p0=(F(1, 2), F(1, 2)),
                  p1=(F(1, 4), F(3, 4)), n=4)
        for ratio in (F(1), F(3), F(9)):
            self.assertEqual(c.coverage(ratio, **kw), brute_force_coverage(ratio, **kw))

    def test_oracle_weight_coverage_is_at_least_one_minus_alpha(self):
        for kk, n, alpha in ((2, 6, F(1, 4)), (3, 6, F(1, 5)), (4, 4, F(1, 3))):
            p0 = tuple(F(1, kk) for _ in range(kk))
            p1 = tuple(F(kk - 1, kk) if y == kk - 1 else F(1, kk * (kk - 1)) for y in range(kk))
            self.assertGreaterEqual(c.coverage(c.TRUE_RATIO, alpha, c.Q, c.R, p0, p1, n), 1 - alpha)

    def test_tv_gap_bound_holds_on_a_ratio_grid(self):
        for ratio in (F(1), F(2), F(3), F(5), F(9), F(12), F(1, 2)):
            cov = c.coverage(ratio)
            self.assertGreaterEqual(cov, 1 - c.ALPHA - c.tv_gap(ratio))

    def test_tv_gap_and_family_identities(self):
        self.assertEqual(c.tv_gap(c.TRUE_RATIO), 0)
        self.assertEqual(c.tv_gap(F(1)), F(1, 2))
        self.assertEqual(c.clip_ratio(F(1, 3)), 1)
        self.assertEqual(c.clip_ratio(F(3)), 9)
        self.assertEqual(c.mixture_ratio(F(0)), 1)
        self.assertEqual(c.mixture_ratio(F(1)), 9)
        for lam in (F(1, 8), F(1, 2), F(7, 8)):
            self.assertEqual(c.tv_gap(c.mixture_ratio(lam)), (1 - lam) / 2)
        self.assertEqual(c.target_ratio(c.R), c.TRUE_RATIO)

    def test_coverage_validates_its_inputs(self):
        with self.assertRaises(ValueError):
            c.coverage(F(0))
        with self.assertRaises(ValueError):
            c.coverage(F(1), alpha=F(1))
        self.assertEqual(c.coverage(F(1), alpha=F(0)), 1)
        self.assertEqual(c.coverage(F(1), alpha=F(-1, 4)), 1)


