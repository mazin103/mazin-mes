# 10 — Data and Privacy

## Data Design
- Document: ERD, entities, relationships, constraints (`PK`/`FK`/`UNIQUE`/`CHECK`), indexes justified by actual queries, transactions and isolation levels, and concurrency.
- **Migrations**: reviewed, idempotent/re-runnable or reversible, compatible with zero-downtime deployment (expand → migrate → contract).
- Backups: **RPO/RTO** declared, 3-2-1 rule, encrypted, **periodic actual restore tests**.
- Retention and deletion: policy per data type; deletion covers backups and logs within the declared retention window.
- No production migration or deletion without **explicit approval + recent backup + rollback plan**.

## Data Classification
| Class | Examples | Minimum Protection |
|---|---|---|
| Public | Published content | Integrity |
| Internal | Operational docs | Restricted access |
| Personal | Name, email, phone, IP address | Minimization + encryption in transit/at rest + access log |
| Sensitive/Special | Health, financial, official ID, children's data, beliefs, biometrics | Strong encryption, least-privilege access, audit, DPIA |
| Secrets | Keys, tokens | Secrets manager, no logging, rotation |

## Privacy by Design Principles
Data minimization, purpose limitation, storage limitation, accuracy, transparency, security, accountability. Collect **only what you need** and delete what you do not need.
Data subject rights tooling: access, rectification, export, erasure, consent withdrawal, objection (per applicable law).

## Legal Frameworks — Verify by User and Organization Jurisdiction
| Framework | Notes (as verified on 2026-12-05) |
|---|---|
| **Egypt — Personal Data Protection Law 151/2020** | Executive Regulations issued via Ministerial Decision 816/2025 (1 November 2025) and published publicly on 25 December 2025, with a one-year compliance grace period. Authority: **Personal Data Protection Center (PDPC)**. Includes: appointing a registered Data Protection Officer (DPO), **72-hour breach notification**, licenses for controllers/processors, and permits for cross-border data transfers and direct electronic marketing. **Exact enforcement start date is unresolved in the source (November 2026 or end of 2026) — verify directly with the PDPC.** |
| **EU/UK GDPR** | Lawful basis, data subject rights, DPIA, 72-hour notification, international transfers (SCCs/Adequacy) |
| **Regional Practices** | Saudi Arabia (PDPL), UAE, and other laws carry residency/transfer requirements — review what applies |
| **Sectoral** | Health (HIPAA, etc.), payments (PCI DSS), children (COPPA, etc.) |
> This module is not legal advice. For Critical projects, involve a legal/compliance specialist.

## Data Protection Impact Assessment (DPIA)
Required for large-scale processing of sensitive data, systematic monitoring, impactful automated decisions, or novel technologies. Template: `docs/templates/PRIVACY_DPIA.md`.

## Cross-Border Transfers and Processors
Record every **processor/vendor** (cloud, analytics, payments, AI), processing location, agreement, and safeguards. Do not send data to an external party without approval per the permissions matrix.

## Breach Response
Plan: detect → contain → assess → notify the authority and affected individuals within legal deadlines → remediate → lessons learned. Integrated into `12-OPERATIONS-INCIDENTS.md`.

## Test Data
Synthetic or strongly anonymized. If production data is strictly required: approved masking/obfuscation, restricted access, and deletion after use.
