#!/usr/bin/env python3
"""Before/after benchmark for the MQR 5.8 Simpson accumulator hot path.

Usage:
  MQR_KERNELS=0 python3 language/real/experiments/bench_mqr_kernels.py py before.json
  python3 language/real/experiments/bench_mqr_kernels.py kernel after.json

Mode `py` forces MQR_KERNELS=0 (original pure-Python loop); mode `kernel` uses the
cdylib built from crates/mqr-kernels (run `cargo build --offline --release --manifest-path
crates/mqr-kernels/Cargo.toml` first). The script reports the minimum of 5 repetitions
(milliseconds) per workload and a hex digest of every returned float, so two runs can be
compared for bit-exact parity: the digests must be equal.

Workloads: one `_drake_moments_quad(1.0, 4)` call; the nine calls the script makes
(main + swap_witness); the `kernel_cumulants()` quadrature block (n = 400000, kmax = 4);
30 seeded synthetic (w, n, kmax, u_max) cases; and whole-script wall time (subprocess,
median of 3) for intrinsic_profile_access_v58.py and waveform_cumulant_access_v58.py.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import random
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]

mode = sys.argv[1] if len(sys.argv) > 1 else "kernel"
out_path = Path(sys.argv[2]) if len(sys.argv) > 2 else None
assert mode in ("py", "kernel")
if mode == "py":
    os.environ["MQR_KERNELS"] = "0"
else:
    os.environ.pop("MQR_KERNELS", None)

sys.path.insert(0, str(HERE))
import mqr_kernels  # noqa: E402
import intrinsic_profile_access_v58 as ip  # noqa: E402
import waveform_cumulant_access_v58 as wc  # noqa: E402

assert mqr_kernels.available() == (mode == "kernel"), (mode, mqr_kernels.available())


def digest(values: list[float]) -> str:
    return hashlib.sha256("|".join(v.hex() for v in values).encode()).hexdigest()[:16]


def time_min(fn, reps=5):
    best = math.inf
    for _ in range(reps):
        t0 = time.perf_counter()
        fn()
        best = min(best, time.perf_counter() - t0)
    return best


W9 = [1.0] + [float(ip.A_TRUE) * float(ip.x_of(f)) ** 2 for f in ip.FREQS_FULL] \
          + [float(ip.A_RIVAL) * float(ip.x_of(f)) ** 2 for f in ip.FREQS_FULL]

rng = random.Random(20261231)
SEEDED = []
for _ in range(30):
    SEEDED.append((rng.choice([0.001, 0.01, 0.05, 0.1, 0.25, 0.7, 1.0, 2.5, 9.0]),
                   rng.choice([1, 2, 3, 10, 101, 1000, 5432, 20000]),
                   rng.randint(0, 6),
                   rng.choice([1.0, 7.5, 80.0])))

results = {}
outputs = {}

outputs["drake100k_k4"] = digest(ip._drake_moments_quad(1.0, 4))
results["drake100k_k4_ms"] = time_min(lambda: ip._drake_moments_quad(1.0, 4)) * 1000


def drake9():
    return [ip._drake_moments_quad(w, 4) for w in W9]


outputs["drake9x"] = digest([v for row in drake9() for v in row])
results["drake9x_ms"] = time_min(drake9) * 1000

_quad = wc.kernel_cumulants()["quadrature_at_W1"]
outputs["kernel_cumulants_quad"] = digest([_quad[k] for k in
                                           ("area", "mean", "variance", "central3", "central4", "kappa4")])
results["kernel_cumulants_ms"] = time_min(wc.kernel_cumulants) * 1000


def seeded():
    return [mqr_kernels.simpson_accumulate(W, n, kmax, umax) for W, n, kmax, umax in SEEDED]


outputs["seeded30"] = digest([v for row in seeded() for v in row])
results["seeded30_ms"] = time_min(seeded) * 1000


def script_wall(name: str):
    env = dict(os.environ)
    if mode == "py":
        env["MQR_KERNELS"] = "0"
    times = []
    digest_out = None
    for _ in range(3):
        t0 = time.perf_counter()
        done = subprocess.run([sys.executable, str(HERE / name)], capture_output=True, check=True, env=env)
        times.append(time.perf_counter() - t0)
        digest_out = hashlib.sha256(done.stdout).hexdigest()[:16]
    return sorted(times)[1] * 1000, digest_out


results["script_intrinsic_ms"], outputs["script_intrinsic"] = script_wall("intrinsic_profile_access_v58.py")
results["script_waveform_ms"], outputs["script_waveform"] = script_wall("waveform_cumulant_access_v58.py")

doc = {"mode": mode, "timings_ms": results, "digests": outputs}
if out_path is not None:
    out_path.write_text(json.dumps(doc, indent=2) + "\n")
print(json.dumps(doc))
