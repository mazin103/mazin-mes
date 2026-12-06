# MENA Regional Compliance & Localization Standard

> **Professional Notice:** This module provides **technical engineering guidance** and is not legal advice. Consult legal counsel and a privacy specialist before launching in regulated environments.

## 1. Regional Data Privacy and Protection
When `handles_personal_data: true` or when the system targets users in the Middle East and North Africa:
- **Kingdom of Saudi Arabia (PDPL — SDAIA) and Cybersecurity Controls (NCA ECC):**
  - Limit data collection to the minimum required for the declared purpose and document the lawful basis and explicit consent.
  - Verify cross-border data transfer restrictions and comply with local hosting policies where applicable.
  - Encrypt sensitive data in transit and at rest, and enable tamper-evident audit logs for administrative access.
- **Arab Republic of Egypt (Personal Data Protection Law No. 151 of 2020):**
  - Separate processing and marketing consents, and provide clear mechanisms for access, rectification, erasure, and security incident notification.
- **United Arab Emirates (Federal Decree-Law 45/2021) and Other MENA Jurisdictions:**
  - Document cross-border data flows (`docs/templates/PRIVACY_DPIA.md`), retention periods and automated deletion, and controls for sensitive data (financial, health, biometric, and minors).

## 2. Invoicing, Government, and Commercial Requirements (Where Applicable)
- Support **sequential audit logs** with standardized timestamps (`UTC` internally + display in the user's local timezone such as `Asia/Riyadh`, `Africa/Cairo`, `Asia/Dubai`).
- Enforce accuracy in financial calculations (use integer minor units such as halalas/piastres or `Decimal` — `float` is prohibited for money), and document e-invoicing requirements (such as **ZATCA** in Saudi Arabia or Egypt's e-Invoicing system) when handling payments or invoices.

## 3. Arabic UX and Multilingual Support (RTL / BiDi / Accessibility)
- **Full RTL Support:** Set `dir="rtl"` and `lang="ar"` dynamically in HTML and use CSS logical properties (`margin-inline-start`, `padding-inline-end`) instead of fixed `left/right`.
- **Bidirectional Text (BiDi):** Isolate code snippets, numbers, IDs, and phone numbers (`dir="ltr"` or `<bdi>`) inside Arabic text to prevent ordering reversal.
- **Numbers and Calendars:** Store dates in ISO-8601 (`UTC`) format in the database and APIs, and provide display formatting based on user preference (Gregorian / Hijri as needed) with explicit currency codes (`SAR`, `EGP`, `AED`, `USD`).
- **Typography and Accessibility:** Ensure `WCAG 2.2 AA` color contrast and legible font sizes for Arabic letters and diacritics without line overlap (`line-height >= 1.5`).

## 4. Pre-Gate Verification (G7/G8)
Complete the dedicated checklist in [`docs/templates/MENA_COMPLIANCE_CHECKLIST.md`](../docs/templates/MENA_COMPLIANCE_CHECKLIST.md) and link evidence to the security and privacy controls.
