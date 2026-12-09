"""Example results script: compare two methods on the same test items and write a citable results file.

Usage (from example/):
    python scripts/compute_rates.py --out results/2026-01-15/model_comparison.json [--seed 0] [--force]

Writes
  <out>                      JSON: per-method rates with k, n and Wilson 95% interval, a paired McNemar test,
                             rates by group, and a meta block (script, arguments, inputs, timestamp, git commit)
  <out stem>_by_group.csv    the by-group table as CSV (one row per group)

The data are synthetic and deterministic (seed), standing in for real per-item outcomes. The pattern is the one
to copy: the script computes every number the paper prints, stores the counts next to each rate, and refuses to
overwrite an existing file unless --force is given.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import subprocess
import sys
from math import comb, sqrt
from pathlib import Path

import numpy as np
import pandas as pd


def wilson(k: int, n: int, z: float = 1.959964) -> list[float]:
    p = k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return [c - h, c + h]


def mcnemar_exact(b: int, c: int) -> float:
    """Two-sided exact McNemar test on the discordant counts b (A only) and c (B only)."""
    n, k = b + c, min(b, c)
    return min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n) if n else 1.0


def git_commit() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    except Exception:
        return "unknown"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    if a.out.exists() and not a.force:
        sys.exit(f"{a.out} exists; results files are not overwritten (write a new dated file, or --force)")

    rng = np.random.default_rng(a.seed)
    n = 950
    group = rng.choice(["small", "medium", "large"], size=n, p=[0.3, 0.4, 0.3])
    p_base = np.select([group == "small", group == "medium"], [0.95, 0.65], 0.40)
    base = rng.random(n) < p_base                                   # method A (baseline) succeeds
    gain = np.select([group == "small", group == "medium"], [0.0, 0.15], 0.30)
    new = base | (rng.random(n) < gain)                             # method B fixes some failures ...
    new &= ~(base & (rng.random(n) < 0.012))                        # ... and loses a few successes

    def rate(x):
        k = int(x.sum())
        return {"k": k, "n": int(len(x)), "rate": k / len(x), "ci95": wilson(k, len(x))}

    b, c = int((base & ~new).sum()), int((new & ~base).sum())
    rows = []
    for g in ("small", "medium", "large"):
        m = group == g
        rows.append({"group": g, "n": int(m.sum()), "rate_A": float(base[m].mean()), "rate_B": float(new[m].mean())})
    res = {
        "A": rate(base),
        "B": rate(new),
        "paired": {"A_only": b, "B_only": c, "test": "exact McNemar, two-sided", "p": mcnemar_exact(b, c)},
        "by_group": {r["group"]: r for r in rows},
        "meta": {"script": "scripts/compute_rates.py", "args": vars(a) | {"out": str(a.out)},
                 "created": dt.datetime.now().isoformat(timespec="seconds"), "git_commit": git_commit(),
                 "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                 "fractions": "all rates are fractions of 1"},
    }
    a.out.parent.mkdir(parents=True, exist_ok=True)
    tmp = a.out.with_suffix(".tmp")
    tmp.write_text(json.dumps(res, indent=1))
    tmp.rename(a.out)                                               # atomic: no half-written file on a crash
    pd.DataFrame(rows).to_csv(a.out.with_name(a.out.stem + "_by_group.csv"), index=False)
    print(f"A {res['A']['rate']:.3f}  B {res['B']['rate']:.3f}  +{c}/-{b}  p={res['paired']['p']:.2g}  -> {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
