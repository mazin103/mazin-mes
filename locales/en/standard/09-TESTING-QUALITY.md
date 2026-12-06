# 09 — Testing and Quality Assurance

## Strategy
| Level | Purpose | Approximate Share | Notes |
|---|---|---|---|
| Unit | Fast, isolated logic | Majority | Deterministic; no network, system clock, or uncontrolled randomness |
| Integration/API | Integration with DB/services | Moderate | Real databases in containers; do not mock everything |
| Contract | Contracts between services/clients | When multiple interfaces exist | OpenAPI/Pact |
| E2E | Core user journeys | Fewest | Stable, few, high-value |
| Smoke | Deployment health | After every deploy | Minutes |
| Regression | Prevent defect recurrence | Cumulative | Every fixed defect = a test |
| Performance/Load/Stress/Soak | Limits and behavior under load | Standard+ as needed | Pre-measured targets |
| Security | See `07-SECURITY.md` | Standard+ | SAST/SCA/DAST/review |
| Accessibility | WCAG 2.2 AA | UIs | Automated + manual |
| Compatibility | Browsers/devices/OSes | Per requirements | Documented matrix |
| Recovery/Backup | Restore and recovery | Standard+ | Actual execution test |
| Chaos/Resilience | Behavior under failure | Critical | In staging first |

## Rules
1. Tests are **written alongside the feature** and derived from acceptance criteria.
2. **Failing test first** for a bug fix (reproduces the issue), then the fix.
3. No flaky test is left behind: fix it or quarantine it with a ticket and due date — never ignore it.
4. Never skip a test (`skip`) without a documented reason and ticket. Never weaken an assertion just to pass a build.
5. **Coverage is an indicator, not a target**; also rely on mutation testing for critical logic and on risk analysis.
6. Test data: synthetic or anonymized; no raw production data.
7. The test environment closely mirrors production (same versions/core configuration).

## Recording Results
Every significant test: **Test ID, Requirement, Scenario, Expected, Actual, Result, Evidence**. (`docs/templates/TEST_PLAN.md`).
For commands: record the command, output, date, and commit hash.

## Defect Management
| Severity | Definition | Decision |
|---|---|---|
| S1 Critical | Data loss, exploited vulnerability, total outage | Blocks release |
| S2 High | Core function broken with no workaround | Blocks unless signed exception |
| S3 Medium | Secondary function / workaround exists | Scheduled |
| S4 Low | Cosmetic | Managed backlog |
For each defect: reproduction steps, root cause, fix, and regression test.

## Entry and Exit Criteria
- **Entry**: Feature complete and builds, environment ready, data available.
- **Exit (G6)**: All `Must` tests passing, no open S1/S2 without signed exception, results documented, key risks covered.

## Performance Testing
Define: realistic scenarios, realistic data volume, targets (P95/P99, error rate, throughput), and documented environment. Report **measured results and conditions**, not estimates.

## Adaptive Test Planning & 19-Type Catalog (`test-plan.json`)
> **MES Scope Boundary:** MES is a CLI tool and does not execute browsers or auto-detect agent capabilities. It defines **what tests are required** based on `system_type`, `profile`, and declared `agent_capabilities`, and enforces recorded `evidence_ref` (or documented `handoff_note` for `manual` tests). Machine-readable matrix: [`standard/testing-matrix.json`](testing-matrix.json).

### Reference Applicability Matrix (`system_type` × Profile)
| System Type | Mandatory (`Standard`) | Additional in `Critical` | Not Applicable (Recorded with Reason) |
|---|---|---|---|
| `web-app` | `e2e`, `rbac` (if >1 role), `smoke`, `regression`, `accessibility`, `cross-browser`, `usability` | `uat`, `oat`, `performance`, `dast`, `recovery`, `concurrency`, `realistic-data` | `compatibility` (covered via cross-browser matrix) |
| `api-service` | `contract`, `integration`, `smoke`, `regression`, `dast` | `performance`, `concurrency`, `recovery`, `oat`, `realistic-data` | `cross-browser`, `usability`, `e2e` |
| `cli-tool` | `smoke`, `regression`, `compatibility` | `dast`, `oat` | `e2e`, `cross-browser`, `accessibility`, `usability` |
| `mobile-app` | `e2e`, `cross-browser` (device matrix), `accessibility`, `smoke`, `regression` | `uat`, `performance`, `dast` | `compatibility` |
| `library` | `regression`, `compatibility`, `contract` | `dast` | `e2e`, `uat`, `cross-browser`, `accessibility`, `usability` |
| `data-pipeline` | `integration`, `migration-backup`, `regression` | `recovery`, `performance`, `realistic-data` | `cross-browser`, `accessibility`, `usability`, `e2e` |

- **Execution Modes in `test-plan.json`:**
  1. `mode = "agent"`: requires the test's needed capability (`browser`, `shell`, `network`, `device`) in `agent_capabilities` plus `evidence_ref`.
  2. `mode = "manual"`: requires a clear `handoff_note` for the QA/product team and emits a visible **warning** in validation output.
  3. **Subprocess test runner:** `mes test-run` runs the declared command using `stdlib` `subprocess`, stores exit code & output in `.mes-artifacts/test-run.json`, and blocks `G6` closure on failure.

### Official Testing Standards References
- **ISTQB Standards & Official Glossary:** <https://www.istqb.org/> · <https://glossary.istqb.org/>
- **NIST SP 800-115 (Technical Guide to Information Security Testing):** <https://csrc.nist.gov/pubs/sp/800/115/final>
- **ISO/IEC/IEEE 29119 Software Testing (browser access; site blocks automated crawlers):** <https://www.iso.org/standard/81291.html>
- **OWASP Web Security Testing Guide:** <https://owasp.org/www-project-web-security-testing-guide/>
- **W3C WCAG 2.2 & Evaluation Overview:** <https://www.w3.org/TR/WCAG22/> · <https://www.w3.org/WAI/test-evaluate/>
- **OpenAPI Specification:** <https://spec.openapis.org/oas/latest.html>
- **Unicode CLDR:** <https://cldr.unicode.org/>

## Continuous Quality
Metrics: change failure rate, time to restore/fix, production defects vs. pre-release defects, age of open defects, test stability.
