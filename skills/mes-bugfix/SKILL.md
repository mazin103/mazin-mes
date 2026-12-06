---
name: mes-bugfix
description: >-
  Enforce the MES v3.5.0 fail-to-pass bugfix workflow (mes bug assess -> root-cause fix -> mes bug verify)
  aligned with playbooks/BUGFIX.md. Use whenever diagnosing and fixing a defect so reproduction is
  proven failing before the fix and passing after the fix with an offline-verifiable receipt.
---

# MES v3.5 Bugfix Fail-to-Pass Workflow

Use this skill for every bugfix (`project_mode: bugfix` or ad-hoc defect resolution).

## 1. Assess & Prove Failure First (`fail-to-pass`)
```bash
mes bug assess . --title "Fix integer overflow in invoice total" --severity S2 --test-cmd "python -m unittest tests.test_invoice"
```
This records reproduction details in `.mes-artifacts/bugs/BUG-###.json` and confirms the reproduction test actually fails **before** editing production code.

## 2. Root-Cause Fix (Minimal Reversible Diff)
- Identify the root cause, not just the symptom; search for sibling occurrences.
- Never silence exceptions or relax assertions to turn a red test green.

## 3. Verify Fix & Generate Receipt
```bash
mes bug verify . BUG-001
mes verify . BUG-001
```
Confirms the transition `failed -> passed`, updates the bug status to `VERIFIED`, and writes a hash-chained receipt under `.mes-artifacts/receipts/BUG-001.json`.

## 4. Anti-Rationalization Rules
| Excuse / العذر | Reality / الحقيقة | Mandatory Action / الفعل الإلزامي |
|---|---|---|
| "I already spotted the bug visually, no need to run a failing test first." | Without observing the failing test first, you cannot prove the test actually catches the bug. | Run `mes bug assess` before changing code. |
| "I'll adjust the expected test output to match my fix." | Relaxing assertions masks regressions. | Keep strict assertions proving the original requirement. |
| "I fixed this instance; other callers are probably fine." | Copy-pasted bugs frequently recur across handlers. | Search sibling sites before running `mes bug verify`. |
