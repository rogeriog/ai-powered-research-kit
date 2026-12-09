# Compression P1 — audit the draft against the format

Paste this prompt to the agent, filling the bracketed parameters.

---

You are auditing a manuscript for compression to journal format. Do not edit anything.

Journal targets (edit for the venue):
- Abstract: [150] words
- Main text (Introduction through Discussion, excluding Methods, references, captions): about [5,200] words
- Display items (figures + tables in main text): at most [8]

Files:
- Paper: [Paper/paper_vN.tex]
- Supplementary: [Paper/supplementary_vN.tex]
- Rules the text follows: [AGENTS.md and Paper/AGENTS.md if present]

Before measuring, read the repository's agent instructions and the claims registry
[reproducibility/claims.toml] so you know which numbers are registered and which macros
(\tbdval, \pendingval, \verifyref) mark pending content.

This audit marks the paper's entry into the publication pipeline: from this point on, the writing-stance
rules for the publication phase (the anti-deflation counter-rules in the agent instructions) apply in full
to everything you draft or edit. During the audit itself you edit nothing, but they govern every text you
produce in the stages that follow.

Measure and report:

1. Word counts per section (Introduction, each Results subsection, Discussion, Methods),
   excluding captions, tables, equations, and references. Give each section's count and its
   share of the total.
2. Abstract word count.
3. Display items in main text: each figure and table with its label, size class
   (single/double column, full width), and a one-line description of what it shows.
4. Redundancy scan: any table whose data is fully plotted in a figure, any figure panel
   whose content is fully stated in the text, any passage repeated in substance in two places
   (main text vs introduction, main text vs discussion).
5. Structure inventory: which sections are candidates for the SI by their nature
   (robustness checks, parameter sweeps, secondary formulations, extended methods)
   independently of quality.

End with a summary table: current total vs target total, and the excess that compression
and triage must together remove. No edits, no proposals beyond the scan — the plan is the
next step.
