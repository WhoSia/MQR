#!/usr/bin/env python3
"""Controls for sequential_challenge_v58 and sequential_controls_v58 (Test E, 2026-12-31)."""
import json
import subprocess
import sys
import unittest
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import challenge_binomial_v58 as c  # noqa: E402
import sequential_challenge_v58 as s  # noqa: E402
import sequential_controls_v58 as x  # noqa: E402

F = Fraction
RECEIPT = REPO_ROOT / "data" / "mqr_58_sequential_challenge_results_20261231.json"
CONTROLS = REPO_ROOT / "data" / "mqr_58_sequential_controls_results_20261231.json"

def load(path):
    return json.loads(path.read_text(encoding="utf-8"))

class LatticeTest(unittest.TestCase):
    def test_lattice_matches_binomial_and_expectations(self):
        nothing = lambda n, k: "continue"
        ep0, _, w0, e0 = s.lattice(49, s.P0, nothing)
        self.assertEqual((ep0, e0), (0, 49))
        self.assertEqual(sum(w0[6:]), c.tails(49, 6, c.LOW)[0])
        self.assertEqual(s.lattice(49, s.P0, lambda n, k: "preserve" if n >= 1 else "continue")[3], 1)
        self.assertEqual(s.lattice(49, s.P1, nothing)[3], 49)
    def test_cap_one_hand_value(self):
        self.assertEqual(s.majority(1), (F(1, 20), F(4, 5), 1, 1))

class SprtTest(unittest.TestCase):
    def test_cap49_wald_band_fails_the_beta_limit(self):
        a, b, e0, e1 = s.majority(49)
        rec = load(RECEIPT)["cap49_majority"]
        self.assertLessEqual(a, s.ALPHA)
        self.assertGreater(b, s.ALPHA)
        self.assertEqual([float(a), float(b), float(e0), float(e1)],
                         [rec["alpha_float"], rec["beta_float"], rec["E0_float"], rec["E1_float"]])
    def test_cap49_optimal_terminal_still_fails(self):
        m, j, g, _, _, _, _ = s.terminal(49)
        self.assertGreater(m, s.ALPHA)
        self.assertEqual((j, float(g)), (5, 0.3592412812862029))
        self.assertFalse(load(RECEIPT)["cap49_optimal_terminal"]["qualifies"])
    def test_cap49_tuned_c52_is_the_first_qualifier(self):
        self.assertGreater(s.terminal(49, F(51))[0], s.ALPHA)
        m, j, g, al, be, e0, e1 = s.terminal(49, F(52))
        rec = load(RECEIPT)["cap49_tuned"]
        self.assertEqual((rec["c"], rec["j"], rec["qualifies"]), (52, 5, True))
        self.assertLessEqual(m, s.ALPHA)
        self.assertEqual((al, be), (m, m))
        self.assertEqual([float(m), float(e0), float(e1)], [rec["minimax_float"], rec["E0_float"], rec["E1_float"]])
    def test_wald_band_min_qualifying_caps_are_61_62(self):
        self.assertGreater(s.terminal(60)[0], s.ALPHA)
        self.assertLessEqual(s.terminal(61)[0], s.ALPHA)
        self.assertGreater(s.majority(61)[1], s.ALPHA)
        a, b, e0, e1 = s.majority(62)
        caps = load(CONTROLS)["min_qualifying_caps_wald_band"]
        self.assertEqual((caps["opt"]["cap"], caps["maj"]["cap"]), (61, 62))
        self.assertLessEqual(max(a, b), s.ALPHA)
        self.assertEqual([float(e0), float(e1)], [caps["maj"]["E0_float"], caps["maj"]["E1_float"]])
    def test_unbounded_sprt_between_lower_bound_and_49(self):
        a, b, e0, e1 = s.majority(800)
        lb0, lb1 = s.wald_bounds()
        self.assertLessEqual(max(a, b), s.ALPHA)
        self.assertEqual([lb0, lb1], [28.208534400024956, 18.958508792091024])
        self.assertTrue(lb0 < float(e0) < 49 and lb1 < float(e1) < 49)
    def test_naive_peeking_inflates_type_one_error(self):
        act, kcap = x.naive(49)
        _, _, w0, _ = s.lattice(49, s.P0, act)
        ep0 = s.lattice(49, s.P0, act)[0]
        _, er1, w1, _ = s.lattice(49, s.P1, act)
        a, b = ep0 + sum(w0[kcap:]), er1 + sum(w1[:kcap])
        rec = load(CONTROLS)["naive_peeking"]
        self.assertGreater(a, s.ALPHA)
        self.assertEqual([float(a), float(b), str(a)], [rec["type1_float"], rec["type2_float"], rec["type1_exact"]])
    def test_worst_p_grid_and_dp_match_receipt(self):
        grids = load(CONTROLS)["worst_E_p_grid_exact"]
        for name, nmax, cc in (("cap49_band19", 49, s.A), ("cap49_c52", 49, F(52)),
                               ("cap61_band19", 61, s.A), ("cap62_band19", 62, s.A)):
            e, j = x.worst_p_grid(nmax, cc)
            self.assertEqual((float(e), f"{j}/100"), (grids[name]["E_float"], grids[name]["p"]))
        for M, lam in ((8, F(1, 2)), (10, F(1, 3)), (10, F(7, 10))):
            self.assertEqual(x.bayes_seq(M, lam), x.bayes_fixed(M, lam))
    def test_receipts_reproduce_from_the_scripts(self):
        for script, path in (("sequential_challenge_v58.py", RECEIPT), ("sequential_controls_v58.py", CONTROLS)):
            out = subprocess.run([sys.executable, str(HERE / script)],
                                 capture_output=True, text=True, check=True).stdout
            self.assertEqual(json.loads(out), load(path))


if __name__ == "__main__":
    unittest.main()
