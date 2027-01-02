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


class FamiliesTest(unittest.TestCase):
    def test_controls_and_weight_families_cross_the_floor(self):
        self.assertGreaterEqual(c.coverage(c.TRUE_RATIO), 1 - c.ALPHA)
        self.assertGreaterEqual(c.coverage(F(1), q=c.Q, r=c.Q), 1 - c.ALPHA)
        self.assertLess(c.coverage(F(1)), 1 - c.ALPHA)
        self.assertLess(c.coverage(c.clip_ratio(F(1))), 1 - c.ALPHA)
        self.assertGreater(c.coverage(c.clip_ratio(F(2))), 1 - c.ALPHA)
        self.assertLess(c.coverage(c.mixture_ratio(F(1, 2))), 1 - c.ALPHA)
        self.assertGreater(c.coverage(c.mixture_ratio(F(3, 4))), 1 - c.ALPHA)

    def test_tv_ball_sweep_respects_the_bound_and_finds_a_breach(self):
        ball = c.tv_ball()
        self.assertGreaterEqual(ball["min_bound_slack"], 0)
        self.assertLess(ball["min_coverage"], float(1 - c.ALPHA))
        self.assertAlmostEqual(ball["delta_star"], 10 / 48)
        self.assertTrue(all(row["coverage"] >= 1 - float(c.ALPHA) - row["delta"] - 1e-12
                            for row in ball["rows"]))

    def test_split_pilot_grows_with_pilot_size_and_breaches_at_two(self):
        vals = [c.plug_in_split(s) for s in (2, 3, 4, 16)]
        self.assertEqual(vals, sorted(vals))
        self.assertLess(vals[0], 1 - c.ALPHA)
        self.assertGreater(vals[-1], 1 - c.ALPHA)
        self.assertLess(c.plug_in_insample(8), 1)

    def test_two_test_points_break_simultaneous_coverage_bonferroni_repairs(self):
        q1, q2 = c.simultaneous_two_test_points(c.ALPHA)
        h1, h2 = c.simultaneous_two_test_points(c.ALPHA / 2)
        self.assertGreaterEqual(q1, 1 - c.ALPHA)
        self.assertLess(q2, 1 - c.ALPHA)
        self.assertGreaterEqual(h2, 1 - c.ALPHA)
        self.assertGreater(h1, q1)


class RepairTest(unittest.TestCase):
    def test_tv_inflation_restores_coverage_for_misspecified_weights(self):
        for rho in (c.clip_ratio(F(4, 3)), c.clip_ratio(F(3, 2)), c.clip_ratio(F(2)),
                    c.mixture_ratio(F(5, 8)), c.mixture_ratio(F(6, 8)), c.mixture_ratio(F(7, 8))):
            d = c.tv_gap(rho)
            self.assertLess(d, c.ALPHA)
            self.assertGreaterEqual(c.coverage(rho, c.ALPHA - d), 1 - c.ALPHA)

    def test_clopper_pearson_grid_interval_covers_every_rational_p(self):
        n = 4
        for j in range(0, 21):
            p = F(j, 20)
            mass = sum(F(math.comb(n, k)) * p ** k * (1 - p) ** (n - k)
                       for k in range(n + 1)
                       if c.cp_interval(k, n)[0] <= p <= c.cp_interval(k, n)[1])
            self.assertGreaterEqual(mass, 1 - c.BETA)
        self.assertEqual(c.cp_interval(6, 24), (F(19, 200), F(47, 100)))
        self.assertEqual(c.cp_interval(0, 8)[0], 0)
        self.assertEqual(c.cp_interval(8, 8)[1], 1)

    def test_data_driven_repair_is_valid_and_vacuous_at_alpha_quarter(self):
        rep = c.data_driven_repair(16)
        self.assertTrue(rep["guaranteed"])
        self.assertEqual(rep["coverage"], 1.0)
        self.assertEqual(rep["vacuous_prob"], 1.0)


class ReceiptTest(unittest.TestCase):
    def test_receipt_matches_module_output(self):
        recorded = json.loads(RECEIPT.read_text(encoding="utf-8"))
        self.assertEqual(recorded, json.loads(json.dumps(c.build_results())))

    def test_receipt_records_breaches_controls_and_repairs(self):
        r = json.loads(RECEIPT.read_text(encoding="utf-8"))
        self.assertGreaterEqual(r["controls"]["oracle_shift"], 0.75)
        self.assertGreaterEqual(r["controls"]["no_shift_unweighted"], 0.75)
        self.assertLess(r["controls"]["unweighted_shift"], 0.75)
        self.assertTrue(any(row["breach"] for row in r["clip_cap"]))
        self.assertTrue(any(not row["breach"] for row in r["clip_cap"]))
        self.assertTrue(all(row["valid"] for row in r["repair_tv_inflation"]))
        self.assertTrue(r["repair_data_driven"]["alpha_half_pilot24"]["guaranteed"])
        self.assertTrue(r["repair_data_driven"]["alpha_half_pilot32"]["guaranteed"])
        self.assertLess(r["cross_lane_two_test_points"]["alpha_quarter"]["simultaneous"], 0.75)
        self.assertGreaterEqual(r["cross_lane_two_test_points"]["alpha_eighth_bonferroni"]["simultaneous"], 0.75)


if __name__ == "__main__":
    unittest.main()
