# AGENTS.md

Instructions for AI coding agents (Claude Code, Codex, Cursor, ...) and for people working in this repository.
Sections marked <ADAPT> are project-specific; fill them in. The other sections apply as written.

## 1. Think before coding

**Do not assume. Do not hide confusion. Surface tradeoffs.**

- State assumptions explicitly. If uncertain, ask.
- If several interpretations exist, present them; do not pick one silently.
- If a simpler approach exists, say so. Push back when warranted.
- If something is unclear, stop, name what is confusing, and ask.

## 2. Simplicity first

**Minimum code that solves the problem. Nothing speculative.**

- No features, options or abstractions beyond what was asked; no error handling for impossible cases.
- A new option must default to the old behaviour, and the old behaviour must be checked to be unchanged
  (bitwise where possible).
- If you write 200 lines and it could be 50, rewrite it.

## 3. Surgical changes

**Touch only what you must. Clean up only your own mess.**

- Do not "improve" adjacent code, comments or formatting; match the existing style.
- Mention unrelated dead code; do not delete it.
- Remove imports, variables and functions that your own change made unused.
- Every changed line should trace to the request. Back up a file before a non-trivial edit.

## 4. Goal-driven execution

Turn tasks into verifiable goals ("fix the bug" -> "write a test that reproduces it, then make it pass") and
state a short plan with a check for each step. Loop until the check passes.

## 5. Verify before acting, and report findings as findings

- When something fails, state the cause as a hypothesis, then run a small diagnostic with a control that could
  falsify it (the known-good configuration on the same machine, and a variant without the suspected cause).
  Change code or data only after that.
- Never present an inference as a result. Say "I expect", "this suggests", or "not yet tested".
- Before quoting a comparison against a "true" or reference value, check that the reference is right.
- When a result contradicts the text, the plan or an earlier statement, say so explicitly and propose how to
  resolve it; do not leave the contradiction for a reviewer to find.
- Before calling a target unreachable, break the failures down by category, compute what each lever could
  recover, and propose principled options (retraining included).

## 6. Numbers in the paper: provenance

- A number may enter the paper only if a script in the repository wrote it into a results file and it is
  registered in `reproducibility/claims.toml` (data file, key, extraction, expected value, script, command,
  environment, job). A number computed in an interactive session is first turned into a script.
- Register the claim when the number goes into the text (`add_claims.py` refuses a wrong value), then run
  `python reproducibility/check_claims.py --tex`; it must pass.
- A number that does not exist yet is written `\tbdval{LABEL}` and listed in `reports/PLACEHOLDERS.md` with the
  results file and key that will hold it. Never leave an old or guessed value in place of a pending one.
- Results files are never overwritten. A rerun writes a new dated file; a summary that adds blocks to an existing
  file is followed by `json_additions_check.py` against a copy of the old file.
- Every quoted statistic carries its population and its uncertainty (k/n, interval, test and p).
- Settings that change only uncertainties (bootstrap resamples, seeds) are taken from the registered runs, not
  from a script's default; check them before submitting.

## 7. References

- Any reference added or changed gets `\verifyref{URL}` right after the citation (DOI, arXiv or publisher URL).
  It prints in red until a person has checked the reference and removed the marker.
- Do not put comments or checking markers in the `.bib` files. Each cited entry has a `doi` or `url` taken from a
  verified source, never from memory. Check that a key does not already exist before adding one.
- List the references that are pending verification in your report.

## 8. Reporting to the authors

- Explain each experiment in full every time: what it is and how it is set up, the question it answers, how it
  answers it, the result with numbers, whether that is good or bad for the paper, and what it does and does not
  show. Define every internal label or metric when it first appears in a message.
- Give the numbers, not adjectives ("74.0% vs 64.1%, p = 2e-20", not "a large gain").
- Before running anything costly or long, give the breakdown first: what runs, how many configurations, the
  measured time per unit (from a smoke test or a registered run with the same settings), the total, and cheaper
  alternatives. Wait for approval.
- Record decisions in the author's words, with the date, in the stream's status file. Do not extend a decision
  beyond what was said; if it is ambiguous, ask.
- Stay on the question asked. A side topic gets one line, not an investigation.

## 9. Safe file deletion

Never run a deletion with a wildcard without first listing exactly what it matches. Run the same pattern with
`ls` or `echo`, review the list, then delete. Prefer explicit names. Move results aside (rename) instead of
deleting them when they might still be needed.

## 10. Cluster jobs (summary; full directive in docs/04_cluster_operations.md)

- Test before full runs: a smoke job on the debug partition, or on the login node for less than 5 minutes,
  exercising the full data path. Hold the full job until the smoke test passes.
- Walltime = measured ceiling + 30%. Jobs are resumable per unit of work, with atomic writes.
- ML model calls (training, inference, interpretable potentials) go to GPU; featurisation and scoring to CPU.
  If the right environment is missing, stop and report; never fall back silently.
- Chain steps with SLURM dependencies, not with background driver shells. Log every submission in
  `reports/JOBS_<stream>.txt`.
- Memory-hungry work never runs on login nodes.

## 11. Python environments <ADAPT>

List every environment the project uses, with its path and purpose. Verify imports with the environment's own
Python before writing a job script; do not rely on this table alone.

