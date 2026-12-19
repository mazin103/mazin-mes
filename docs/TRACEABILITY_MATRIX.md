# مصفوفة تتبع المتطلبات — Mazin Engineering Standard (MES)

| Requirement ID | الوصف المختصر | الأولوية | Design/Component | Test ID | Release | الحالة |
|---|---|---|---|---|---|---|
| FR-001 | بوابة `G0` للاكتشاف والجدوى ونموذج العمل | Must | `scripts/mes_validate.py` (`G0`), `docs/specs/fr-001-g0-discovery-gate.md` | `test_g0_discovery_gate_negative_and_positive` | v3.6.0 | متحقق |
| FR-002 | بوابة `G3b` لعقود التكامل وحدود الوحدات | Must | `scripts/mes_validate.py` (`G3b`), `docs/specs/fr-002-g3b-contracts-gate.md` | `test_g3b_contracts_gate_negative_and_positive` | v3.6.0 | متحقق |
| FR-003 | بوابة `G4-UX` للبحث وIA وعتبة `SUS >= 68` | Must | `scripts/mes_validate.py` (`G4-UX`), `docs/specs/fr-003-g4-ux-research-gate.md` | `test_g4_ux_research_and_sus_threshold` | v3.6.0 | متحقق |
| FR-004 | بوابة `G4-UI` لرموز التصميم وحساب تباين WCAG | Must | `scripts/mes_validate.py` (`G4-UI`), `docs/specs/fr-004-g4-ui-tokens-gate.md` | `test_g4_ui_design_tokens_wcag_contrast` | v3.6.0 | متحقق |
| FR-005 | بوابة `G5b` الشرطية لـ BE / FE / DB | Must | `scripts/mes_validate.py` (`G5b`), `docs/specs/fr-005-g5b-layers-gate.md` | `test_g5b_conditional_layers_be_fe_db` | v3.6.0 | متحقق |
| FR-006 | بوابة `G5c` لخريطة الهيكل وdocstrings ودليل التشغيل | Must | `scripts/mes_validate.py` (`G5c`), `docs/specs/fr-006-g5c-system-understanding.md` | `test_g5c_structure_map_docstrings_and_guide` | v3.6.0 | متحقق |
| FR-007 | بوابة `G8b` للتسليم التجاري والقياس بعد الإطلاق | Must | `scripts/mes_validate.py` (`G8b`), `docs/specs/fr-007-g8b-commercial-handover.md` | `test_g8b_commercial_handover_and_analytics` | v3.6.0 | متحقق |
| FR-008 | قرارات المعمارية قبل الكود (`ARCHITECTURE_DECISIONS.json`) | Must | `mes_cli/blueprint.py`, `scripts/mes_validate.py` (`check_arch_decisions`), `docs/templates/architecture-decisions.json` | `test_architecture_decisions_before_code` | v3.7.0 | متحقق |
| FR-009 | تصميم الواجهة قبل الشاشات (مسافات/radius/حالات الأزرار) | Must | `mes_cli/blueprint.py`, `scripts/mes_validate.py` (`check_design_tokens_scale`), `docs/templates/design-tokens.json` | `test_design_tokens_spacing_and_button_states` | v3.7.0 | متحقق |
| FR-010 | مصادر الوثائق الحالية لكل اعتمادية | Must | `mes_cli/blueprint.py`, `scripts/mes_validate.py` (`check_doc_sources`), `docs/doc-sources.json` | `test_doc_sources_coverage_and_staleness` | v3.7.0 | متحقق |
| FR-011 | ملفات مهام منظمة وبرومبت الوكيل | Must | `mes_cli/tasks.py`, `docs/templates/TASK_BRIEF.md` | `test_structured_task_brief_sections` | v3.7.0 | متحقق |
| FR-012 | القرارات المعلّقة تمنع تقدّم البوابات | Must | `mes_cli/guardrails.py`, `mes_cli/spec_ops.py` (`gate_advance`) | `test_pending_decision_blocks_gate_advance` | v3.7.0 | متحقق |
| FR-013 | موافقة بشرية للأفعال المدمِّرة والمسارات المحمية | Must | `mes_cli/guardrails.py`, `mes_cli/agent.py` (guard on writes), `docs/GUARDRAILS.md` | `test_guard_blocks_destructive_and_protected_actions` | v3.7.0 | متحقق |
| FR-014 | بوابة `mes review` وإيصالها وربطها بالإصدار | Must | `mes_cli/review.py`, `.github/workflows/mes-review.yml`, `mes_cli/cli.py` (`release-check`) | `test_review_gate_passes_and_records_receipt` | v3.7.0 | متحقق |
| FR-015 | توجيه أخطاء التشغيل إلى إصلاح مقترح | Must | `mes_cli/errors_ops.py`, `docs/templates/ERROR_MONITORING.md` | `test_error_ingest_dedupe_and_fix_plan` | v3.7.0 | متحقق |
