# AI-powered research kit

Conventions, templates and tools for computational research done with AI coding agents (Claude Code, Codex,
...): every number in a paper is traceable to the script and the results file that produced it, every new
reference is checkable by hand before submission, agents follow written working rules, and cluster jobs follow
one site-independent directive (with a filled-in example for two real clusters). Everything here has been tested in papers in computational materials science, where it has been used and refined through several human-revision cycles.

## The pitch

Computational research with AI agents works when the agent can trust what it reads. This kit anchors the
research in two artefacts that grow with it: **the paper** — written as the research happens, with a working
main/supplementary division — and **a claims registry** that ties every printed number to the script, the
results file, the environment and the job that produced it. The agent reads both to know where the research
stands, and it cannot drift far, because the checker verifies the paper against the data. Careful cluster
guidelines keep the computation honest: smoke tests before full runs, measured walltimes, resumable jobs —
resources spent once, not twice. The research moves forward on two anchors and a budget.

![The kit in one figure: computational research on two anchors and a budget](docs/assets/kit_overview.png)

## The idea in one paragraph

A number may appear in the paper only if (1) a script in the repository wrote it into a results file (JSON or
CSV), and (2) it is registered in `reproducibility/claims.toml` with the file, the key inside the file, the
expected value, the script, the command, the environment and the job. `tools/check_claims.py` re-reads every
registered number from its file and compares it with the expected value, and with `--tex` it checks that the
printed value is in the LaTeX source. Numbers that do not exist yet are printed as a red `\tbdval{LABEL}` and
listed in `PLACEHOLDERS.md`; new references carry a red `\verifyref{URL}` until someone has checked them. Before
submission the two macros are redefined as empty and the checker must pass.

## How it works in practice

`docs/00_how_it_works.md` is the end-to-end narrative: what setup looks like, what the agent does passively
during the research phase, how the publication pipeline is driven by pasted prompts, and how the independent
review runs in a fresh session. Read it first if you are adopting the kit.

## Writing the paper, then making it submissible

The workflow above governs writing during research: everything is written down as it arrives and the
main/supplementary division stays loose. Once the research is mostly done, `docs/05_publication_pipeline.md`
describes the four passes that turn the research draft into a submissible paper, each with a sequential prompt
pack in `templates/prompts/`: compression to the journal format (abstract and word limits), clarity rewriting
paragraph by paragraph inside a hard word budget, triage of whole sections to the supplementary, and an
independent review pass (`templates/prompts/review/PI_SIMULATOR.md`). Throughout, numbers stay frozen and registered, content moves rather than deletes, and
ratified decisions are written down in a handoff file (`templates/clarity_handoff.md`) so no session reverts
them.

## Contents

| Path | What it is |
|---|---|
| `docs/00_how_it_works.md` | The end-to-end narrative: setup, research phase, publication pipeline, review — read first |
| `docs/01_provenance_workflow.md` | The workflow from script to printed number, with worked examples for each kind of headline figure |
| `docs/02_pending_numbers_and_references.md` | `\tbdval`, `\verifyref`, `\placeholder`, the placeholder ledger, bibliography rules |
| `docs/03_results_files.md` | How results files are written so that they can be cited (layout, fields, never-overwrite, additions-only) |
| `docs/04_cluster_operations.md` | Site-independent cluster directive: walltime, resumability, smoke tests, CPU/GPU, logging — plus a filled-in two-cluster example |
| `docs/05_publication_pipeline.md` | The post-research sequence: compression to journal format, clarity rewriting, SI triage, independent review |
| `templates/prompts/` | Sequential prompt packs for the publication pipeline (compression, clarity, triage) |
| `templates/clarity_handoff.md` | Handoff and decisions-register file: approved replacement texts, ratified decisions, do-not-reintroduce notes |
| `templates/STYLE_CANON.md` | Style canon skeleton: approved and rejected framings, accumulated from user rulings |
| `templates/prompts/review/PI_SIMULATOR.md` | Reviewer playbook: an agent instruction set for reviewing a manuscript as an experienced senior co-author — the stage-4 prompt |
| `templates/AGENTS.md` | Instructions for AI coding agents (Claude Code, Codex, ...), to adapt and put at the repository root |
| `templates/claims.toml` | Claims manifest with the field reference and one example of each claim type |
| `templates/PLACEHOLDERS.md` | Ledger of pending numbers |
| `templates/STATUS_and_JOBS.md` | Formats of the per-stream status file and job log |
| `templates/latex/provenance_macros.tex` | `\tbdval`, `\verifyref`, `\placeholder`, and the submission switch |
| `templates/slurm/job_template.sh` | Resumable SLURM job with environment check and script hashes in the log |
| `tools/check_claims.py` | Re-extracts and checks every claim; `--tex` checks the printed values in the text |
| `tools/add_claims.py` | Appends claims to the manifest, refusing any whose data does not give the printed value |
| `tools/make_provenance_table.py` | Writes a Markdown/CSV provenance table (for the SI or a data deposit) |
| `tools/json_additions_check.py` | Checks that a rewritten results file only added fields |
| `example/` | A complete, runnable miniature project (script, results file, paper, manifest) |

