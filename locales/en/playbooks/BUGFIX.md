# Playbook — Bug Fix

**Proportionality:** No SRS or ADR is required for a small fix. However, **root cause and a regression test are mandatory**.

1. **Reproduce**: Exact steps, environment, data, and version. If impossible → gather logs/metrics and never guess.
2. **Classify severity** (S1–S4, `standard/09`). S1/security → immediate escalation (may require a Postmortem/notification).
3. **Write a failing test** that captures the defect.
4. **Identify the root cause** (not the symptom). Ask: Where else does something similar exist? (Similar spots in the codebase).
5. **Fix with the smallest safe change**. Do not mix in refactoring.
6. **Verify**: The new test passes, existing tests do not break, and perform manual verification if needed.
7. **Document**: Commit message `fix(scope): ...` noting the root cause, plus CHANGELOG for user-visible fixes.
8. **Prevent recurrence**: Add a test, check, input validation, or alert to prevent regression.
9. For production incidents: see `standard/12` — mitigate first, then fix.

**Do not:** Hide the symptom with a silent `try/catch`, disable a test, or "fix" without reproducing.
