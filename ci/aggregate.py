#!/usr/bin/env python3
"""Aggregate per-job bench JSONs: median of job medians + min-max across jobs, per ratio.
Usage: python3 aggregate.py DIR  (DIR holds run-*/bench.json and run-*/cpu.txt)"""
import json, sys, glob, os, statistics
d = sys.argv[1]
jobs = sorted(glob.glob(f"{d}/**/bench.json", recursive=True))
data, cpus = [], []
for j in jobs:
    data.append(json.load(open(j)))
    c = os.path.join(os.path.dirname(j), "cpu.txt")
    cpus.append(open(c).read().strip() if os.path.exists(c) else "?")
print(f"{len(data)} jobs")
for j, c in zip(jobs, cpus): print(f"  {os.path.basename(os.path.dirname(j))}: {c}")
RAT = [("ver/orig", "verified", "original"), ("fix/orig", "fix", "original"), ("ver/fix", "verified", "fix")]
if all("orig64" in x[next(iter(x))] for x in data):
    RAT += [("o64/orig", "orig64", "original"), ("fix/o64", "fix", "orig64")]
print("\nmedian of job medians [min-max across jobs]")
print(f"{'bench':<13}" + "".join(f"{r[0]:>20}" for r in RAT))
for b in data[0]:
    cells = []
    for name, a, c in RAT:
        v = [x[b][a] / x[b][c] for x in data]
        cells.append(f"{statistics.median(v):.2f} [{min(v):.2f}-{max(v):.2f}]")
    print(f"{b:<13}" + "".join(f"{s:>20}" for s in cells))
print("\nmedian wall ms (median of job medians)")
vs = list(data[0][next(iter(data[0]))])
print(f"{'bench':<13}" + "".join(f"{v:>10}" for v in vs))
for b in data[0]:
    print(f"{b:<13}" + "".join(f"{statistics.median([x[b][v] for x in data]):>10.1f}" for v in vs))
