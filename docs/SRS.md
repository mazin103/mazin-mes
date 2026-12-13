# وثيقة متطلبات البرمجيات (SRS) — Mazin Engineering Standard (MES) v3.7.0

> الحالة: معتمد للتنفيذ · المالك: Mazin · الإصدار: 3.7.0 · آخر مراجعة: 2026-12-13

## 1. المتطلبات الوظيفية (`G0`–`G8b` Expansion Plan + v3.7 Guardrails)
| ID | المتطلب | الأولوية | المبرر/المصدر | معيار القبول (EARS) | UC | حالة التحقق |
|---|---|---|---|---|---|---|
| FR-001 | بوابة `G0` للاكتشاف والجدوى ونموذج العمل والتخطيط | Must | Phase 6.2 Expansion | WHEN `current_gate >= G0` THE SYSTEM SHALL validate `docs/DISCOVERY.md` & `docs/business-model.json` | UC-001 | متحقق |
| FR-002 | بوابة `G3b` لعقود التكامل والترقيم وحدود الوحدات | Must | Phase 6.2 Expansion | WHEN `current_gate >= G3b` THE SYSTEM SHALL validate `docs/contracts-index.json` & boundaries | UC-002 | متحقق |
| FR-003 | بوابة `G4-UX` لبحث المستخدمين وIA وعتبة `SUS >= 68` | Must | Phase 6.2 Expansion | WHEN `current_gate >= G4-UX` and UI active THE SYSTEM SHALL validate `UX_RESEARCH.md` & `ux-metrics.json` | UC-003 | متحقق |
| FR-004 | بوابة `G4-UI` لـ `design-tokens.json` وحساب تباين WCAG وميزانيات UI | Must | Phase 6.2 Expansion | WHEN `current_gate >= G4-UI` and UI active THE SYSTEM SHALL compute WCAG contrast & enforce budgets | UC-004 | متحقق |
| FR-005 | بوابة `G5b` الشرطية لطبقات Backend / Frontend / Database | Must | Phase 6.2 Expansion | WHEN `current_gate >= G5b` THE SYSTEM SHALL validate `openapi.json`, `frontend-budget.json`, and `migrations/` | UC-005 | متحقق |
| FR-006 | بوابة `G5c` لفهم النظام: خريطة الهيكل وdocstrings ودليل التشغيل والقاموس | Must | Phase 6.2 Expansion | WHEN `current_gate >= G5c` THE SYSTEM SHALL verify every source file is mapped and public symbols documented | UC-006 | متحقق |
| FR-007 | بوابة `G8b` للتسليم التجاري والملكية وقياس ما بعد الإطلاق | Must | Phase 6.2 Expansion | WHEN `current_gate >= G8b` THE SYSTEM SHALL validate `handover-manifest.json`, `USER_GUIDE.md`, and legal disclaimer | UC-007 | متحقق |
| FR-008 | قرارات المعمارية الأربعة تُعلن قبل الكود (`docs/ARCHITECTURE_DECISIONS.json`) ويُتحقق منها في `G3` | Must | v3.7 Guardrails (نقطة ١: architecture before code) | WHEN `current_gate >= G3` THE SYSTEM SHALL validate framework/database/auth/deployment decisions with rationale and approver | UC-008 | متحقق |
| FR-009 | تصميم الواجهة قبل الشاشات: `design-tokens.json` بسلم مسافات وradius وحالات الأزرار | Must | v3.7 Guardrails (نقطة ٢: design spec up front) | WHEN `current_gate >= G4-UI` and UI active THE SYSTEM SHALL validate spacing scale, radius and button states | UC-009 | متحقق |
| FR-010 | مصادر الوثائق الحالية لكل اعتمادية في `docs/doc-sources.json` بدل ذاكرة النموذج | Must | v3.7 Guardrails (نقطة ٣: current docs via MCP) | WHEN `has_ai_components` and `current_gate >= G5` THE SYSTEM SHALL require a current doc source per runtime dependency | UC-010 | متحقق |
| FR-011 | ملفات مهام منظمة (Context/Task/Constraints/Output shape) تُفحص وتُبنى منها برومبت الوكيل | Must | v3.7 Guardrails (نقطة ٤: structured prompts) | WHEN a task brief exists THE SYSTEM SHALL reject it without the four sections, and `mes agent run --task` SHALL build the prompt from it | UC-011 | متحقق |
| FR-012 | القرارات التي تخص الإنسان تُسجَّل معلّقة وتمنع تقدّم البوابات حتى تُحسم | Must | v3.7 Guardrails (نقطة ٥: decisions go back to the human) | WHEN a blocking decision is pending THE SYSTEM SHALL refuse `gate advance` and name the decision | UC-012 | متحقق |
| FR-013 | موافقة بشرية مسجّلة للأفعال المدمِّرة والكتابة على المسارات المحمية | Must | v3.7 Guardrails (نقطة ٦: human in the loop) | WHEN an action is destructive or a protected path is written THE SYSTEM SHALL require an approval record created by a named person | UC-013 | متحقق |
| FR-014 | بوابة مراجعة واحدة (`mes review`) تجمع التحقق والأسرار والاختبارات ومراجعة الفرق بإيصال، ويشغّلها CI على كل PR | Must | v3.7 Guardrails (نقطة ٧: CI gate + agent review) | WHEN a review is requested THE SYSTEM SHALL record pass/fail with a hash-chained receipt and `release-check` SHALL require a current one | UC-014 | متحقق |
| FR-015 | أخطاء التشغيل تُطبَّع ببصمة ثابتة وتتحول إلى مهمة إصلاح ومسودة PR | Must | v3.7 Guardrails (نقطة ٨: error monitoring to proposed fix) | WHEN an error report is ingested THE SYSTEM SHALL dedupe it by fingerprint and `mes errors plan` SHALL produce a structured task plus PR draft | UC-015 | متحقق |
