# MES v2 — Quality Gates

**How to use:** Every item has a fixed ID. Tags `[L S C]` indicate: **L**ite · **S**tandard · **C**ritical — included letters mean the item is mandatory for that Profile.
Passing an item requires citing evidence (file path, command, or link). No pass without evidence. Any exception must be recorded in `docs/DECISION_LOG.md`.
Write evidence after the dash: `— Evidence: docs/SRS.md#fr`.

## G0 — Discovery & Commercial Feasibility
- [ ] G0-01 [L S C] `docs/DISCOVERY.md` specifies the target user segment and core pain point.
- [ ] G0-02 [L S C] `docs/DISCOVERY.md` lists at least 2 competing alternatives or declares `"Internal tool: no external market"`.
- [ ] G0-03 [L S C] `docs/DISCOVERY.md` declares the delivery track (`Launch MVP` or `Internal Utility`) with time/effort estimate.
- [ ] G0-04 [S C] `docs/business-model.json` contains all 5 mandatory keys (`segments`, `value_proposition`, `channels`, `revenue_or_value`, `cost_drivers`).
- [ ] G0-05 [S C] `docs/DISCOVERY.md` documents a phased roadmap with >= 3 milestones, owners, and effort estimates.
- [ ] G0-06 [S C] `docs/DISCOVERY.md` maps domain controls using `"Maps control X to §Y. Evidence attached; compliance determination is outside MES scope"` or `"N/A"`.
- [ ] G0-07 [C] (Manual) Sponsor feasibility review and sign-off (name + date) recorded in `docs/DISCOVERY.md`.

## G1 — Discovery
- [ ] G1-01 [L S C] Problem, goal, and value are clear and documented.
- [ ] G1-02 [L S C] Users and stakeholders are identified.
- [ ] G1-03 [S C] Facts, assumptions, and open questions are separated and documented.
- [ ] G1-04 [L S C] Initial scope (in/out) is defined.
- [ ] G1-05 [S C] Constraints (time, budget, technical, legal) are documented.
- [ ] G1-06 [S C] Initial risk register exists (`docs/RISK_REGISTER.md`).
- [ ] G1-07 [L S C] Profile is selected and justified in `mes.config.yml`.
- [ ] G1-08 [S C] Processed data and sensitivity are identified; likely legal requirements are known.
- [ ] G1-09 [C] Stakeholder review and Project Brief sign-off completed.

## G2 — Requirements
- [ ] G2-01 [L S C] Numbered requirements (FR/NFR) with MoSCoW priorities.
- [ ] G2-02 [L S C] Every Must/Should requirement has testable acceptance criteria.
- [ ] G2-03 [S C] NFRs are measurable (performance, security, reliability, accessibility, privacy).
- [ ] G2-04 [S C] Out-of-scope items and future release candidates are documented.
- [ ] G2-05 [S C] Initial traceability matrix created (every FR/NFR recorded).
- [ ] G2-06 [S C] Business rules and roles/permissions are defined.
- [ ] G2-07 [C] SRS formally reviewed and approved (name/date).

## G3 — Architecture
- [ ] G3-01 [L S C] Chosen architecture is described with a diagram.
- [ ] G3-02 [S C] Key alternatives compared, with an ADR for every major decision.
- [ ] G3-03 [S C] Trust boundaries and data flows are documented.
- [ ] G3-04 [S C] Initial Threat Model (STRIDE for key flows).
- [ ] G3-05 [S C] Failure modes and recovery strategy analyzed.
- [ ] G3-06 [S C] Data design (ERD, constraints, indexes, retention, RPO/RTO).
- [ ] G3-07 [S C] Dependencies and tech choices vetted (version, support, vulnerabilities, license).
- [ ] G3-08 [C] Independent architecture review completed.
- [ ] G3-09 [S C] (If AI is used) A0–A3 classification and AI System Card completed.
- [ ] G3-10 [L S C] `docs/ARCHITECTURE_DECISIONS.json` declares framework/database/auth/deployment with rationale and approver **before** the first line of code.

