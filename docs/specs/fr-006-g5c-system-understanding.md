# Feature Specification — G5c System Understanding & Structure Map

> Status: Verified · ID: FR-006 · Priority: Must

## 1. Requirements
- **FR-006 (Must):** Enforce `docs/STRUCTURE_MAP.md` coverage of every primary source file, public Python docstrings, `docs/SYSTEM_GUIDE.md` (stack rationale, runtime flow, single-command quick run), and `docs/GLOSSARY.md`.

## 2. Acceptance Criteria (EARS)
- **AC-1:** WHEN any primary source file is omitted from `docs/STRUCTURE_MAP.md` or any public Python symbol lacks a docstring THE SYSTEM SHALL fail validation at `G5c`.

## 3. Verification
- `tests/test_v36_gates.py#test_g5c_structure_map_docstrings_and_guide`
