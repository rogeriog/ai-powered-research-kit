# 4. Cluster operations directive

Rules for running computations on a shared HPC cluster. The examples assume SLURM; most rules transfer to other
schedulers. Each rule exists because breaking it cost compute time or a wrong result.

The rules here are site-independent. The site-specific facts an agent needs — partitions and their limits,
accounts, scratch paths, environments — are **not** in this document: they belong in the project `AGENTS.md`
(sections 11–12), filled in when the kit is adopted. A complete filled-in example for two real clusters is at
the end of this file; use it as the model for how much detail the agent needs.

## Know your site before submitting

- Identify which machine you are on (`hostname`) before writing a job script or calling a file missing. If the
  repository is mirrored on more than one cluster, the copies can differ (models trained on one cluster, results
  not yet synchronised): check the other cluster's copy first, and record in the stream's status file which
  cluster produced each result.
- Know, from the project `AGENTS.md` or by measurement: which partitions accept CPU vs GPU jobs, their memory
  per node and per CPU, walltime limits, whether an account or QOS line is required, whether a debug/quick
  partition exists, and how modules are loaded for GPU jobs. If any of these is missing from `AGENTS.md`, find
  out once (site documentation, `sinfo`, a small test job) and propose the addition to `AGENTS.md` — do not
  rediscover it every session.

## Before submitting

1. **Verify the environment where the job will run.** Run an import check with the environment's own Python for
   every module the job uses. Do not rely on a table of environments. Some environments need activation for
   their libraries (for example a conda env with its own `libstdc++`), and calling `env/bin/python` directly
   then fails. Activate the environment as the project's existing job scripts do.
2. **Smoke test on the full data path.** Run a short version on the debug partition if the site has one, or on
   the login node for less than 5 minutes: real inputs, all code paths, a step or unit limit, and an assertion
   on the output. A slice of a different split, or the first few hundred rows, misses the rare record that
   crashes the full run. Hold the full job (`scontrol hold`) until the smoke test passes.
3. **Measure before estimating.** Take the time per unit from the smoke test or from a registered run with the
   same settings, including settings like bootstrap resamples. An estimate from a run with other settings can
   be off by an order of magnitude.
4. **Give a breakdown before large jobs:** what runs, how many configurations, time per unit, total CPU or GPU
   hours, and cheaper alternatives. Get approval first.

## Resources

- **Walltime = measured ceiling + 30%.** Never 2× or a large buffer: a shorter limit starts sooner. Put the
  measurement in a comment in the job script.
- **CPU vs GPU.** Any call to an ML model (training, inference, an interatomic potential, a GNN featuriser) runs
  on GPU. Featurisation, distances and scoring run on CPU. A job that does both is split in two. If the GPU
  environment is missing or broken, stop and report; never submit a model job to a CPU partition as a
  workaround.
- **Short jobs and busy partitions.** Many sites have a debug or quick-turnaround partition with tight limits;
  learn yours and use it for short jobs when the production partitions are full. When moving a pending job,
  remember that partition and QOS often have to change together.
