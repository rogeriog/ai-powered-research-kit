# Example project

A complete miniature of the workflow: a script writes a results file, the paper prints its numbers, the manifest
registers them, and the checker confirms that data and text agree.

| File | Role |
|---|---|
| `scripts/compute_rates.py` | compares two methods on 950 items (synthetic, seed 0) and writes `results/2026-01-15/model_comparison.json` and `..._by_group.csv` |
| `paper/paper.tex` | cites the numbers; one pending value (`\tbdval{HELDOUT_RATE_B}`) and one reference to verify |
| `reproducibility/claims.toml` | seven claims: rates, an interval, a count, paired counts, a p-value bound, a table |
| `reports/PLACEHOLDERS.md` | the pending value's row |

Run from this folder (Python 3.11, numpy, pandas):

```bash
python ../tools/check_claims.py --manifest reproducibility/claims.toml --tex        # 7 OK, 0 NOTINTEX
python scripts/compute_rates.py --out results/2026-01-15/model_comparison.json     # refuses: file exists
python scripts/compute_rates.py --out results/2026-02-01/model_comparison.json     # a rerun goes to a new folder
python ../tools/make_provenance_table.py --manifest reproducibility/claims.toml
```

Things to try:
- Change `73.7` to `73.9` in `paper/paper.tex`: the checker reports `NOTINTEX res_rate_B`.
- Change `expected` of a claim: the checker reports `FAIL`.
- Uncomment `\submissiontrue` in `paper/paper.tex` and compile: the build stops on the pending value.
