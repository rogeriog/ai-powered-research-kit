"""Check that a rewritten results file only added information: every value in OLD is present and equal in NEW.

Usage: python reproducibility/json_additions_check.py OLD.json NEW.json      (exit 1 on any change or removal)

Typical use: a summary script adds new blocks to an existing results file (a new variant, a new table row).
Copy the file first (cp -p results.json results_before_<change>.json), run the script, then this check. It
proves that no number already cited in the paper changed.

Lists may grow at the end (an ordered list of keys extended with new entries counts as an addition, as long as
the old list is an exact prefix); any other change to a list is reported.
"""
import json
import sys

old, new = (json.load(open(f)) for f in sys.argv[1:3])
bad, added = [], []


def walk(o, n, p):
    if isinstance(o, dict):
        if not isinstance(n, dict):
            bad.append(f"{p} (type changed)")
            return
        for k in o:
            if k not in n:
                bad.append(f"{p}/{k} (removed)")
            else:
                walk(o[k], n[k], f"{p}/{k}")
        added.extend(f"{p}/{k}" for k in n if k not in o)
    elif isinstance(o, list) and isinstance(n, list) and len(n) >= len(o):
        for i, x in enumerate(o):
            walk(x, n[i], f"{p}[{i}]")
        if len(n) > len(o):
            added.append(f"{p}[{len(o)}:{len(n)}] (list extended)")
    elif o != n and not (o != o and n != n):  # NaN equals NaN
        bad.append(f"{p}: {o!r} -> {n!r}")


walk(old, new, "")
print(f"added {len(added)}:", *added[:200], sep="\n  ")
print(f"changed or removed: {len(bad)}", *bad[:50], sep="\n  ")
sys.exit(1 if bad else 0)
