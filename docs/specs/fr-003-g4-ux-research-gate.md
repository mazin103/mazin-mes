# Feature Specification — G4-UX User Research, IA & SUS Threshold

> Status: Verified · ID: FR-003 · Priority: Must

## 1. Requirements
- **FR-003 (Must):** Validate user research (`>= 3` Top Tasks, IA tree) and `ux-metrics.json` (`SUS >= 68`, `completion >= 80%`, participants by Profile), keeping Nielsen/moderated checks manual.

## 2. Acceptance Criteria (EARS)
- **AC-1:** WHEN `has_ui != false` and `current_gate >= G4-UX` THE SYSTEM SHALL reject `sus_score < 68`.

## 3. Verification
- `tests/test_v36_gates.py#test_g4_ux_research_and_sus_threshold`
