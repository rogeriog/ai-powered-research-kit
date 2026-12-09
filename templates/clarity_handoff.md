# Handoff and decisions register — [project / paper version]

One file per major revision round. This file is the memory of the rewriting process:
approved replacement texts, their approval status, the decisions the human ratified, and
the constraints for whoever applies the edits. Its purpose is persistence — no future
session, human or agent, should have to reconstruct why the text is the way it is, or
accidentally revert a deliberate choice.

Copy this template and fill it incrementally. Append; do not reorganize.

---

## How to use this file

- Each numbered item is one approved edit unit (a paragraph, a section, a table move).
  Write the replacement text verbatim and the exact span it replaces.
- Mark status honestly: APPROVED / APPROVED PENDING FINAL READ / DRAFT — unapproved text
  must never look approved.
- Every deliberate deletion gets a do-not-reintroduce note with its reason. Deletions are
  the first thing a well-meaning assistant reverts.
- Register cross-cutting rulings in the decisions section, and propose them for promotion
  into the permanent rules files (AGENTS.md, style canon). The human decides what becomes
  a rule.

---

## Item N — [passage name]

Status: APPROVED [date] / DRAFT
Replaces: [file], from [start marker] up to [end marker]

```
[verbatim replacement text]
```

Do-not-reintroduce notes:
- [each deliberate deletion or restructuring, with reason]

Constraints for application:
- [numbers unchanged / claims entries needed / compile checks / cross-reference repairs]

---

## Registered decisions

User-ratified rulings for this round. Do not reintroduce what these decisions removed.

- [decision, with date and one-line reason]

## Standing conventions promoted to rules files

- [convention, where it was written, date]
