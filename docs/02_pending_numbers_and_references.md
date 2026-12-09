# 2. Pending numbers and verifiable references

Drafts always contain numbers that are still running and references that someone added from memory or from a
search. Both must be visible in the PDF, so that no one has to read the LaTeX source to know what is unfinished.
`templates/latex/provenance_macros.tex` defines three markers.

## `\tbdval{LABEL}`: a number that does not exist yet

```latex
Through the full pipeline it reconstructs \tbdval{EVAL_RATE}\% of the $950$ structures
(McNemar $p=\tbdval{EVAL_MCNEMAR_P}$).
% EVAL_RATE: results/2026-01-15/evaluation_summary.json -> method.all.rate (see reports/PLACEHOLDERS.md)
```

- Prints a red `[TBD: EVAL_RATE]` in the PDF.
- The label is a row in `reports/PLACEHOLDERS.md` with the meaning and the results file and key path. Whoever
  fills the number needs nothing else.
- Use a label even when you think you know the value. A guessed value, or an old value left from a previous
  version, is indistinguishable from a checked one in the PDF.
- Labels are stable. A label that is no longer needed is marked `dropped` in the ledger with the reason.
- With `\submissiontrue` the build stops with "Pending value LABEL" if any `\tbdval` is left.

## `\verifyref{URL}`: a reference that a person has not yet checked

```latex
as in recent element-embedding work~\citep{doe2026elements}\verifyref{https://doi.org/10.24435/materialscloud:xx-00}
```

- Put it right after the citation, with the URL to check against (DOI, arXiv abstract, publisher page).
- It prints in red: `[verify reference: https://...]`.
- A person opens the URL and checks authors, title, year, venue and that the cited claim is in the source, then
  deletes the marker.
- Agents add `\verifyref` to every reference they add or change, and list the pending ones in their report.
- With `\submissiontrue` the markers disappear; still `grep` for them before submission.

### Bibliography rules

- No comments, markers or `note` fields for checking inside the `.bib` file. The `.bib` may be published, and
  nobody reads it while proof-reading.
- Every cited entry has a `doi` or `url` field with real metadata, so that the reference is clickable in the
  PDF. For arXiv preprints add `url = {https://arxiv.org/abs/<id>}` (plainnat ignores `eprint`).
- Fill missing metadata only from a verified source (publisher page, DOI resolver, arXiv), never from memory or
  from a model's suggestion.
- Before adding an entry, search for the key and the DOI in the existing `.bib` files to avoid duplicates.

## `\placeholder{TEXT}`: a block still to be written

A full-width yellow box for a missing paragraph, figure or table, with a sentence on what will go there and which
stream produces it. Use `\tbdval` for numbers inside sentences, and `\placeholder` only for whole blocks.

## Other drafting markers

Internal experiment labels (for example a blue `\expt{E4}`) may help navigation in titles and in an experiment
index. They are not cited in running text; refer to experiments by name or section.

## Workflow summary

| Situation | Marker | Ledger | Cleared when |
|---|---|---|---|
| Number pending | `\tbdval{LABEL}` | row in PLACEHOLDERS.md | value written and claim registered |
| Reference added or changed | `\verifyref{URL}` | listed in the report of whoever added it | a person checked it |
| Paragraph, figure or table missing | `\placeholder{...}` | status file of the stream | content written |
