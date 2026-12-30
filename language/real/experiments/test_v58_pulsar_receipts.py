#!/usr/bin/env python3
"""Reproduction and reference-band boundary lock for the MQR 5.8 pulsar-kernel receipts.

Run: python3 -m unittest language/real/experiments/test_v58_pulsar_receipts.py

Two checks:

1. waveform_cumulant_access_v58.py and intrinsic_profile_access_v58.py are re-run
   in a subprocess; their JSON stdout must equal the frozen
   data/mqr_58_*_results_*.json receipt field for field, and each receipt file
   must keep the SHA-256 recorded in the 2026-12-25 receipt commits. The
   waveform conductor needs numpy for its convolution_witness block (that
   block records "available": false without numpy, so only that block is
   skipped when numpy is absent; every other block is still compared).
2. The reference-band arithmetic of
   research/mqr_58_primary_pulsar_source_bridge_20261229.md is recomputed from
   the printed source values: W = 0.85 ms * (196 MHz / f)^4 at f = 81 and
   81.5 MHz (Drake 1971 p. 77: A0 = 0.85 at f0 = 196 MHz, delta = 4), against the
   Richards & Comella (1969) period P = 0.033091121 s. Drake's p. 77 does not
   print a unit for 0.85; milliseconds are taken from the Fig. 3 axes and are
   marked UNVERIFIED in that note. The wrap-around conclusion is an INFERENCE
   from those printed parameters, not a new physical claim.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import math
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]

RECEIPTS = {
    "waveform_cumulant_access_v58.py": (
        "data/mqr_58_waveform_cumulant_results_20261225.json",
        "c7be39d39e58dfdc8426fa898f5f453cb5b859c111654592ac33a04e76998107",
    ),
    "intrinsic_profile_access_v58.py": (
        "data/mqr_58_intrinsic_profile_results_20261225.json",
        "0212c20337e451ad11abed3ba680a0e3c34c5498b744d56b7394d354b7a8a72c",
    ),
}
PERIOD_S = 0.033091121


def run_script(name: str) -> dict:
    done = subprocess.run([sys.executable, str(HERE / name)], capture_output=True,
                          text=True, check=False, timeout=120)
    if done.returncode != 0:
        raise AssertionError(f"{name} exited {done.returncode}: {done.stderr[-300:]}")
    return json.loads(done.stdout)


class ReceiptReproductionTests(unittest.TestCase):
    def _check(self, script: str, receipt_path: str, sha256: str) -> None:
        receipt = REPO_ROOT / receipt_path
        self.assertEqual(hashlib.sha256(receipt.read_bytes()).hexdigest(), sha256)
        stored = json.loads(receipt.read_text(encoding="utf-8"))
        produced = run_script(script)
        if importlib.util.find_spec("numpy") is None:
            for block in ("convolution_witness",):
                stored.pop(block, None)
                produced.pop(block, None)
        self.assertEqual(produced, stored)

    def test_waveform_cumulant_receipt_reproduces(self) -> None:
        self._check("waveform_cumulant_access_v58.py", *RECEIPTS["waveform_cumulant_access_v58.py"])

    def test_intrinsic_profile_receipt_reproduces(self) -> None:
        self._check("intrinsic_profile_access_v58.py", *RECEIPTS["intrinsic_profile_access_v58.py"])


class ReferenceBandPeriodBoundaryTests(unittest.TestCase):
    FITS = ((196.0, 81.0, 29.14), (196.5, 81.5, 28.72))

    def test_w_at_reference_frequencies(self) -> None:
        for f0, f, w_ms in self.FITS:
            self.assertAlmostEqual(0.85 * (f0 / f) ** 4, w_ms, places=2)

    def test_kernel_width_below_period_but_mean_delay_above(self) -> None:
        for f0, f, _ in self.FITS:
            w_s = 0.85 * (f0 / f) ** 4 * 1e-3
            mean_s = math.sqrt(2.0) * w_s
            mode_s = w_s / math.sqrt(2.0)
            self.assertLess(w_s, PERIOD_S)
            self.assertGreater(mean_s, PERIOD_S)
            self.assertGreater(w_s / PERIOD_S, 0.86)
            self.assertLess(w_s / PERIOD_S, 0.89)
            self.assertGreater(mode_s / PERIOD_S, 0.61)
            self.assertLess(mode_s / PERIOD_S, 0.63)
            self.assertGreater(mean_s / PERIOD_S, 1.22)
            self.assertLess(mean_s / PERIOD_S, 1.25)


if __name__ == "__main__":
    unittest.main()
