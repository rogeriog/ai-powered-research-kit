# Placeholders for pending numbers

Every number that does not exist yet is printed in the paper as `\tbdval{LABEL}` (red in the PDF) with a LaTeX
comment naming the results file. This ledger has one row per label. When the number exists, the person writing
the text replaces `\tbdval{LABEL}` by the value, registers the claim in `reproducibility/claims.toml`, runs
`check_claims.py --tex`, and sets the status here to `filled`.

Rules
- One section per stream of work (one person or one agent each). Append rows only under your own heading.
- A label never changes once it is used in the .tex files. A label that is no longer needed is marked
  `dropped`, with the date and the reason, and is not deleted.
- Give the results file and the key path inside it (JSON path, or CSV row and column), so that the value can be
  filled without asking anyone.
- Status: `pending` (job not run), `computed` (file exists, not yet in the text), `filled`, `dropped`.
- Before submission: `grep -n tbdval paper/*.tex` must return nothing (with `\submissiontrue` the build stops on
  any remaining `\tbdval`).

## <stream name, e.g. evaluation>

Script(s) writing the files: `scripts/evaluation_summary.py` (command in STATUS_evaluation.md).

| label | meaning | results file and key path | stream | status |
|---|---|---|---|---|
| EVAL_RATE | % of the 950 test items recovered by the method, no retrieval | `results/2026-01-15/evaluation_summary.json` -> `method.all.rate` (fraction of 1; print x100, one decimal) | evaluation | pending |
| EVAL_MCNEMAR_P | paired exact McNemar p, method vs baseline, same 950 items | `results/2026-01-15/evaluation_summary.json` -> `paired.all.p` | evaluation | pending |
| EVAL_ADOPTED | dropped 2026-01-20: both configurations are reported, the selection rule is no longer described | (was `adoption_rule.adopt`) | evaluation | dropped |
