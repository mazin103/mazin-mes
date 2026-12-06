# 02 — Lifecycle and Quality Gates

## Phases and Gates
```
none (init) → G0 Discovery/Feasibility → G1 Brief → G2 Requirements → G3 Architecture → G3b Contracts
        → G4 UX/UI → G4-UX → G4-UI → G5 Development → G5b Layers → G5c System Guide
        → G6 QA → G7 Security → G8 Release → G8b Commercial Handover → G9 Operations → G10 Improvement
```
G4 may run in parallel with G3, and G6/G7 with G5 (continuous testing and security). **Critical gates must never be bypassed**: G2 before G5; G7 and G6 before G8.

## Gate Rules
1. **Every item has an ID** (such as `G2-03`) in `checklists/QUALITY_GATES.md`.
2. **Pass with Evidence:** link, path, or command output. "Done" without evidence = incomplete.
3. **Formal Waiver**: recorded in the Decision Log (reason, owner, risk, expiration date).
4. **Regression**: discovering a fundamental defect from an earlier gate sends the project back to that gate.
5. Update `current_gate` in `mes.config.yml` only upon passing.

## Accepted Evidence Types
| Type | Example |
|---|---|
| Document | Approved `docs/SRS.md`, ADR-003 |
| Command Output | `npm test` → 214 passed, 0 failed (with date and commit) |
| Automated Report | Attached and reviewed SAST/SCA/SBOM report |
| Runtime Snapshot | Staging environment link + smoke test result |
| Sign-off | Documented approval with name, role, and date |

## Concise Entry/Exit Criteria
| Gate | Entry | Key Exit Deliverable |
|---|---|---|
| G1 | Idea/request | Project Brief, assumptions/questions, initial scope, initial risk register |
| G2 | G1 | SRS with numbered requirements and acceptance criteria, planned traceability |
| G3 | G2 | Architecture + ADRs + trust boundaries + initial Threat Model + data design |
| G4 | G2 | Flows, states, responsive/RTL design, accessibility checklist |
| G5 | G3 (+G4) | Code + tests + updated documentation |
| G6 | G5 | Executed test plan, triaged defects, results log |
| G7 | G5/G6 | Security review, automated scans, Critical/High findings remediated |
| G8 | G6 + G7 | Release checklist, rollback plan, backup, deployment approval |
| G9 | G8 | Monitoring, SLOs, Runbooks, incident management |
| G10 | G9 | Periodic review, improvements, roadmap |

## Versioning and Naming
- **SemVer** for releases. **Conventional Commits** for commits. **Keep a Changelog** for the changelog.
- Short-lived branches (Trunk-based preferred); any branch living longer than a few days requires justification.

## Suggested Process Health Metrics (DORA and Others)
Deployment frequency, Lead time for changes, Change failure rate, Time to restore. Used **to improve the system, not to evaluate individuals**.
