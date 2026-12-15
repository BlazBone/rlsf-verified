#!/usr/bin/env python3
"""Time original rlsf vs. verified (a973020) vs. fix (fc75b47), interleaved rounds.

Usage: python3 bench.py [rounds]
Binaries: base/benches/target/release/<name>-{original,verified}, fix/benches/target/release/<name>-verified
"""
import subprocess, sys, time, statistics, os

ROOT = os.path.dirname(os.path.abspath(__file__))
ROUNDS = int(sys.argv[1]) if len(sys.argv) > 1 else 7
BENCHES = [  # (name, iters), same iteration counts as the report
    ("coalesce32b", 10_000), ("coalesce64b", 10_000), ("coalesce512b", 20_000),
    ("coalesce2k", 50_000), ("coalesce4k", 100_000), ("coalesce8k", 100_000),
    ("exhaust", 20_000), ("alt64b", 5_000_000), ("alt512b", 5_000_000),
    ("aaaddd64b", 2_000_000), ("deref64b", 2_000_000),
]
VARIANTS = {
    "original": lambda n: f"{ROOT}/base/benches/target/release/{n}-original",
    "verified": lambda n: f"{ROOT}/base/benches/target/release/{n}-verified",
    "fix":      lambda n: f"{ROOT}/fix/benches/target/release/{n}-verified",
}

def run(path, iters):
    t = time.perf_counter()
    subprocess.run([path, str(iters)], check=True, stdout=subprocess.DEVNULL)
    return (time.perf_counter() - t) * 1000

order = list(VARIANTS)
print(f"{ROUNDS} rounds, 1 warm-up, order rotated each round; median wall time in ms")
print(f"{'bench':<13}{'original':>10}{'verified':>10}{'fix':>10}{'ver/orig':>10}{'fix/orig':>10}{'ver/fix':>9}")
for name, iters in BENCHES:
    for v in order:
        run(VARIANTS[v](name), iters)  # warm-up
    times = {v: [] for v in order}
    for r in range(ROUNDS):
        rot = order[r % 3:] + order[:r % 3]
        for v in rot:
            times[v].append(run(VARIANTS[v](name), iters))
    m = {v: statistics.median(times[v]) for v in order}
    print(f"{name:<13}{m['original']:>10.1f}{m['verified']:>10.1f}{m['fix']:>10.1f}"
          f"{m['verified']/m['original']:>9.2f}x{m['fix']/m['original']:>9.2f}x{m['verified']/m['fix']:>8.2f}x", flush=True)
