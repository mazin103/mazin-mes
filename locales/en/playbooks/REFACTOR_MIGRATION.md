# Playbook — Refactoring / Migration / Major Upgrade

**Rule:** Same behavior + better structure = refactoring. Any behavior change = a separate feature/fix.

## Before
1. **Measured motivation** (maintainability/performance/security/end-of-life support). "Cleaner" alone is not sufficient justification for a large effort.
2. **Characterization tests** that lock down current behavior (especially in uncovered areas).
3. **Impact analysis**: Who depends on what? Public contracts? Data? Performance?
4. **ADR** + **phased plan** + **rollback plan** + measurable success criterion.

## During
- **Small mergeable steps** (Strangler Fig / Parallel Run / Branch by Abstraction).
- Do not mix a migration with new features.
- Parallel run or Shadow Traffic for critical paths when feasible.
- Data migration: **expand → migrate → contract**; verify parity (counts, checksums, samples).

## After
- Before/after comparison (performance, errors, size, complexity).
- Remove legacy code, feature flags, and temporary bridges (never leave "temporary" workarounds forever).
- Update documentation and ADR (Status: Implemented).

## Production
Backup, announced maintenance window when needed, explicit approval, intensive monitoring, and pre-defined abort criteria.
Template: `docs/templates/MIGRATION_PLAN.md`.
