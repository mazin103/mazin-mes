# Security & Threat Model

| Field | Value |
|---|---|
| Project / Version / Owner / Last Reviewed | TODO |
| Target ASVS Level | L1 / L2 / L3 |

## 1. Assets to Protect
| Asset | Sensitivity | Compromise Impact (C/I/A) |
|---|---|---|
## 2. Threat Actors, Motives & Capabilities
> Malicious user, over-privileged insider, external attacker, compromised vendor, compromised developer/agent, etc.
## 3. Trust Boundaries & Data Flows
```mermaid
flowchart LR
  U[User] -->|HTTPS| W[Web/API]
  W --> D[(Database)]
```
## 4. Attack Surfaces
## 5. STRIDE Analysis
| Component / Flow | S | T | R | I | D | E | Specific Threat | Likelihood | Impact | Mitigation | Residual Risk |
|---|---|---|---|---|---|---|---|---|---|---|---|
## 6. Abuse Cases
## 7. Authentication & Authorization
## 8. Secrets & Cryptography
## 9. Logging, Auditing & Alerting
## 10. Dependencies & Supply Chain
## 11. Privacy, Retention & Deletion
## 12. AI Components (if present)
> Injection, leakage, tool permissions, poisoning, cost (see `standard/08`).
## 13. Incident Response Plan
## 14. Scan & Remediation Results
| Scan | Tool / Method | Date | Findings | Status |
|---|---|---|---|---|
> Automated scanning alone does not prove a system is free of vulnerabilities.
