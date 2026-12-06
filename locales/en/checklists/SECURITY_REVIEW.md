# Security Review Checklist (Based on ASVS 5.0 & OWASP Top 10:2025)

## Identity & Access
- [ ] SEC-01 Assets and sensitive data identified with documented classification.
- [ ] SEC-02 Authentication matches risk level (MFA/Passkeys for sensitive actions); credential stuffing and brute-force protection in place.
- [ ] SEC-03 Server-side authorization enforced on every resource and operation; tested against IDOR and privilege escalation.
- [ ] SEC-04 Sessions: secure cookies, rotation, expiration, and revocation.
- [ ] SEC-05 Passwords hashed with Argon2id (or approved equivalent) and checked against breach lists.

## Data & Cryptography
- [ ] SEC-06 TLS enforced for all sensitive connections; HSTS enabled.
- [ ] SEC-07 Sensitive data encrypted at rest; key management and rotation in place.
- [ ] SEC-08 No secrets in code, logs, container images, or prompts; automated scanning enabled.

## Inputs & Outputs
- [ ] SEC-09 Allowlist input validation; context-aware output encoding.
- [ ] SEC-10 Protection against injection (SQL/NoSQL/OS/LDAP/Template), XSS, CSRF, and SSRF.
- [ ] SEC-11 File uploads: true file type verification, size limits, secure storage, scanning, and no execution.
- [ ] SEC-12 Fail-secure error handling; no internal detail leakage (A10).

## APIs & Configuration
- [ ] SEC-13 Appropriate rate limiting and payload/cost caps.
- [ ] SEC-14 Tightly scoped CORS; security headers and CSP configured.
- [ ] SEC-15 No default settings, accounts, or ports; admin interfaces non-public (A02).

## Logging & Dependencies
- [ ] SEC-16 Tamper-protected audit logs for sensitive events without secrets; actionable alerts (A09).
- [ ] SEC-17 Dependencies audited and updated; SBOM generated; CI secured with least privilege (A03).
- [ ] SEC-18 Update and artifact integrity verified (signing/checksums) (A08).

## Operations
- [ ] SEC-19 Service and container privileges restricted; network segmentation enforced.
- [ ] SEC-20 Backups protected, isolated, and tested.
- [ ] SEC-21 Test data exposes no real personal data.
- [ ] SEC-22 Incident response plan and vulnerability disclosure channel in place.

> Passing this checklist and automated scans does not prove the system is free of vulnerabilities.
