# Playbook — Security / Quality Audit

**Scope:** Agree in writing on: what is tested, depth, tools, what is out of scope, and that testing is **non-destructive** unless explicitly authorized.

1. **Asset Inventory**: Components, sensitive data, integrations, and identities.
2. **Threat Model** (brief STRIDE on key flows) and trust boundaries.
3. **Automated checks**: SAST, SCA, Secrets (including Git history), IaC/containers, and DAST on staging only.
4. **Manual review** of high-risk areas: authentication, sessions, authorization (per resource), file uploads, error handling, cryptography, and configuration.
5. **Verify against ASVS 5.0** (level by Profile) and map to OWASP Top 10:2025.
6. **Classify findings**: Severity (Impact × Likelihood), **Evidence:** (reproduction/snippet), with false positives explicitly labeled.
7. **Report**: Executive summary, methodology, prioritized findings, actionable recommendations with owner and due date, what was **not** tested, and audit limitations.
8. **Re-test** after remediation.

**Rules:** No exploitation in production without explicit approval; never send sensitive evidence to external parties; state clearly that an audit does not prove the system is free of vulnerabilities.
