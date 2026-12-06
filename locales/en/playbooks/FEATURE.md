# Playbook — New Feature

1. **Understand the value**: Who is the user? What is the problem? How do we measure success?
2. **Assess impact**: Which components, data, UI, security, privacy, or performance areas are affected? If it touches personal data or security → increase depth.
3. **Requirements**: New FR/NFR items with acceptance criteria (`Given/When/Then`); add them to the SRS and traceability matrix.
4. **Design**: Architectural change? → ADR. Data change? → Migration + rollback. UI? → UX states, RTL, and accessibility.
5. **Feature Flag** if gradual rollout is beneficial.
6. **Implement in small vertical slices** with tests accompanying each slice.
7. **Verify**: Acceptance criteria, regression, security (especially authorization), accessibility, and performance where needed.
8. **Document**: CHANGELOG, README/user docs, and Runbook/SLO if operations changed.
9. **Release** per G8, and **monitor** the metrics defined in Step 1.

**Deliverable:** PR linked to requirement IDs, verification Evidence:, and a rollback plan.
