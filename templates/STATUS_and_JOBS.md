# Status files and job logs

Long work is split into streams (for example "evaluation", "generator comparison", "element embeddings"). Each
stream keeps two files in `reports/`:

- `STATUS_<stream>.md`: the state of the stream, written so that someone else (or an agent in a new session)
  can continue without asking.
- `JOBS_<stream>.txt`: one line per submitted job, appended at submission time.

Write entries the day things happen, append rather than rewrite, and date every entry. When a decision is
corrected, add a correction entry that quotes what was decided; do not silently edit the old entry.

## STATUS_<stream>.md

```markdown
# STATUS <stream>, <date started>

Goal. One paragraph: what question this stream answers and which paper numbers it produces (placeholder labels).

## Files written or changed
| file | state |
|---|---|
| scripts/evaluation_summary.py | new; writes results/2026-01-15/evaluation_summary.json |
| src/package/module.py | +6 lines (guard against ...); tests pass (22) |

## Tests run
| test | command | outcome |
|---|---|---|
| smoke | sbatch -p debug ... run_eval.sh MODE=smoke | passed, 4 min, 14/14 configurations |

## Jobs (ids in JOBS_<stream>.txt)
| job | what | partition, resources | walltime (estimate + 30%) | depends on |
|---|---|---|---|---|

## Results (<date>)
- What was measured, on what, with the numbers and intervals, and where they are written.
- Deviations from the plan and why.

## Decisions
- <date>, author: <decision in the author's words or a faithful paraphrase>.

## Correction (<date>)
The entry of <date> stated "<...>". The decision was "<...>". Changed: <files>.

## Open points
1. ...

## Commands to run when the jobs finish
    python scripts/... --out results/<date>/...
    python reproducibility/check_claims.py <prefix>
```

## JOBS_<stream>.txt

One line per event, appended by the submit script (or by hand when a job is moved, held or resubmitted):

```text
2026-01-14 17:04:41 C1_cache 17217812
2026-01-14 17:05:02 C2_prep 17217826 afterok:17217812
2026-01-15 01:42:11 C1 17217812 TIMEOUT at 1:00 (grep buffered the log, no output). Resubmitted C1 17229117 (3:00); C2 re-pointed to afterok:17229117
2026-01-15 09:10:00 locality jobs 17237667-17237671 held: first job slower than estimated (1000 bootstrap resamples instead of 200)
```

The submit script writes these lines itself, for example:

```bash
rec() { echo "$(date '+%F %T') $1 $2 ${3:-}" | tee -a "$JOBS"; }
J=$(sbatch --parsable ... job.sh); rec C1_cache "$J"
K=$(sbatch --parsable -d afterok:$J ... job2.sh); rec C2_prep "$K" "afterok:$J"
```