- **Full-node vs shared partitions.** Embarrassingly parallel CPU work may start sooner as a full-node job than
  in a shared partition; compare queue times before choosing (`sbatch --test-only` or the site's equivalent).
- **Memory-hungry work never runs on the login node.** Sites typically kill login-node processes above a memory
  threshold without warning (learn yours). Pool workers then die as `TerminatedWorkerError`.
- Set `OMP_NUM_THREADS=1` (and MKL/OpenBLAS) when parallelising with processes.

## Robust jobs

- **Resumable per unit of work.** Every job writes one result per structure, chunk or configuration and skips
  existing ones on restart. Ask before submitting: "if this is killed at 50%, does the resubmit start again from
  zero?" If yes, fix that first.
- **Atomic writes.** Write to a temporary name and rename on completion.
- **Workers can die.** `multiprocessing.Pool` waits forever when a worker is killed (out of memory, segfault).
  For long featurisations, use one child process per item with a timeout, or `concurrent.futures` (which raises
  `BrokenProcessPool`), and record failures instead of hanging.
- **Line-buffered logs.** A `| grep` filter on the job output must use `--line-buffered`, or the log is empty
  when the job is killed.
- **Clean scratch directories.** Libraries that create temporary directories in the working directory leave
  them behind when the job is killed; one run here left 4.5 million files. Run such code in `$TMPDIR` or a
  per-job scratch folder, and check for leftovers after failed jobs.
- **Kill child processes.** A subprocess (an external binary) survives a killed parent. Check for orphans after
  cancelling a job that starts external programs.

## Chaining and bookkeeping

- Chain steps with SLURM dependencies (`-d afterok:<id>`), not with a background shell that waits and submits.
- When a job fails and is resubmitted, re-point its dependants:
  `scontrol update JobId=<dependant> Dependency=afterok:<new id>`. A dependency on a failed job never resolves.
- Every submission, resubmission, hold, cancellation and move is appended to `reports/JOBS_<stream>.txt` with the
  date, the job id and the reason (`templates/STATUS_and_JOBS.md`).
- The job log prints the host, the job id and the `sha256sum` of every script run.
- Hold jobs instead of cancelling them when a question comes up (`scontrol hold` / `scontrol release`). Cancel
  only what is certainly wrong.

## When a job fails

1. Read the error and the last lines of the log; check `sacct -j <id> -o State,Elapsed,MaxRSS` (OUT_OF_MEMORY,
   TIMEOUT, NODE_FAIL).
2. If a job is "running" with no progress, look at the processes (`srun --jobid=<id> --overlap ps`, `py-spy
   dump`) before assuming it is slow; a deadlock looks like idle CPUs.
3. State the cause as a hypothesis, reproduce it on the smallest case with a control, fix it, and confirm that
   the fix leaves other results unchanged (rerun a few known items and compare).
4. Write the cause and the fix into the stream's status file.

## Deleting files

Never run `rm` with a wildcard without first running the same pattern with `ls` and reading the list. Prefer
explicit names. Large deletions on parallel filesystems take time (4.5M files took ~20 min); run them in the
background.

---

## Appendix: a filled-in site configuration (worked example)

What follows is the site-specific half of this directive as written for two real clusters — CÉCI Lucia and CISM
Manneback. It is included as a model: when adopting the kit, write the equivalent for your site into the project
`AGENTS.md` (sections 11–12) and adapt the operational notes that depend on it. The level of detail is the point:
an agent should never have to guess a partition, a memory limit, or an activation sequence.

### Which cluster

| | Lucia | Manneback |
|---|---|---|
| CPU jobs | `shared` (or a full `batch` node for parallel featurisation) | `keira` |
| GPU jobs | `gpu`, or `debug-gpu` below 2 h | `gpu` with `--gres=gpu:1` and `module load CUDA cuDNN` |
| Smoke tests | `debug` / `debug-gpu` (2 h max) | login node (< 5 min) or a short `keira` job; no `debug` partition |
| Account line | `#SBATCH --account=<ACCOUNT>` required | none (default association) |
| Scratch | `<LUCIA_SCRATCH>` | `<MANNEBACK_SCRATCH>`; Lucia paths do not exist |

Site-specific operational notes that the generic rules lean on:

- Lucia `debug`: max 4 nodes, 4 running and 20 queued jobs per user. `debug-gpu`: max 2 nodes, 1 running and 10
  queued jobs per user. To move a pending job there, change partition and QOS together:
  `scontrol update JobId=X Partition=debug-gpu QOS=debug-gpu`.
- Lucia `gpu`: at least 1 GPU, at most 12 nodes and 48 GPUs per user; no more than 8 CPUs and 60 GB per GPU.
  `shared`: one node, at most 500 queued jobs per user. `large`: at least 490 GB. `xlarge`: at least 1000 GB, one
  node per user.
- Memory per CPU that fits the Lucia nodes: ~1920 MB (batch, debug), ~3936 MB (medium, shared), ~7680 MB (gpu).
- Lucia login nodes kill processes above ~100 GB without warning; run featurisation and scoring as batch jobs.
- Manneback: no debug partition, so smoke tests run on the login node under 5 minutes or as short `keira` jobs.
  GPU job scripts run `module load CUDA cuDNN` before Python.

### Lucia partitions (CÉCI)

| Partition | Job type | CPUs/node | GPUs/node | Mem/node | Shared | Max walltime |
|---|---|---|---|---|---|---|
| `batch` | MPI/SMP | 128 | - | 240 GB | ExclusiveUser | 48 h |
| `medium` | MPI/SMP | 128 | - | 492 GB | ExclusiveUser | 48 h |
| `shared` | serial/SMP | 128 | - | 492 GB | yes | 168 h |
| `large` | SMP | 64 | - | 2000 GB | yes | 168 h |
| `xlarge` | SMP | 64 | - | 4000 GB | yes | 336 h |
| `gpu` | GPU | 32 | 4x A100 40 GB | 240 GB | yes | 48 h |
| `ia` | GPU | 64 | 8x A100 80 GB | 2000 GB | yes | 48 h |
| `visu` | visualisation | 32 | 4x T4 16 GB | 492 GB | yes | 4 h |
| `debug` | debugging (CPU) | 128 | - | 240 GB | yes | 2 h |
| `debug-gpu` | debugging (GPU) | 32 | 4x A100 40 GB | 240 GB | yes | 2 h |

### Manneback (CISM) headers

CPU:

```bash
#SBATCH --partition=keira
#SBATCH --nodes=1
#SBATCH --cpus-per-task=4
#SBATCH --mem-per-cpu=4000
#SBATCH --time=02:00:00
#SBATCH --job-name=<name>
#SBATCH --output=<name>_%j.log
#SBATCH --error=<name>_%j.err
```

GPU additions:

```bash
#SBATCH --partition=gpu
#SBATCH --gres=gpu:1
module load CUDA cuDNN
```
