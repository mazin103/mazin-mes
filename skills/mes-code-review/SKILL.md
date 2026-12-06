---
name: mes-code-review
description: >-
  Perform code reviews, release readiness checks, operational readiness checks, accessibility reviews
  (WCAG 2.2 AA / RTL), and outcome-verified status reports aligned with MES v3.5.0.
---

# MES v3.5 Code Review, Accessibility & Release Readiness

Use this skill when reviewing diffs/worktrees, auditing UI accessibility (`RTL`/`LTR`, WCAG 2.2 AA), checking operational readiness, or issuing release reports.

## 1. Select the Relevant Checklist
- Code review: `checklists/CODE_REVIEW.md`, `prompts/04_CODE_REVIEW.md`
- Accessibility / RTL: `checklists/ACCESSIBILITY.md`, `standard/05-UX-ACCESSIBILITY.md`
- Release / Ops: `checklists/RELEASE_CHECKLIST.md`, `checklists/OPERATIONAL_READINESS.md`, `mes release-check .`, `mes verify .`
- Status reporting: `docs/templates/STATUS_REPORT.md`

## 2. Review & Reporting Contract
- Report strictly verified outcomes using `VERIFIED`, `PARTIAL`, or `ACCEPTED-RISK` (or Arabic equivalents: **مكتمل ومتحقق** / **منفذ وغير متحقق** / **مخطط** / **متعذر مع السبب**).
- Never claim tests passed unless re-run after the final edit with all assertions intact.

## 3. Anti-Rationalization Rules
| Excuse / العذر | Reality / الحقيقة | Mandatory Action / الفعل الإلزامي |
|---|---|---|
| "Only CSS/docs changed; skip validation." | Broken relative links, RTL regressions, or gate drift fail `--strict` and `mes analyze`. | Run `mes validate --strict` and `mes analyze` before merging. |
| "UI works on English desktop." | Arabic RTL layout, empty/error/loading states, and contrast often fail silently. | Verify RTL/LTR, loading/empty/error/offline states, and WCAG 2.2 AA. |
| "Approving now; rollback plan can wait." | Unverified migrations or missing backups block safe recovery. | Confirm rollback steps, backups, and explicit signoff before release. |
