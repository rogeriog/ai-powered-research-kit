"""Append new claims to the manifest after checking each one against its data.

Usage (from the repository root):
    python reproducibility/add_claims.py NEW.toml [--manifest reproducibility/claims.toml] [--dry-run]

NEW.toml holds [[claim]] tables in the manifest format, without `status` and `value` (they are set here).
For each new claim the value is extracted from its data file and compared with `expected` (the `check` and `tol`
of the claim). If any claim fails or its data file is missing, nothing is written. Ids that already exist in the
manifest are skipped, never overwritten. Claims are appended under a dated header with status "match" when
`location` names a LaTeX file of [config].tex, and "not_printed" when location = "none".
Run check_claims.py --tex afterwards.
"""

from __future__ import annotations

import argparse
import datetime as dt
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_claims import compare, data_path, extract, load, tomllib  # noqa: E402

ORDER = ["id", "section", "location", "quantity", "printed", "value", "status", "data", "external", "key", "extract",
         "check", "expected", "tol", "script", "run", "env", "job", "notes"]


def toml_value(v) -> str:
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return repr(v)
    if isinstance(v, list):
        return "[" + ", ".join(toml_value(x) for x in v) + "]"
    s = str(v)
    return f"'{s}'" if "'" not in s and ("\\" in s or '"' in s) else '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def to_toml(c: dict) -> str:
    keys = [k for k in ORDER if k in c] + [k for k in c if k not in ORDER]
    return "[[claim]]\n" + "".join(f"{k} = {toml_value(c[k])}\n" for k in keys)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("new", type=Path)
    ap.add_argument("--manifest", type=Path, default=Path(__file__).resolve().parent / "claims.toml")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    cfg, claims, root, ext = load(a.manifest.resolve())
    existing = {c["id"] for c in claims}
    with open(a.new, "rb") as fh:
        new = tomllib.load(fh).get("claim", [])
    ok, out = True, []
    for c in new:
        if c["id"] in existing:
            print(f"SKIP      {c['id']} (already registered)")
            continue
        if not data_path(c, root, ext).exists():
            print(f"MISSING   {c['id']}: {data_path(c, root, ext)}")
            ok = False
            continue
        got = extract(c, root, ext)
        if not compare(got, c):
            print(f"REFUSED   {c['id']}: data gives {got!r}, expected {c['expected']!r} ({c['check']}, tol {c.get('tol', 0)})")
            ok = False
            continue
        c = dict(c, value=c["printed"], status="not_printed" if c.get("location") == "none" else "match")
        out.append(c)
        print(f"OK        {c['id']}: {got!r}")
    if not ok:
        print("\nNothing written: fix the claims above (or the data) and run again.")
        return 1
    if out and not a.dry_run:
        header = f"\n# ───────── {dt.date.today().isoformat()}: {len(out)} claims added from {a.new.name} ─────────\n\n"
        with open(a.manifest, "a") as fh:
            fh.write(header + "\n".join(to_toml(c) for c in out))
    print(f"\n{len(out)} claims {'would be ' if a.dry_run else ''}added to {a.manifest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
