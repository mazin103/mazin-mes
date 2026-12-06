# Feature Specification — G4-UI Design Tokens & Arabic A11y

> Status: Verified · ID: FR-004 · Priority: Must

## 1. Requirements
- **FR-004 (Must):** Compute exact WCAG 2.2 luminance contrast ratio (`>= 4.5:1` / `>= 3.0:1`), font/touch minimums (`16px`/`24px`), Core Web Vitals budgets, and Arabic BiDi/CLDR specs.

## 2. Acceptance Criteria (EARS)
- **AC-1:** WHEN `has_ui != false` and `current_gate >= G4-UI` THE SYSTEM SHALL compute contrast ratios from `docs/design-tokens.json` using pure Python `stdlib`.

## 3. Verification
- `tests/test_v36_gates.py#test_g4_ui_design_tokens_wcag_contrast`
