# 14 — References and Verification Status

> **This is a starting point, not a final authority.** Standards and laws change. Verify the latest version at the start of every project and quarterly (see `GOVERNANCE.md`).
> Last reviewed date for this file: **2026-12-05**.

## A) References Verified via Search on 2026-12-05
| Reference | Verified Status | Source |
|---|---|---|
| OWASP Top 10:2025 | Published; categories A01–A10: Broken Access Control, Security Misconfiguration, Software Supply Chain Failures, Cryptographic Failures, Injection, Insecure Design, Authentication Failures, Software or Data Integrity Failures, Security Logging & Alerting Failures, Mishandling of Exceptional Conditions | top10.owasp.org/2025 |
| OWASP ASVS 5.0 | Released 2025 (first major release in 6 years); 3 levels; Level 1 more accessible; minimum password length 8 (15+ recommended); L3 includes a post-quantum migration plan; no AI controls (left to the AISVS project) | softwaremill.com/whats-new-in-asvs-5-0, asvs.dev |
| OWASP Top 10 for Agentic Applications (2026) | Published in December 2025 as the first agentic risk list | genai.owasp.org |
| NIST SSDF | SP 800-218 v1.1 (February 2022) is final; **Rev.1 / v1.2 initial public draft released 17 December 2025 and not yet finalized** per NIST page | csrc.nist.gov/projects/ssdf |
| EU AI Act (Digital Omnibus) | May 2026 political agreement: Annex III → **2 December 2027**; Annex I → **2 August 2028**; new ban on "nudifiers"/CSAM (transitional until 2 December 2026). **Verify publication of the final text in the Official Journal** | gibsondunn.com/eu-ai-act-omnibus-agreement, orrick.com |
| EU Cyber Resilience Act | Reporting obligations for actively exploited vulnerabilities and incidents apply from **11 September 2026** | CSA, CMS, and Skadden reports (September 2026) |
| Egypt PDPL 151/2020 | Executive Regulations: Ministerial Decision 816/2025 (1 November 2025), published 25 December 2025, 1-year grace period; PDPC; registered DPO; 72-hour breach notification; licenses and cross-border transfer permits. **Exact enforcement date unresolved** | cms.law (Egypt PDPL executive regulations) |
| Model Context Protocol | Latest specification **2026-07-28**: stateless, MRTR, routing headers, `iss` validation (RFC 9207), deprecating DCR in favor of CIMD, deprecating legacy SSE | blog.modelcontextprotocol.io/posts/2026-07-28 |

## B) Stable General-Knowledge References — **Verify Upon Use**
| Reference | Note |
|---|---|
| WCAG 2.2 | W3C Recommendation (2023); MES target is AA. Check WCAG 3.0 status (draft as of last knowledge) |
| OWASP Top 10 for LLM Applications (2025) | Verify the latest version |
| NIST AI RMF 1.0 · ISO/IEC 42001 | AI risk management / AI management system |
| NIST CSF 2.0 · ISO/IEC 27001:2022 | Information security framework / management system |
| SLSA (v1.x) · CycloneDX · SPDX | Supply chain security and SBOM |
| OpenTelemetry | Open observability standard |
| Semantic Versioning 2.0.0 · Conventional Commits 1.0.0 · Keep a Changelog 1.1.0 | Naming, versioning, and changelog |
| C4 Model · Diátaxis · MoSCoW | Documentation, architecture, and prioritization |
| RFC 9457 (Problem Details for HTTP APIs) | API error format |
| RFC 9207 (OAuth Issuer Identification) · OAuth 2.1 / PKCE | Secure authorization |
| DORA metrics · Google SRE Book/Workbook | Delivery and reliability measurement |
| GDPR · PCI DSS · HIPAA | By scope |

## C) How to Update This File
1. Look up the current official version/status.
2. Move the item from (B) to (A) with date, verification notes, and source, or update what changed.
3. Update `CHANGELOG.md` and bump PATCH.
