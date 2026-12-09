#!/bin/bash
#SBATCH --account=<ACCOUNT>
#SBATCH --partition=shared
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=16
#SBATCH --mem=64G
#SBATCH --time=03:00:00
#SBATCH --job-name=<stream>_<step>
#SBATCH --output=logs/%x_%j.out
#SBATCH --error=logs/%x_%j.err
# <What this job computes, which results file it writes, which placeholder labels / claims it feeds.>
# Walltime: measured ~2 h 20 for <what> on 16 CPUs (smoke job <id>), +30% -> 3:00.
# Resumable: one output file per <unit>; existing units are skipped. On timeout resubmit the same command;
# dependent jobs: scontrol update JobId=<id> Dependency=afterok:<new id>.
# Usage: sbatch --export=ALL,MODE=smoke|full job_template.sh
# Header written for Lucia. On Manneback: remove --account, use --partition=keira for CPU, or --partition=gpu
# with --gres=gpu:1 and `module load CUDA cuDNN` before Python; smoke tests run on the login node (no debug
# partition). See templates/AGENTS.md section 12.
set -euo pipefail

REPO=/path/to/repository
OUT=$REPO/results/$(date +%Y-%m-%d)/compute_something   # dated results folder; never write into an existing result
cd "$REPO"

# 1. Environment: activate exactly as the project's AGENTS.md says, then prove the imports work here.
source /path/to/envs/project_env/bin/activate
export PYTHONPATH=$REPO/src:${PYTHONPATH:-}
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python - <<'PY'
import importlib
for m in ("numpy", "pandas", "package_name"):      # every module the job imports
    importlib.import_module(m)
print("imports ok")
PY

# 2. Record what is run: host, job, and the hash of every script, so the result can be tied to the code.
echo "job ${SLURM_JOB_ID:-local} on $(hostname) $(date)"
sha256sum scripts/compute_something.py src/package_name/*.py

# 3. Work. Smoke mode runs the full data path on a small number of units or steps, and checks the output.
case ${MODE:-full} in
smoke)
  python -u scripts/compute_something.py --out "$OUT"_smoke --limit-units 20 --n-jobs "${SLURM_CPUS_PER_TASK:-4}"
  python - <<PY
import json
d = json.load(open("${OUT}_smoke/summary.json"))
assert d["n_units"] == 20 and d["n_failed"] == 0, d
print("SMOKE PASSED")
PY
  ;;
full)
  # Log through a line-buffered filter only (a buffered grep loses the log when the job is killed).
  python -u scripts/compute_something.py --out "$OUT" --n-jobs "${SLURM_CPUS_PER_TASK:-4}" \
    2>&1 | grep --line-buffered -v "it/s"
  ;;
*) echo "MODE smoke | full"; exit 1 ;;
esac
echo "done $(date)"

# Inside scripts/compute_something.py, the pattern that makes the job resumable and safe:
#
#   for unit in units:
#       fp = out_dir / f"{unit.id}.json"
#       if fp.exists():
#           continue                                # skip finished work
#       res = compute(unit)
#       tmp = fp.with_suffix(".tmp")
#       tmp.write_text(json.dumps(res))
#       tmp.rename(fp)                              # atomic: a killed job never leaves a half-written file
#
# A summary step then reads the per-unit files and writes the citable results file (docs/03_results_files.md).