## G3b — Extensibility & Integration Contracts
- [ ] G3B-01 [L S C] `docs/contracts-index.json` documents the integration table or declares `"standalone": true`.
- [ ] G3B-02 [L S C] `docs/contracts-index.json` declares `versioning_policy` (SemVer 2.0.0 or URI versioning).
- [ ] G3B-03 [L S C] `docs/ARCHITECTURE.md` defines module boundaries and layer isolation rules.
- [ ] G3B-04 [S C] Every external integration in `docs/contracts-index.json` defines `timeout_ms > 0`, `retry_policy`, and `RFC9457` error format.
- [ ] G3B-05 [C] (Manual) Zero-downtime contract deprecation and backward-compatibility migration plan documented in `docs/MIGRATION_PLAN.md`.

## G4 — UX/UI
- [ ] G4-01 [S C] Core user flows are documented.
- [ ] G4-02 [S C] UI states (loading, empty, error, success, offline) are designed.
- [ ] G4-03 [S C] Responsive design + RTL/LTR support as required.
- [ ] G4-04 [S C] Accessibility checklist (WCAG 2.2 AA) applied to design.
- [ ] G4-05 [S C] Usability testing/review with representative users (even lightweight).
- [ ] G4-06 [S C] No dark patterns; privacy consent flows are clear.

## G4-UX — User Research, IA & Usability
- [ ] G4-UX-01 [L S C] `docs/UX_RESEARCH.md` documents >= 3 Top Tasks and their context of use.
- [ ] G4-UX-02 [L S C] `docs/UX_RESEARCH.md` includes an Information Architecture (IA) hierarchy.
- [ ] G4-UX-03 [L S C] User journey documents entry, error, and recovery paths per Top Task.
- [ ] G4-UX-04 [S C] (Manual) Nielsen 10 Heuristics inspection (`H1–H10`) documented with remediation links.
- [ ] G4-UX-05 [S C] `docs/ux-metrics.json` reports `sus_score >= 68`, `task_completion_pct >= 80`, and `participants_count >= 3` (`>= 5` C).
- [ ] G4-UX-06 [C] (Manual) Moderated unassisted usability test session signed off by UX reviewer.

## G4-UI — Design System, Interaction & Arabic Accessibility
- [ ] G4-UI-01 [L S C] `docs/design-tokens.json` achieves WCAG 2.2 contrast (`>= 4.5:1` normal text, `>= 3.0:1` large/UI).
- [ ] G4-UI-02 [L S C] `docs/design-tokens.json` enforces `body_font_px >= 16` and `touch_target_px >= 24`.
- [ ] G4-UI-03 [L S C] `docs/UX_UI_SPEC.md` specifies interactive component state matrix (`default/hover/focus-visible/disabled/loading`).
- [ ] G4-UI-04 [S C] `docs/design-tokens.json` enforces UI budgets (`lcp_max_ms <= 2500`, `inp_max_ms <= 200`, `cls_max <= 0.1`).
- [ ] G4-UI-05 [S C] `docs/UX_UI_SPEC.md` defines Arabic BiDi and `Intl/CLDR` formatting rules for numbers, dates, and currencies.
- [ ] G4-UI-06 [S C] (Manual) Keyboard navigation and Arabic screen-reader verification log recorded in `docs/UX_UI_SPEC.md`.
- [ ] G4-UI-07 [C] (Manual) Interactive prototype sign-off at `200%` zoom and `320px` reflow recorded.
- [ ] G4-UI-08 [S C] `docs/design-tokens.json` declares a spacing scale (`spacing.scale`), `radius`, and `components.buttons` with button states (default/hover/focus-visible/disabled/loading).

## G5 — Development
- [ ] G5-01 [L S C] Code builds and runs with documented, reproducible commands.
- [ ] G5-02 [L S C] Input validation and error handling enforced at system boundaries.
- [ ] G5-03 [L S C] No secrets in repository or logs (automated scan in S/C).
- [ ] G5-04 [L S C] Tests added alongside features.
- [ ] G5-05 [S C] CI runs lint/typecheck/tests/security/build.
- [ ] G5-06 [S C] Code review completed for every change; main branch protected.
- [ ] G5-07 [S C] Dependencies pinned via lockfile and audited.
- [ ] G5-08 [S C] CHANGELOG and operations/README docs updated.
- [ ] G5-09 [S C] Traceability updated (Requirement → Component → Test).
- [ ] G5-10 [C] Signed commits and strict branch protection enforced.
- [ ] G5-11 [L S C] `docs/doc-sources.json` covers every runtime dependency with a current doc source (version + URL + checked date).
- [ ] G5-12 [L S C] Every agent task starts from a structured brief (Context/Task/Constraints/Output shape) checked by `mes task lint`.
- [ ] G5-13 [L S C] `docs/GUARDRAILS.md` declares protected paths, approval owners and destructive actions, enforced by `mes guard`.
- [ ] G5-14 [S C] CI runs `mes review` on every pull request and publishes the review artifact.

