# Compression P3 — execute the approved plan

Paste after the human has approved or amended the P2 plan. One section at a time.

---

Execute the compression plan for [SECTION NAME] only.

Budget: [N] words (currently [M]).

Rules:
- Compression cuts scaffolding, never strength. When shortening, the failure mode is to keep the
  caveats and cut the confident statements, because a caveat looks like content and confidence looks like
  decoration. Cut redundancy, throat-clearing, and repeated framing; keep the plain declarative statements
  of verified results intact. If a limitation and the result it belongs to cannot both survive the budget,
  keep the result and compress the limitation to its factual core — never the reverse.
- Implement only what the approved plan lists for this section. No additional rewrites, no
  style improvements beyond the plan, no reordering of what was not mentioned.
- Numbers are frozen. If compression requires removing a sentence carrying a registered
  number, check whether that number appears elsewhere or moves to the SI with the passage;
  report any number that would vanish from the paper entirely — those cases are mine to decide.
- Move, don't delete. Content marked "move to SI" is inserted into the supplementary file at
  the planned destination with enough framing to read standalone, and its main-text citation
  is adjusted (e.g. "Supplementary Section X").
- After editing, check `git diff` and confirm only the intended lines changed. Span-based
  replacements have previously swallowed neighbouring content; verify before compiling.
- Compile with [tectonic] and report errors and undefined references.
- Update the handoff/register file [reports/...handoff....md] with what changed, what moved
  where, and what was verified.

Report: word count before and after, the moves executed, any number at risk of vanishing,
compile status. Then stop — the next section waits for my go.
