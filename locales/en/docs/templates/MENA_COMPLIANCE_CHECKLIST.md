# Regional Compliance Checklist (MENA Compliance Checklist)

> Status: Draft · Owner: TODO · Last Reviewed: TODO · Reference: `standard/15-MENA-COMPLIANCE.md`

## 1. Data Privacy & Applicable Regulations
- [ ] Identify target countries and applicable laws (e.g., Saudi PDPL, Egypt Law 151/2020, UAE Law 45/2021).
- [ ] Document hosting location and cross-border data transfers in `docs/PRIVACY_DPIA.md`.
- [ ] Provide user rights mechanisms (export, rectification, deletion) and consent records.

## 2. Cybersecurity & Financial Operations
- [ ] Encrypt sensitive data in transit and at rest (TLS + secure key management).
- [ ] Maintain tamper-evident / immutable audit logs for sensitive events and admin privileges.
- [ ] Never use `float` for financial calculations and verify local e-invoicing/tax requirements (e.g., ZATCA) when applicable.

## 3. Arabic, Directionality & Localization (RTL / BiDi / Localization)
- [ ] Test all screens in both `RTL` and `LTR` using logical CSS properties.
- [ ] Isolate numeric values and codes with `<bdi>` or `dir="ltr"` inside Arabic sentences.
- [ ] Store dates in `UTC` ISO-8601 and format timezones and currencies accurately.
