# Feature Specification — G8b Commercial Handover & Post-Launch Analytics

> Status: Verified · ID: FR-007 · Priority: Must

## 1. Requirements
- **FR-007 (Must):** Validate `docs/handover-manifest.json` (`user_guide_path`, SPDX `license_inventory`, `>= 3` analytics metrics), `docs/USER_GUIDE.md`, and legal disclaimer in `docs/COMMERCIAL_HANDOVER.md`.

## 2. Acceptance Criteria (EARS)
- **AC-1:** WHEN `current_gate >= G8b` THE SYSTEM SHALL fail if `user_guide_path` is missing or the legal compliance disclaimer is omitted.

## 3. Verification
- `tests/test_v36_gates.py#test_g8b_commercial_handover_and_analytics`
