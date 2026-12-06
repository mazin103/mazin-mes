# 07 — Security

## Framework
- **Threat Model** precedes controls; controls are chosen to mitigate specific threats.
- **Verification Baseline**: OWASP **ASVS 5.0** (L1/L2/L3 based on Profile) — see `01-PROFILES.md`.
- **Awareness List**: OWASP **Top 10:2025** (see mapping below).
- **Secure Development Process**: NIST **SSDF** (SP 800-218 v1.1 is the current final release; Rev.1/v1.2 is an initial public draft — verify at start).
- **Supply Chain**: SLSA + SBOM + signing. **Governance**: NIST CSF 2.0 / ISO/IEC 27001:2022 where required by regulation.

## OWASP Top 10:2025 → MES Controls Mapping
| Category | Core Controls |
|---|---|
| A01 Broken Access Control | Server-side authorization for every resource/action, default deny, IDOR prevention, automated authorization tests, SSRF falls under this category |
| A02 Security Misconfiguration | Secure-by-default settings, hardening, removing default accounts/ports/features, reviewed IaC, security headers |
| A03 Software Supply Chain Failures | lockfile, SCA, SBOM, version pinning, provenance/signature verification, CI/CD hardening, new dependency review |
| A04 Cryptographic Failures | Modern TLS, encryption at rest for sensitive data, standard libraries (no custom crypto), key management/rotation, Argon2id password hashing |
| A05 Injection | Parameterized queries, output encoding, input validation, avoid command execution from input, CSP |
| A06 Insecure Design | Threat Modeling, secure patterns, trust boundaries, abuse cases |
| A07 Authentication Failures | MFA/Passkeys based on risk, credential stuffing protection, session policies, session rotation, rate/attempt limits |
| A08 Software or Data Integrity Failures | Signing releases and updates, preventing unsafe deserialization, component and data integrity verification |
| A09 Security Logging & Alerting Failures | Audit logs for security events, actionable alerts, log protection, no secrets in logs |
| A10 Mishandling of Exceptional Conditions | Comprehensive error handling, fail-secure not fail-open, no detail leakage, testing anomalies and failure modes |
> This mapping is advisory; detailed verification uses ASVS requirements.

## Identity and Sessions
- Prefer **Passkeys/WebAuthn** and **MFA**; no SMS as a sole factor for sensitive accounts.
- Passwords: allow long lengths (≥ 64), all characters, and pasting; check against breached-password lists; no arbitrary composition rules or unmotivated periodic rotation.
  ASVS 5.0 L1 minimum is 8 characters, **15+ recommended**; enforce higher for high-risk accounts.
- Sessions: cookies with `HttpOnly; Secure; SameSite`, rotation on login, absolute and idle expiration, revocation on logout/password change.
- OAuth 2.1/OIDC: always use **PKCE**, validate `iss`, `aud`, and `nonce`, never store tokens in localStorage for sensitive apps, narrow scopes.

## Secrets and Cryptography
Secrets manager (no `.env` in production), rotation, short-lived credentials (OIDC/Workload Identity instead of static keys), secret scanning on commits (pre-commit + CI),
immediate rotation plan on leakage. A **post-quantum cryptography** migration plan is considered for long-lived data (ASVS 5 L3).

## Inputs and Outputs
Allowlist validation at boundaries, context-aware encoding (HTML/JS/URL/SQL), size limits; file uploads: real type check (magic bytes) + size limit + storage outside web root + renaming + scanning + non-executable.
SSRF: destination allowlist, block internal networks and cloud metadata endpoints.

## Web Headers and Policies
Strict CSP (nonce/hash), `Strict-Transport-Security`, `X-Content-Type-Options`, `Referrer-Policy`, `Permissions-Policy`, minimal-scope CORS, CSRF protection (`SameSite` + tokens when needed).

## Supply Chain and CI/CD
- Pin GitHub Actions/images by digest, minimal `permissions:`, prevent untrusted PR code from running with secrets.
- SBOM (CycloneDX/SPDX) for every distributed release, continuous vulnerability scanning, vulnerability handling policy (SLA by severity).
- Reproducible builds, artifact signing, and provenance generation (documented SLSA target for Critical).
- **EU Compliance**: for products with digital elements sold in the EU — **EU Cyber Resilience Act**: reporting obligations for actively exploited vulnerabilities and incidents apply from **September 11, 2026**, with remaining obligations later; see `14-REFERENCES.md`.

## Infrastructure and Operations Security
Least privilege for services and containers (non-root, read-only filesystem, drop capabilities), network segmentation, no public admin interfaces, regular base image updates, encrypted and isolated (immutable) backups.

## Audit Logs and Incident Response
Who did what, when, and from where (for sensitive operations), tamper-evident/append-only, defined retention period. Incident response plan (`12-OPERATIONS-INCIDENTS.md`).

## Security Testing
SAST + SCA + Secrets + (DAST/IAST as needed) + manual review of sensitive areas + penetration testing for Critical. ASVS 5 states that **black-box testing alone is insufficient**.
**Passing an automated scan ≠ security.** Every finding is triaged (true positive / false positive / accepted risk) with Evidence:.

## Vulnerability Policy (Example)
| Severity | Remediation/Mitigation SLA |
|---|---|
| Critical (actively exploited/RCE/auth bypass) | ≤ 24–72 hours |
| High | ≤ 7 days |
| Medium | ≤ 30 days |
| Low | Next cycle |
SLAs are adjusted per Profile and contractual commitments. Create `SECURITY.md` for a responsible disclosure channel.
