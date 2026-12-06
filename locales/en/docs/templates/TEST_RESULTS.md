# Integrated Test Execution Results

> **MES Scope Boundary:** MES validates recorded execution evidence or documented manual handoff; MES does not run browsers itself.

| Field | Value |
|---|---|
| Project / Release | TODO |
| `system_type` | `web-app` / `api-service` / `cli-tool` / `mobile-app` / `library` / `data-pipeline` |
| Last Run | TODO |

## 1. Role-Based Access Control (RBAC) Matrix
| Role | Action | Expected | Actual (UI/API) | Result |
|---|---|---|---|---|
| Admin | TODO | Allowed (200) | TODO | TODO |
| Standard User | TODO | Denied (403) | TODO | TODO |

## 2. Realistic Synthetic Data & UAT Sign-off
- **Synthetic dataset file:** TODO (zero real PII)
- **UAT minutes:** Reviewer TODO — Scenarios TODO — Outcome & sign-off date TODO.

## 3. Operational Acceptance (OAT Dry Run), Smoke, Migration & DR
- **Smoke command:** `TODO` — exit code & observed latency TODO.
- **OAT / Restore drill:** Backup & restore measured time vs RTO, plus alerting checks.

## 4. Cross-Browser / Device, Localization/RTL & Accessibility
| Browser / Device | OS / Viewport | Result | Screen Reader / RTL / Dates-Numbers-Currency Check |
|---|---|---|---|
| Chrome Desktop | Windows/macOS | TODO | TODO |
| Safari / Mobile | iOS/Android | TODO | TODO |

## 5. Performance, Load & Concurrency / Idempotency
- **Load profile:** Concurrent users TODO | p95 latency TODO | Error rate ceiling TODO.
- **Concurrency & Idempotency:** Concurrent duplicate submission check with zero duplicate records.