| Env | Path | Purpose |
|---|---|---|
| `<project_env>` | `/path/to/envs/project_env` | analysis scripts (numpy, pandas, ...) |
| `<gpu_env>` | `/path/to/envs/gpu_env` | model training and inference (torch + CUDA) |

Note here anything non-obvious about activation: environments that must be activated rather than called by path
(e.g. for their own `libstdc++`), module loads required before Python, editable installs used via `PYTHONPATH`.

## 12. Clusters <ADAPT>

Describe the machine(s) the project runs on, at the level of detail that lets an agent write a correct job
script without guessing: partitions with their hardware, memory and walltime limits, per-user constraints,
account/QOS requirements, scratch paths, and how GPU jobs load their libraries. If the repository is mirrored
on more than one cluster, describe each — paths, partitions and environments differ between them — and instruct
agents to check `hostname` before writing a job script, and to check the other cluster's copy before calling a
file or model missing. `docs/04_cluster_operations.md` ends with a complete filled-in example for two real
clusters; copy its level of detail.

Minimum content per cluster:

| Item | Value |
|---|---|
| Name / hostname pattern | |
| CPU partition(s), memory per node and per CPU, walltime limits | |
| GPU partition(s), GPU type, `--gres` or equivalent, required module loads | |
| Debug/quick partition and its limits, or "none — smoke-test how" | |
| Account/QOS line required? | |
| Scratch path | |
| Login-node memory threshold above which processes are killed | |
| Per-user job limits worth knowing | |

Plus a copy-paste CPU and GPU `#SBATCH` header for the common case.

## 13. Paper files <ADAPT>

- Main text: `paper/main.tex`; supplementary: `paper/supplementary.tex`; bibliography: `paper/library.bib`.
- Compile with: `<tectonic main.tex | latexmk -pdf main.tex>`.
- Earlier versions are archived; edit only the current version.

## 14. Writing stance: the direction of the AI bias, and when the counter-rules apply

AI assistants systematically frame results below what the evidence supports. The models are trained to hedge
and to doubt their own output, which serves them well on long agentic tasks, but in a paper prepared for
peer review it turns strong results into a list of caveats. The failure gets worse under compression: asked
to shorten a text, assistants cut the strength and keep the caveats, because a caveat looks like content and
confidence looks like decoration.

The counter-rules below are stage-dependent. Applying them too early is its own failure: an agent performing
advocacy while the evidence is still in flux is worse than a hedging one, because premature confidence can
fossilize into text that no longer matches the data. During the research phase, hedged writing is acceptable;
the framing rules hurt only when the paper is being prepared for peer review, and that is when they activate.

### 14a. Research phase: registration writing

While the research is ongoing and the paper is growing as a record of it:

- Write down what was measured, with its population, its uncertainty, and its verification status, as plainly
  as you can. Do not invest in framing or polish; most of this text will be compressed, rewritten, or moved
  later, and the framing decisions will be remade with better information.
- Do not assert as settled what the claims registry does not yet support. A result that is pending, drawn
  from a single run, or awaiting a rerun is written as such; `\tbdval` marks numbers that do not exist yet.
- Hedging at this stage is acceptable and often accurate. Do not remove hedges from working text, and do not
  add them either: write neutrally and move on.
- Never invent numbers, comparisons, or priority claims at any stage. Accuracy governs in both directions,
  always.

### 14b. Publication pipeline: the counter-rules

When the paper enters the publication pipeline (`docs/05_publication_pipeline.md`), the framing rules switch
on. Frame every result at exactly the strength the evidence supports, never stronger and never softer.

- Verified results are stated as plain facts, with their numbers. Hedging ("seems to", "appears to",
  "suggests", "potentially", "modest") is reserved for genuinely uncertain or indirect evidence.
- Lead with what the result establishes. Limitations come after, stated factually, paired with the mechanism
  and the route forward where one exists.
- Do not deflate own results ("only", "merely", "just", "far below") unless accuracy strictly requires it.
  A caveat that is required must carry information: what property of the method or comparison matters.
- A failure that is diagnosable or recoverable is a result: say how it can be identified, filtered, routed,
  or repaired.
- Accuracy governs in both directions. This stance is not a license to overclaim: no invented numbers, no
  unsupported comparisons, no priority claims. Every sentence must say something verifiable.

## 15. Scientific writing tone <ADAPT if needed>

The paper must read as objective and impartial.

- No editorial or dramatising voice ("confronted head-on", "defeats", "blind to"); use neutral technical terms
  ("tested against", "is not separated by", "is invariant to").
- No self-congratulatory meta-commentary about the paper's honesty, thoroughness or novelty. State limitations
  factually.
- No conversational labels ("the proposed fix", "not merely", "not just"); describe what a component does.
- No defensive "rather than" constructions; state the finding.
- No informal parenthetical asides and no em-dash interjections; numeric ranges with "--" are fine.
- Colons only for enumerations or block quotations, not to introduce an aside.
- No lists of what a section does not do as a rhetorical device.
- "Recommended configuration" for empirically justified choices; "default" only for conventions and code
  defaults.
- Be direct; leave details and secondary figures to the supplementary.
