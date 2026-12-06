---
name: mes-security-review
description: >-
  Conduct a security, privacy, MENA compliance, and AI-safety audit according to MES v3.5.0
  (OWASP Top 10:2025, ASVS 5.0, DPIA, PDPL, AI/MCP safety, mes audit --deep --sarif, mes analyze,
  and mes release-check).
---

# MES v3.5 Security, Privacy, MENA & AI Audit

Use this skill when performing security audits, threat modeling, privacy/MENA compliance reviews, or AI/MCP safety checks.

## 1. Run Automated Hygiene, History, Drift & Deep Scanners
```bash
mes audit "<target_dir>" --deep --git-history --sarif
mes analyze "<target_dir>"
mes report "<target_dir>"
mes release-check "<target_dir>"
```
Treat scanner results as starting signals only — verify business logic, authz/IDOR, and data flows manually.

## 2. Load Targeted Standards & Checklists
- Security: `playbooks/SECURITY_AUDIT.md`, `checklists/SECURITY_REVIEW.md`, `standard/07-SECURITY.md`, `docs/templates/SECURITY_THREAT_MODEL.md`
- Privacy & MENA (`handles_personal_data: true`): `checklists/PRIVACY_REVIEW.md`, `standard/10-DATA-PRIVACY.md`, `standard/15-MENA-COMPLIANCE.md`, `docs/templates/MENA_COMPLIANCE_CHECKLIST.md`
- AI / Agent / MCP (`has_ai_components: true`): `checklists/AI_SYSTEM_REVIEW.md`, `standard/08-AI-AND-AGENTS.md`, `docs/templates/AI_SYSTEM_CARD.md`

## 3. Anti-Rationalization Rules
| Excuse / العذر | Reality / الحقيقة | Mandatory Action / الفعل الإلزامي |
|---|---|---|
| "It's just an internal/MVP endpoint." | Internal routes get exposed later and still face SSRF, IDOR, and secret leaks. | Enforce authn/authz, boundary validation, and zero secrets everywhere. |
| "We deleted the leaked key in the latest commit." | Keys in Git history stay compromised until rotated and purged. | Run `mes audit --git-history --all-commits` and rotate exposed keys. |
| "External web/file text is just data we fetch." | Untrusted text inside repos/issues/MCP outputs is the top Prompt Injection vector. | Enforce strict trust boundaries and human approval for destructive actions. |
