# 3. Results files that can be cited

A results file is what a claim points to, so it has to stay valid and interpretable. These conventions make
sure it does.

## Layout

```
results/
  2026-01-15/
    evaluation_summary.json          # written by scripts/evaluation_summary.py
    evaluation_summary_by_group.csv  # tables the paper prints, as the paper prints them
  2026-01-20/
    table2.csv
  raw/                               # small run outputs a summary reads, copied in before registration
```

- **Dated folders.** A rerun with other settings writes into a new dated folder, so the old claims stay valid
  until they are deliberately moved to the new file.
- **One summary script per file**, named in the file's `meta.script`. Raw outputs (per-structure files, logs) stay
  with the runs; the summary reads them and writes the file the paper cites. Copy the small raw outputs that the
  summary needs into `results/raw/` before registering, so the summary can be rerun from the repository.
- **Large outputs** stay outside the repository and are referenced with `external = true`. They are deposited
  with the data at publication.

## Contents

```json
{
  "method":   {"all": {"k": 703, "n": 950, "rate": 0.74, "ci95": [0.711, 0.767]}},
  "baseline": {"all": {"k": 609, "n": 950, "rate": 0.641, "ci95": [0.610, 0.671]}},
  "paired":   {"all": {"rows": 950, "gained": 105, "lost": 11, "test": "exact McNemar", "p": 2.1e-20}},
  "meta": {"script": "scripts/evaluation_summary.py", "args": {"...": "..."},
           "inputs": {"runs/eval_2026-01-14": "md5 of the input list"},
           "git_commit": "abc123", "created": "2026-01-15T10:12:00",
           "fractions": "all rates are fractions of 1"}
}
```

- Store counts next to every rate (k, n), the interval and its method, and paired counts next to every test.
  Referees recompute from counts.
- State units and conventions in `meta` (fractions or percentages, eV/atom, which tolerance).
- Store what you print: if the paper prints a rate on all samples and on a subset, store both, with both
  denominators.
- Keep every variant you report under its own key (`pure`, `hardened`, `with_solver`), not a single "best".

## Never overwrite

- The script refuses to write over an existing file unless given `--force`, and `--force` is not used on a
  file that claims point to.
- Write atomically (to a temporary file, then rename), so that a killed job never leaves a half-written file.
- When a summary adds a block to an existing file (a new variant, a new table row), copy the file first and
  check afterwards that nothing already cited changed:

  ```bash
  cp -p results/2026-01-15/evaluation_summary.json results/2026-01-15/evaluation_summary_before_variantX.json
  python scripts/evaluation_summary.py --add-variant X ...
  python reproducibility/json_additions_check.py results/2026-01-15/evaluation_summary_before_variantX.json \
         results/2026-01-15/evaluation_summary.json         # exit 0: only additions
  ```

  The check accepts new keys and lists that grow at the end. It reports any changed or removed value.

## Reproducibility details that matter later

- The command with all arguments goes into the claim (`run`) and into `meta.args`.
- Job logs print the hash of every script they run (`sha256sum`), so a result can be tied to the code even
  before it is committed.
- Settings that change only the uncertainty (bootstrap resamples, seeds) are part of the protocol: record them
  in `meta`, take them from the registered runs when extending a study, and state them in the paper as they were
  actually used.
- Results computed on different machines can differ at the 1e-6 level. Record the machine type in the job log;
  this matters when comparing against stored values.
