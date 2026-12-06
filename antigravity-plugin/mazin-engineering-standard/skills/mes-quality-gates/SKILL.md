---
name: mes-quality-gates
description: >-
  Evaluate and enforce MES v3.5.0 Quality Gates (G1-G10) with state-machine transitions
  (mes gate status / advance), formal outcome vocabulary (VERIFIED / PARTIAL / ACCEPTED-RISK),
  offline-verifiable signed gate receipts (mes verify), spec-to-code drift analysis (mes analyze),
  and quality ratchet (mes score --ratchet / mes release-check).
---

# MES v3.5 Quality Gates, Signed Receipts & Drift Analysis

Use this skill whenever checking gate readiness, advancing `current_gate`, verifying receipts offline, or running release/drift checks.

## 1. Inspect Gate State & Run Drift Analysis
```bash
mes gate status .
mes analyze .
mes context . --compact --stdout
```

## 2. Enforce Evidence & Formal Outcome Contract
Every completed deliverable or gate transition MUST report one exact outcome:
- **VERIFIED**: All checks, validations, and evidence succeeded cleanly after the final edit.
- **PARTIAL**: Some checks passed while named items remain unverified or failing (explicitly list what is not proven).
- **ACCEPTED-RISK**: Transition accepted with a documented `--reason` explaining the known risk and mitigation owner.

Advance and verify gates with cryptographic hash-chained receipts:
```bash
mes gate advance . G1 --outcome VERIFIED
mes gate advance . G2 --outcome ACCEPTED-RISK --reason "Latency load test deferred to staging G7"
mes verify .
```

## 3. Anti-Rationalization Rules (ممنوع تبرير التخطي)
| Excuse / العذر | Reality / الحقيقة | Mandatory Action / الفعل الإلزامي |
|---|---|---|
| "Code looks right, tests will probably pass." | Unexecuted checks are not evidence; post-edit runs invalidate older passes. | Re-run tests after the final edit and record real output. |
| "Let's check `[x]` now and attach evidence later." | `mes gate advance` blocks `[x]` without `دليل` or `Evidence:`. | Link the actual test file, command output, or artifact first. |
| "Don't mention the skipped/failing edge case." | Hiding gaps turns `PARTIAL` into a false `VERIFIED`. | Report exact scope, skipped cases, or record `ACCEPTED-RISK --reason`. |
| "Traceability can wait until release." | After `G6`, `mes validate` fails if `Test ID` does not exist under `tests/`. | Keep `SRS`, `TRACEABILITY_MATRIX.md`, and tests synchronized on every spec. |