## What to adapt, what to grow, what to leave alone

The files fall into three tiers:

**Configure once at adoption** — fill-in templates, useless until localized: `templates/AGENTS.md` (the `<ADAPT>`
sections: environments, clusters, paper paths), `templates/claims.toml` (the `[config]` table),
`templates/latex/provenance_macros.tex`, the SLURM header examples. The worked example at the end of
`docs/04_cluster_operations.md` shows what "filled in" looks like.

**Grow over time** — knowledge artefacts that work out of the box but reach full value with your own experience:
`templates/STYLE_CANON.md` is designed this way — it starts as a skeleton and grows with every ruling you make
on framing, written in as the rulings happen. `templates/prompts/review/PI_SIMULATOR.md` is different: most of
it transfers across fields as-is (overclaiming, number consistency, statistics, captions, response letters are
field-independent), with the field-specific content confined to the domain sections (3.5 computational,
3.7 experimental). It is extended **only by explicit human decision** — when you review what it caught and
missed and choose to add a rule — never accumulated automatically by agents.

**Use as-is** — the workflow documents (`docs/00`–`05`), the tools, and the prompt packs (other than their
bracketed parameters). These encode process, not domain knowledge; if you find yourself wanting to edit them,
the edit probably belongs in one of the two tiers above.

## Quick start for a new project

1. Copy `templates/AGENTS.md` to the repository root and fill in the project sections (environments, cluster,
   paths, writing style). For the cluster sections, copy the level of detail of the worked example at the
   end of `docs/04_cluster_operations.md`. Keep the general sections as they are.
2. Create `reproducibility/` with `templates/claims.toml` (edit the `[config]` table) and copy the four tools into
   it, or keep them in `tools/` and pass `--manifest`.
3. Add `templates/latex/provenance_macros.tex` to the paper preamble (`\input{provenance_macros}`).
4. Create `reports/PLACEHOLDERS.md` from the template.
5. Run the example once to see the whole loop:

   ```bash
   cd example
   python scripts/compute_rates.py --out results/2026-01-15/model_comparison.json
   python ../tools/check_claims.py --manifest reproducibility/claims.toml --tex
   ```

   The checker prints one `OK` line per claim and exits with 0. Change a number in `paper/paper.tex` and run it
   again to see a `NOTINTEX` report.

Requirements: Python 3.11 (or 3.8+ with `pip install tomli`), numpy, pandas.

## The rules that matter most

- No number in the paper without a script-written results file and a registered claim. A number computed in an
  interactive session is turned into a script first.
- Pending numbers are `\tbdval{LABEL}`, never a guess or an old value left in place.
- New references get `\verifyref{URL}` next to the citation until checked; nothing is marked inside the `.bib`.
- Results files are never overwritten; a rerun writes a new file or adds fields, and the additions check proves it.
- Every claim records the command and environment, so any number can be regenerated by someone else.
