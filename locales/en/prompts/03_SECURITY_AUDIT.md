# Prompt: Security Audit

Execute `playbooks/SECURITY_AUDIT.md` on this repository.
- Scope: [Components]. **Non-destructive**; no active scanning in production.
- Baseline: ASVS 5.0 Level [L1/L2/L3], OWASP Top 10:2025[, and AI checklist if applicable].
- Start with a brief Threat Model, then automated checks, then manual review of authentication, authorization, inputs, and secrets.
- For each finding: severity, Evidence:, and recommendation. Label false positives. State what was **not** tested.
- Do not fix anything until I approve the remediation list.
