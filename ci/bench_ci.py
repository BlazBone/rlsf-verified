#!/usr/bin/env python3
"""CI variant of repro/bench.py: original (u16 bitmaps) / verified (a973020) / fix (fc75b47)
plus optional control orig64 = original rlsf with usize bitmaps. Interleaved rounds, medians.
Usage: python3 bench_ci.py ROUNDS OUT.json   (run from the workspace dir holding base/ fix/ base64/)"""
import subprocess, sys, time, statistics, os, json

ROOT = os.getcwd()
ROUNDS = int(sys.argv[1]) if len(sys.argv) > 1 else 7
OUT = sys.argv[2] if len(sys.argv) > 2 else "bench.json"
BENCHES = [
    ("coalesce32b", 10_000), ("coalesce64b", 10_000), ("coalesce512b", 20_000),
    ("coalesce2k", 50_000), ("coalesce4k", 100_000), ("coalesce8k", 100_000),
    ("exhaust", 20_000), ("alt64b", 5_000_000), ("alt512b", 5_000_000),
    ("aaaddd64b", 2_000_000), ("deref64b", 2_000_000),
]
VARIANTS = {
    "original": lambda n: f"{ROOT}/base/benches/target/release/{n}-original",
    "verified": lambda n: f"{ROOT}/base/benches/target/release/{n}-verified",
    "fix":      lambda n: f"{ROOT}/fix/benches/target/release/{n}-verified",
    "orig64":   lambda n: f"{ROOT}/base64/benches/target/release/{n}-original",
}
order = [v for v in VARIANTS if os.path.exists(VARIANTS[v]("alt64b"))]

def run(path, iters):
    t = time.perf_counter()
    subprocess.run([path, str(iters)], check=True, stdout=subprocess.DEVNULL)
    return (time.perf_counter() - t) * 1000

res = {}
print(f"{ROUNDS} rounds, 1 warm-up, order rotated each round; median wall time in ms; variants: {order}")
hdr = f"{'bench':<13}" + "".join(f"{v:>10}" for v in order) + f"{'ver/orig':>10}{'fix/orig':>10}{'ver/fix':>9}"
if "orig64" in order: hdr += f"{'o64/orig':>10}{'fix/o64':>9}"
print(hdr)
for name, iters in BENCHES:
    for v in order: run(VARIANTS[v](name), iters)
    times = {v: [] for v in order}
    k = len(order)
    for r in range(ROUNDS):
        rot = order[r % k:] + order[:r % k]
        for v in rot: times[v].append(run(VARIANTS[v](name), iters))
    m = {v: statistics.median(times[v]) for v in order}
    res[name] = m
    line = f"{name:<13}" + "".join(f"{m[v]:>10.1f}" for v in order) + \
        f"{m['verified']/m['original']:>9.2f}x{m['fix']/m['original']:>9.2f}x{m['verified']/m['fix']:>8.2f}x"
    if "orig64" in order: line += f"{m['orig64']/m['original']:>9.2f}x{m['fix']/m['orig64']:>8.2f}x"
    print(line, flush=True)
json.dump(res, open(OUT, "w"), indent=1)
