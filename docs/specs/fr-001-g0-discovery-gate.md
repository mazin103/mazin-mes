# Feature Specification — G0 Discovery & Commercial Feasibility Gate

> Status: Verified · ID: FR-001 · Priority: Must

## 1. Requirements
- **FR-001 (Must):** Add pre-brief discovery, competitor analysis, delivery estimation, domain-control mapping, and `business-model.json` validation at `G0`, separate from explicit initial state `none`.

## 2. Acceptance Criteria (EARS)
- **AC-1:** WHEN `current_gate` is `none` THE SYSTEM SHALL pass fresh projects without forcing `G0`.
- **AC-2:** WHEN `current_gate >= G0` THE SYSTEM SHALL verify `docs/DISCOVERY.md`, competitors table, roadmap rows, domain-control disclaimer, and `docs/business-model.json`.

## 3. Verification
- `tests/test_v36_gates.py#test_g0_discovery_gate_negative_and_positive`
