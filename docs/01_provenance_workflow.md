# 1. Provenance workflow: from script to printed number

## Why

Months after a result is computed, someone (a co-author, a referee, you) asks where a number comes from. Without
a record, the answer depends on memory and on files that may have been overwritten. With the workflow below,
every printed number has a script that produced it, a file that holds it, a command and environment that
regenerate it, and a checker that confirms the text still matches the data.

## The loop

```
script ──writes──> results file ──registered in──> claims.toml ──checked against──> paper .tex
  (repository)      (dated, never              (data, key, extract,          (check_claims.py --tex)
                     overwritten)               expected, run, env, job)
```

1. **Compute with a script.** The script writes a results file (JSON for nested summaries, CSV for tables) into a
   dated folder, `results/YYYY-MM-DD/<name>.json`. It stores counts next to rates (k, n, interval) and a `meta`
   block (script, arguments, inputs, commit, date). It refuses to overwrite an existing file. See
   `docs/03_results_files.md`.
2. **Pending numbers.** While the result does not exist, the text says `\tbdval{LABEL}` and
   `reports/PLACEHOLDERS.md` has a row with the label, its meaning, and the results file and key that will hold it.
3. **Write the number into the text** when the file exists, at the printed precision.
4. **Register the claim** in a batch file and add it:

   ```bash
   python reproducibility/add_claims.py new_claims.toml       # refuses if the data does not give the value
   python reproducibility/check_claims.py --tex               # all data checks and text checks must pass
   ```

5. **Mark the placeholder `filled`.**
6. **When data changes** (a rerun, a bug fix), rerun the checker. A `FAIL` shows which printed numbers are
   affected. Update the text and the claim's `expected` together, and keep the old results file.

## What counts as a claim

Every number a reader could quote: rates, means, counts, intervals, p-values, correlation coefficients,
numbers in tables and figure captions, sizes of the datasets you built, run times. Values taken from other papers
and the sizes of published datasets are cited, not registered.

One claim can hold several values (`printed = "70.8, 76.4"`, or a whole table row). Use one claim per sentence
fact or per table row: small enough that a failure points at one place in the text.

## Writing during the research phase

While the research is ongoing, the paper is a record of it, and the writing rule is registration, not
framing: write down what was measured, with its population, its uncertainty, and its verification status,
as plainly as you can, and move on. Do not invest in polish; most of this text will be compressed, rewritten,
or moved when the paper enters the publication pipeline. Do not assert as settled what the registry does not
yet support. Hedged writing is acceptable at this stage — it only becomes a problem later, and fixing it is
what the pipeline's clarity pass is for. See the writing-stance section of `templates/AGENTS.md`.

## Choosing the check

| Printed as | check | expected | tol |
|---|---|---|---|
| a rounded value, e.g. `73.7` | `approx` | 73.7 | half the last digit, 0.05 |
| a count, e.g. `950`, `83/10` | `eq` | 950 | none |
| a bound, e.g. `p<10^{-10}` | `lt` (or `gt`) | 1e-10 | none |
| a value with relative precision, e.g. an energy | `rtol` | 1.234 | 1e-3 |

With half the last printed digit as tolerance, any change in the data that would change the printed digits
makes the claim fail.

## Worked examples by kind of headline figure

All examples are in `templates/claims.toml`; `example/` contains a complete project that passes.

**A rate in the abstract or results.** Store a fraction of 1 with k, n and the interval; extract
`100 * d['method']['all']['rate']`; `approx` with tol 0.05 for one decimal. Register the interval as a second
claim (`[100*x for x in d[...]['ci95']]`), so that both bounds are checked.

**A comparison between two methods on the same items.** Store the paired counts (only A, only B) and the test
(name and p) in the results file. Register the counts with `eq` and the p-value as printed: as a value
(`approx`, `rtol`) or as a bound (`lt`). The counts are what a referee will recompute.

**A table.** Have the script write the table as a CSV with the printed rows and columns. Register one claim per
row, with an extraction that returns the row in printed order
(`df.set_index('model').loc['method', ['set1', 'set2']].tolist()`). The text check then finds each cell.

**A figure.** The plotting script reads only the results file (never raw outputs), so the figure and the
numbers quoted in its caption or discussion come from the same file. Register the caption numbers, and put the
plotting script in the claim's `script` field next to the data script.

**A number from a large run outside the repository.** Set `external = true` and give the path relative to the
external root (`[config].external_root_env`). The file is deposited with the data at publication.

**A number with no source yet.** Register it with `status = "untraced"` and a note. The checker lists it at every
run until someone finds or recomputes the source. Do not leave it out of the manifest.

## Reading the checker's output

```
OK        res_rate_B         [73.68]          data gives the expected value
FAIL      res_rate_B         [73.91]          data changed: update text and claim, or find out why
MISSING   res_rate_B         <path>           results file not found
UNTRACED  intro_size         <note>           printed, no source yet
NOTINTEX  res_rate_B  location=main ['73.7']  printed value not in the .tex (text edited, or claim stale)
```

`short or repeated strings to check by hand` counts values like `0.5` that occur several times in the text; the
substring test cannot tell those instances apart.

## Before submission

1. `python reproducibility/check_claims.py --tex` passes with 0 failures and 0 NOTINTEX, and nothing is untraced.
2. `grep -n "tbdval\|verifyref" paper/*.tex` returns nothing; with `\submissiontrue` the build stops on any
   remaining `\tbdval`.
3. `python reproducibility/make_provenance_table.py` for the SI or the data deposit.
4. External results files are packed for the deposit with the paths of the manifest.
