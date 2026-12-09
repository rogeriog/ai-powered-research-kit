"""Re-extract every registered number from its results file, compare it with the expected value, and optionally
check that the printed value appears in the LaTeX source.

Usage (from the repository root):
    python reproducibility/check_claims.py                  # all claims
    python reproducibility/check_claims.py fig2_ tab1_      # claims whose id starts with one of these prefixes
    python reproducibility/check_claims.py --tex            # also check the printed values in the text
    python reproducibility/check_claims.py --manifest path/to/claims.toml

The manifest's [config] table gives the repository root (relative to the manifest), the LaTeX files for each
location tag, and the environment variable that points to data kept outside the repository. Paths in claims are
relative to the root, or to the external root when the claim has external = true.

Exit code 1 if a data file is missing, a value fails its check, or (with --tex) a printed value is not found.
The text check is a substring test after normalising LaTeX spacing, so it is a necessary condition only; short
or repeated strings are counted for a manual look.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

try:
    import tomllib
except ModuleNotFoundError:  # Python < 3.11
    import tomli as tomllib


def load(manifest: Path) -> tuple[dict, list[dict], Path, Path]:
    with open(manifest, "rb") as fh:
        m = tomllib.load(fh)
    cfg = m.get("config", {})
    root = (manifest.parent / cfg.get("root", "..")).resolve()
    ext = Path(os.environ.get(cfg.get("external_root_env", "PROJECT_EXTERNAL_ROOT"), root.parent))
    return cfg, m.get("claim", []), root, ext


def data_path(c: dict, root: Path, ext: Path) -> Path:
    return (ext if c.get("external") else root) / c["data"]


def extract(c: dict, root: Path, ext: Path):
    path = data_path(c, root, ext)
    ctx = {"np": np, "pd": pd}
    if path.suffix == ".json":
        ctx["d"] = json.loads(path.read_text())
    elif path.suffix == ".csv":
        ctx["df"] = pd.read_csv(path)
    elif path.suffix == ".parquet":
        ctx["df"] = pd.read_parquet(path)
    else:
        raise ValueError(f"unsupported data type {path.suffix}")
    return eval(c["extract"], ctx)  # noqa: S307  (the expressions are part of the repository)


def compare(got, c: dict) -> bool:
    g = np.atleast_1d(np.asarray(got, dtype=float))
    e = np.broadcast_to(np.atleast_1d(np.asarray(c["expected"], dtype=float)), g.shape)
    kind, tol = c["check"], c.get("tol", 0.0)
    if kind == "eq":
        return bool(np.all(g == e))
    if kind == "approx":
        return bool(np.all(np.abs(g - e) <= tol))
    if kind == "rtol":
        return bool(np.all(np.abs(g - e) <= tol * np.abs(e)))
    if kind == "lt":
        return bool(np.all(g < e))
    if kind == "gt":
        return bool(np.all(g > e))
    raise ValueError(f"unknown check {kind!r} in {c['id']}")


def norm(s: str) -> str:
    """LaTeX-insensitive form of a printed value: drop thin spaces, braces, $, \\%, thousands separators."""
    s = re.sub(r"\{,\}|\\,|\\!|~", "", s).replace("\\%", "%").replace("{", "").replace("}", "")
    s = re.sub(r"(?<=\d),(?=\d{3})", "", s)
    return re.sub(r"[\s$]", "", s)


def parts(c: dict) -> list[str]:
    """A printed string may hold several values ('0.20, 0.54'); each must be found."""
    return c.get("printed_tex") or [p for p in re.split(r"; | / |, ", c["printed"]) if p.strip()]


def check_tex(claims: list[dict], cfg: dict, root: Path) -> int:
    files = cfg.get("tex", {})
    texts = {}
    for loc, f in files.items():
        raw = (root / f).read_text()
        raw = "\n".join(re.sub(r"(?<!\\)%.*", "", line) for line in raw.splitlines())  # drop comments
        texts[loc] = norm(raw)
    missing, weak = 0, 0
    for c in claims:
        loc = c.get("location")
        if c["status"] != "match" or loc not in texts:
            continue
        absent = [p for p in parts(c) if norm(p) not in texts[loc]]
        if absent:
            missing += 1
            print(f"NOTINTEX  {c['id']:<32} location={loc:<6} {absent}")
        elif any(len(norm(p)) < 4 or texts[loc].count(norm(p)) > 1 for p in parts(c)):
            weak += 1
    print(f"\ntext check: {missing} NOTINTEX, {weak} short or repeated strings to check by hand")
    return missing


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("prefixes", nargs="*")
    ap.add_argument("--tex", action="store_true")
    ap.add_argument("--manifest", type=Path,
                    default=Path(__file__).resolve().parent / "claims.toml")
    a = ap.parse_args()
    cfg, claims, root, ext = load(a.manifest.resolve())
    if a.prefixes:
        claims = [c for c in claims if c["id"].startswith(tuple(a.prefixes))]
    failed, fix, pending = [], [], []
    for c in claims:
        if c["status"] == "untraced":
            print(f"UNTRACED  {c['id']:<32} {c.get('notes', '')}")
            continue
        if not data_path(c, root, ext).exists():
            print(f"MISSING   {c['id']:<32} {data_path(c, root, ext)}")
            failed.append(c["id"])
            continue
        got = extract(c, root, ext)
        ok = compare(got, c)
        shown = [float(f"{x:.4g}") for x in np.atleast_1d(np.asarray(got, dtype=float))]
        print(f"{'OK  ' if ok else 'FAIL'}      {c['id']:<32} {shown}")
        if not ok:
            failed.append(c["id"])
        if c["status"] == "not_printed":
            pending.append(c)
        elif c["status"] != "match":
            fix.append(c)
    if fix:
        print("\nText differs from the data (status != match):")
        for c in fix:
            print(f"  {c['id']:<32} printed {c['printed']!r} -> {c['value']!r}")
    if pending:
        print(f"\nRegistered, not yet printed: {len(pending)}")
    print(f"\n{len(claims)} claims, {len(failed)} data failures")
    notintex = check_tex(claims, cfg, root) if a.tex else 0
    return 1 if failed or notintex else 0


if __name__ == "__main__":
    sys.exit(main())