## G5b — Layer Implementation (Backend / Frontend / Database)
- [ ] G5BE-01 [L S C] *(If Backend)* `docs/openapi.json` declares `3.x` spec version and >= 1 route under `paths`.
- [ ] G5BE-02 [L S C] *(If Backend)* `docs/openapi.json` defines `components.securitySchemes` and `4xx/5xx` error responses.
- [ ] G5BE-03 [S C] *(If Backend)* Rate limiting, IDOR/BOLA authorization, and API integration tests verified.
- [ ] G5FE-01 [L S C] *(If Frontend)* `docs/frontend-budget.json` declares >= 2 browsers and `measured_initial_bundle_kb <= max_initial_bundle_kb`.
- [ ] G5FE-02 [S C] *(If Frontend)* UI component/E2E tests verify loading, empty, and error states.
- [ ] G5DB-01 [L S C] *(If Database)* Versioned scripts exist under `migrations/` with a clean zero-to-seed command.
- [ ] G5DB-02 [S C] *(If Database)* Migration rollback path and critical query `EXPLAIN` checks documented in `docs/DB_PERFORMANCE.md`.
- [ ] G5DB-03 [C] (Manual) *(If Database)* Load test and DB failure recovery benchmark recorded in `docs/DB_PERFORMANCE.md`.

## G5c — System Understanding & Documentation
- [ ] G5C-01 [L S C] `docs/STRUCTURE_MAP.md` lists every primary source file in the repository.
- [ ] G5C-02 [L S C] `docs/SYSTEM_GUIDE.md` provides a single-command zero-to-run workflow.
- [ ] G5C-03 [L S C] Every public function and class in source files includes a docstring.
- [ ] G5C-04 [S C] `docs/SYSTEM_GUIDE.md` explains language/tech choice rationale and runtime execution flow.
- [ ] G5C-05 [S C] `docs/GLOSSARY.md` defines project domain terminology (>= 3 terms).
- [ ] G5C-06 [C] (Manual) Independent architecture-to-code walkthrough signed off in `docs/SYSTEM_GUIDE.md`.

## G6 — QA
- [ ] G6-01 [L S C] Critical tests pass (command output recorded).
- [ ] G6-02 [S C] Integration/API and E2E tests pass for core journeys.
- [ ] G6-03 [S C] Every Must requirement has a passing test (verified in traceability matrix).
- [ ] G6-04 [S C] No open S1/S2 defects without signed exception.
- [ ] G6-05 [S C] No skipped or flaky tests without a tracking ticket and reason.
- [ ] G6-06 [S C] Automated + manual accessibility testing completed for UIs.
- [ ] G6-07 [S C] Performance testing against NFRs completed where targets exist.
- [ ] G6-08 [S C] Backup restore test actually executed.
- [ ] G6-09 [C] Resilience/DR failover test executed.
- [ ] G6-10 [S C] *(When roles > 1)* Role-Based Access Control (`RBAC`) role × action matrix tested across allowed/denied flows.
- [ ] G6-11 [S C] Tested with realistic daily workflow scenarios and synthetic non-PII data (`docs/templates/TEST_RESULTS.md`).
- [ ] G6-12 [S C] *(Per test plan / Critical)* Signed User Acceptance Testing (`UAT`) minutes recorded.
- [ ] G6-13 [S C] Operational Acceptance Testing (`OAT / Dry Run`: backup, restore, and monitoring drill) executed.
- [ ] G6-14 [L S C] Smoke test (`Smoke`: single health/boot command succeeds).
- [ ] G6-15 [S C] *(When API/Contract applies)* API Contract tests verify responses match `docs/openapi.json`.
- [ ] G6-16 [S C] *(When UI applies)* Cross-browser and cross-device matrix tested.
- [ ] G6-17 [S C] *(When UI/L10n applies)* Localization & `RTL` layout, dates, numbers, and currencies verified.
- [ ] G6-18 [C] Concurrency and idempotency tested under parallel/duplicate requests without double-writes.
- [ ] G6-19 [S C] *(Per system type)* Runtime & OS compatibility matrix verified (`Compatibility`).
- [ ] G6-20 [S C] Adaptive `test-plan.json` validated against system type, declared `agent_capabilities`, and evidence/handoff rules.

