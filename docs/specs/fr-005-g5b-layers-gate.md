# Feature Specification — G5b Conditional Layer Implementation

> Status: Verified · ID: FR-005 · Priority: Must

## 1. Requirements
- **FR-005 (Must):** Validate `docs/openapi.json`, `docs/frontend-budget.json`, and `migrations/` + `docs/DB_PERFORMANCE.md` conditionally based on `has_backend`/`has_frontend`/`has_database`.

## 2. Acceptance Criteria (EARS)
- **AC-1:** WHEN `current_gate >= G5b` and a layer flag is enabled THE SYSTEM SHALL validate its contract/budget/migrations JSON or folder.

## 3. Verification
- `tests/test_v36_gates.py#test_g5b_conditional_layers_be_fe_db`
