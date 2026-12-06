# وثيقة متطلبات البرمجيات (SRS) — Mazin Engineering Standard (MES) v3.6.0

> الحالة: معتمد للتنفيذ · المالك: Mazin · الإصدار: 3.6.0 · آخر مراجعة: 2026-12-06

## 1. المتطلبات الوظيفية (`G0`–`G8b` Expansion Plan)
| ID | المتطلب | الأولوية | المبرر/المصدر | معيار القبول (EARS) | UC | حالة التحقق |
|---|---|---|---|---|---|---|
| FR-001 | بوابة `G0` للاكتشاف والجدوى ونموذج العمل والتخطيط | Must | Phase 6.2 Expansion | WHEN `current_gate >= G0` THE SYSTEM SHALL validate `docs/DISCOVERY.md` & `docs/business-model.json` | UC-001 | متحقق |
| FR-002 | بوابة `G3b` لعقود التكامل والترقيم وحدود الوحدات | Must | Phase 6.2 Expansion | WHEN `current_gate >= G3b` THE SYSTEM SHALL validate `docs/contracts-index.json` & boundaries | UC-002 | متحقق |
| FR-003 | بوابة `G4-UX` لبحث المستخدمين وIA وعتبة `SUS >= 68` | Must | Phase 6.2 Expansion | WHEN `current_gate >= G4-UX` and UI active THE SYSTEM SHALL validate `UX_RESEARCH.md` & `ux-metrics.json` | UC-003 | متحقق |
| FR-004 | بوابة `G4-UI` لـ `design-tokens.json` وحساب تباين WCAG وميزانيات UI | Must | Phase 6.2 Expansion | WHEN `current_gate >= G4-UI` and UI active THE SYSTEM SHALL compute WCAG contrast & enforce budgets | UC-004 | متحقق |
| FR-005 | بوابة `G5b` الشرطية لطبقات Backend / Frontend / Database | Must | Phase 6.2 Expansion | WHEN `current_gate >= G5b` THE SYSTEM SHALL validate `openapi.json`, `frontend-budget.json`, and `migrations/` | UC-005 | متحقق |
| FR-006 | بوابة `G5c` لفهم النظام: خريطة الهيكل وdocstrings ودليل التشغيل والقاموس | Must | Phase 6.2 Expansion | WHEN `current_gate >= G5c` THE SYSTEM SHALL verify every source file is mapped and public symbols documented | UC-006 | متحقق |
| FR-007 | بوابة `G8b` للتسليم التجاري والملكية وقياس ما بعد الإطلاق | Must | Phase 6.2 Expansion | WHEN `current_gate >= G8b` THE SYSTEM SHALL validate `handover-manifest.json`, `USER_GUIDE.md`, and legal disclaimer | UC-007 | متحقق |
