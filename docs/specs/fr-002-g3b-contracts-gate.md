# Feature Specification — G3b Extensibility & Integration Contracts

> Status: Verified · ID: FR-002 · Priority: Must

## 1. Requirements
- **FR-002 (Must):** Order `G3b` between `G3` and `G4` in `GATE_ORDER` and validate `docs/contracts-index.json` integration policies, `timeout_ms > 0`, `SemVer`, and `RFC9457`.

## 2. Acceptance Criteria (EARS)
- **AC-1:** WHEN `current_gate >= G3b` THE SYSTEM SHALL enforce `docs/contracts-index.json` validity without confusing `G3b` ordering with numeric comparisons.

## 3. Verification
- `tests/test_v36_gates.py#test_g3b_contracts_gate_negative_and_positive`
