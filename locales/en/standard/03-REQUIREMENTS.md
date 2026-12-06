# 03 — Requirements

## Identifier Types
| Prefix | Type | Example |
|---|---|---|
| `FR-` | Functional | FR-012 |
| `NFR-` | Non-Functional | NFR-004 |
| `BR-` | Business Rule | BR-007 |
| `SEC-` | Security (can count as NFR) | SEC-003 |
| `UC-` | Use Case | UC-002 |
An ID **is never reused**, even if the requirement is deleted (mark it Deprecated).

## Requirement Quality (Concise INVEST/SMART Checklist)
Specific, Measurable, Achievable, Value-aligned, **Testable**, Atomic (single idea), Non-contradictory.
Avoid: "fast", "easy", "secure", "modern" without measurement.

| Bad | Good |
|---|---|
| The system is fast | NFR-001: P95 response time for `GET /orders` ≤ 300 ms at 200 req/s in staging |
| Secure | SEC-002: Lock out after 5 consecutive failed logins for 15 minutes and record in audit log |
| Easy to use | NFR-007: A new user completes booking in ≤ 3 minutes unassisted in 8 out of 10 usability tests |

## Acceptance Criteria
Write in **Given / When / Then** format or an executable checklist:
```
FR-010 — Password Reset
Given a registered user with email a@x.com
When they request a password reset
Then a single-use link valid for 30 minutes is sent, and the same response is shown whether the email is registered or not (preventing account enumeration)
```

## Priority (MoSCoW) and Scope
- **Must**: Without it, no value / no release. **Should**: Important, can be deferred. **Could**: Desirable. **Won't (this time)**: Out of this release — explicitly recorded.
- Restrict the MVP to the smallest set that **proves value**. Every scope addition is logged with its impact on timeline, cost, and risk.

## Non-Functional Requirements: Domain Inspection Checklist
Performance, Capacity & Scaling, Availability & Reliability, Security, Privacy, Accessibility, Usability, Compatibility (browsers/devices),
Maintainability & Testability, Observability, Backup & Recovery, Localization/Languages/RTL, Compliance, Operating Cost, Sustainability.

## Traceability
`FR/NFR` → component/design → `Test ID` → release. Stored in `docs/TRACEABILITY_MATRIX.md` and checked by `mes_validate.py`.

## Change Management
Changing an approved requirement: record the reason, impact, and approval, and update tests and traceability. Silent changes are forbidden.

## Open Questions
Never hide ambiguity: record it in `docs/PROJECT_BRIEF.md` (§8) with its type, impact, and resolution method. Do not build on unstated assumptions.