## G7 — Security
- [ ] G7-01 [L S C] No known critical vulnerabilities in dependencies (SCA).
- [ ] G7-02 [S C] Authentication and authorization reviewed for every resource/operation.
- [ ] G7-03 [S C] Secret scan (code and git history) is clean.
- [ ] G7-04 [S C] SAST executed and findings triaged.
- [ ] G7-05 [S C] Inputs, file uploads, and APIs reviewed (injection, XSS, CSRF, SSRF).
- [ ] G7-06 [S C] Verified against ASVS 5.0 at the level specified by Profile.
- [ ] G7-07 [S C] Security headers, CORS, and production settings reviewed.
- [ ] G7-08 [S C] SBOM generated for every distributed release.
- [ ] G7-09 [S C] Critical/high findings resolved or formally accepted with sign-off.
- [ ] G7-10 [S C] Incident response plan and vulnerability disclosure channel (`SECURITY.md`) in place.
- [ ] G7-11 [C] Penetration test / independent security review completed.
- [ ] G7-12 [S C] (If AI is used) Prompt injection, tool permissions, and data leakage tested.
- [ ] G7-13 [S C] (If personal data is processed) Privacy review / DPIA completed.

## G8 — Release
- [ ] G8-01 [L S C] Release version and release notes documented.
- [ ] G8-02 [L S C] Acceptance criteria met.
- [ ] G8-03 [S C] Production configuration and secrets verified and checked.
- [ ] G8-04 [S C] Migrations reviewed and tested against realistic data.
- [ ] G8-05 [S C] Recent backup taken and recovery plan ready.
- [ ] G8-06 [S C] Rollback plan written (and tested where feasible).
- [ ] G8-07 [S C] Health checks, monitoring, and alerts active.
- [ ] G8-08 [S C] Runbooks for core scenarios ready; SLO published.
- [ ] G8-09 [S C] Support and escalation owner designated.
- [ ] G8-10 [S C] Post-deployment smoke tests defined.
- [ ] G8-11 [L S] Production release approval documented (owner).
- [ ] G8-12 [C] Dual approval documented (owner + independent reviewer).

## G8b — Commercial Handover & Post-Launch
- [ ] G8B-01 [L S C] `docs/handover-manifest.json` contains `user_guide_path` (pointing to an existing file), `repo_and_env_guide`, `license`, and `support_contact`.
- [ ] G8B-02 [L S C] End-user guide (`docs/USER_GUIDE.md`) explains usage and common troubleshooting steps.
- [ ] G8B-03 [L S C] `docs/handover-manifest.json` declares project IP ownership and third-party `license_inventory` (`SPDX`).
- [ ] G8B-04 [S C] `docs/COMMERCIAL_HANDOVER.md` defines Support SLA and explicit disclaimer (`"outside MES scope"`).
- [ ] G8B-05 [S C] `docs/handover-manifest.json` declares >= 3 post-launch `analytics.metrics` with `privacy_reviewed: true`.
- [ ] G8B-06 [S C] (Manual) Product pitch / release kit matches actually implemented capabilities with no unverified claims.
- [ ] G8B-07 [C] (Manual) Signed commercial and legal client acceptance record in `docs/COMMERCIAL_HANDOVER.md`.

## G9 — Operations
- [ ] G9-01 [S C] Health, errors, and performance monitored against SLOs.
- [ ] G9-02 [S C] Incidents documented with Postmortems for major events.
- [ ] G9-03 [S C] Backups tested periodically.
- [ ] G9-04 [S C] Security patches and dependencies managed regularly.
- [ ] G9-05 [S C] Secret and certificate rotation scheduled.
- [ ] G9-06 [C] Periodic DR drills and access reviews conducted.
- [ ] G9-07 [S C] Costs monitored within budget.
- [ ] G9-08 [S C] Every runtime error goes through `mes errors` into a fix task and PR draft before it is closed.

## G10 — Improvement
- [ ] G10-01 [S C] User feedback collected and analyzed.
- [ ] G10-02 [S C] Success metrics (Brief §4) measured and reviewed.
- [ ] G10-03 [S C] Tech debt register and risk register updated.
- [ ] G10-04 [S C] DORA/quality metrics reviewed to improve the process.
- [ ] G10-05 [S C] Next roadmap approved.
- [ ] G10-06 [C] Annual compliance and benchmark review completed.
