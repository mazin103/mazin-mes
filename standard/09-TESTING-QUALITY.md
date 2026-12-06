# 09 — الاختبار وضمان الجودة

## الاستراتيجية
| المستوى | الغرض | النسبة التقريبية | ملاحظات |
|---|---|---|---|
| Unit | منطق معزول وسريع | الأكثر | حتمية، بلا شبكة/ساعة/عشوائية غير مضبوطة |
| Integration/API | تكامل مع DB/خدمات | متوسطة | قواعد بيانات حقيقية في حاويات، لا Mock لكل شيء |
| Contract | عقود بين الخدمات/العملاء | عند وجود واجهات متعددة | OpenAPI/Pact |
| E2E | الرحلات الأساسية | الأقل | مستقرة، قليلة، قيّمة |
| Smoke | صحة النشر | بعد كل نشر | دقائق |
| Regression | منع عودة العيوب | تراكمي | كل عيب مُصلَح = اختبار |
| Performance/Load/Stress/Soak | حدود وسلوك تحت الحمل | Standard+ عند الحاجة | أهداف مقاسة مسبقاً |
| Security | انظر `07-SECURITY.md` | Standard+ | SAST/SCA/DAST/مراجعة |
| Accessibility | WCAG 2.2 AA | الواجهات | آلي + يدوي |
| Compatibility | متصفحات/أجهزة/أنظمة | حسب المتطلبات | مصفوفة موثقة |
| Recovery/Backup | استعادة وتعافي | Standard+ | تجربة فعلية |
| Chaos/Resilience | سلوك عند الفشل | Critical | في staging أولاً |

## قواعد
1. الاختبار **يُكتب مع الميزة**، ويشتق من معيار القبول.
2. **اختبار فاشل أولاً** لإصلاح العيب (يعيد الإنتاج) ثم الإصلاح.
3. لا اختبار غير حتمي (flaky) يُترك: يُصلح أو يُعزل بتذكرة وموعد — لا يُتجاهل.
4. لا تتخطَّ اختباراً (`skip`) دون سبب وتذكرة. لا تُضعف تأكيداً لتمرير البناء.
5. **التغطية مؤشر لا هدف**؛ اعتمد أيضاً على Mutation Testing للمنطق الحرج وعلى تحليل المخاطر.
6. بيانات الاختبار: اصطناعية أو مجهولة؛ لا بيانات إنتاج خام.
7. بيئة الاختبار قريبة من الإنتاج (نفس الإصدارات/التهيئة الجوهرية).

## تسجيل النتائج
كل اختبار مهم: **Test ID، المتطلب، السيناريو، المتوقع، الفعلي، النتيجة، الدليل**. (`docs/templates/TEST_PLAN.md`).
للأوامر: سجّل الأمر والناتج والتاريخ وcommit hash.

## إدارة العيوب
| الخطورة | التعريف | القرار |
|---|---|---|
| S1 حرج | فقد بيانات، ثغرة مستغَلة، تعطل كامل | يمنع الإطلاق |
| S2 عالٍ | وظيفة أساسية معطلة بلا بديل | يمنع إلا باستثناء موقّع |
| S3 متوسط | وظيفة ثانوية/بديل موجود | حسب الجدولة |
| S4 منخفض | تجميلي | تراكم مُدار |
لكل عيب: خطوات إعادة الإنتاج، السبب الجذري، الإصلاح، اختبار الانحدار.

## معايير الدخول والخروج
- **دخول**: الميزة مكتملة وتبني، بيئة جاهزة، بيانات متاحة.
- **خروج (G6)**: كل اختبارات Must ناجحة، لا S1/S2 مفتوحة بلا استثناء، نتائج موثقة، تغطية المخاطر الرئيسية.

## اختبار الأداء
حدّد: سيناريوهات واقعية، حجم بيانات واقعي، أهداف (P95/P99، معدل أخطاء، إنتاجية)، بيئة موثقة. أبلغ بـ **النتيجة المقاسة والظروف** لا بالتقدير.

## خطة الاختبار التكيفية والأنواع الـ 19 (`test-plan.json`)
> **حدود MES:** أداة `MES` لا تشغّل متصفحاً ولا تفترض قدرات الوكيل تلقائياً؛ بل تحدد **ما هو مطلوب** حسب `system_type` والـ`Profile`، وتتحقق من وجود **دليل (`evidence_ref`)** أو **تسليم يدوي موثق (`handoff_note`)** دون قبول الإقفال عند غياب القدرة المصرّحة أو فشل آخر تشغيل في `.mes-artifacts/test-run.json`. المرجع البرمجي هو [`standard/testing-matrix.json`](testing-matrix.json).

### مصفوفة الانطباق المرجعية (System Type × Profile)
| نوع النظام (`system_type`) | إلزامي (`Standard`) | إضافي في `Critical` | غير منطبق (يُسجّل بسبب ولا يُهمل بصمت) |
|---|---|---|---|
| `web-app` | `e2e`، `rbac` (عند تعدد الأدوار)، `smoke`، `regression`، `accessibility`، `cross-browser`، `usability` | `uat`، `oat`، `performance`، `dast`، `recovery`، `concurrency`، `realistic-data` | `compatibility` للغات التشغيل |
| `api-service` | `contract`، `integration`، `smoke`، `regression`، `dast` | `performance`، `concurrency`، `recovery`، `oat`، `realistic-data` | `cross-browser`، `usability`، `e2e` |
| `cli-tool` | `smoke`، `regression`، `compatibility` | `dast`، `oat` | `e2e`، `cross-browser`، `accessibility`، `usability` |
| `mobile-app` | `e2e`، `cross-browser` (الأجهزة)، `accessibility`، `smoke`، `regression` | `uat`، `performance`، `dast` | `compatibility` |
| `library` | `regression`، `compatibility`، `contract` | `dast` | `e2e`، `uat`، `cross-browser`، `accessibility`، `usability` |
| `data-pipeline` | `integration`، `migration-backup`، `regression` | `recovery`، `performance`، `realistic-data` | `cross-browser`، `accessibility`، `usability`، `e2e` |

- **مسارات التنفيذ في `test-plan.json`:**
  1. `mode = "agent"`: يتطلب إدراج القدرة المطلوبة يدوياً في `agent_capabilities` (`browser`, `shell`, `network`, `device`) وإرفاق `evidence_ref`.
  2. `mode = "manual"`: يتطلب `handoff_note` واضحة لفريق الجودة/المنتج، ويُظهر المُحقِّق **تحذيراً** موثقاً بأن التنفيذ لم يتم آلياً.
  3. **الأمر التلقائي:** يمكن تشغيل أمر الاختبار المعلن عبر `mes test-run` (مكتبة `stdlib` عبر `subprocess`) لتسجيل رمز الخروج والنتائج في `.mes-artifacts/test-run.json`.

### مراجع رسمية لأنواع الاختبار
- **ISTQB Standards & Glossary:** <https://www.istqb.org/> · <https://glossary.istqb.org/>
- **NIST SP 800-115 (Technical Guide to Information Security Testing & Assessment):** <https://csrc.nist.gov/pubs/sp/800/115/final>
- **ISO/IEC/IEEE 29119 Software Testing (مرجع تكميلي؛ موقع ISO يتطلب متصفحاً):** <https://www.iso.org/standard/81291.html>
- **OWASP Web Security Testing Guide (WSTG):** <https://owasp.org/www-project-web-security-testing-guide/>
- **W3C WCAG 2.2 & Evaluation Guide:** <https://www.w3.org/TR/WCAG22/> · <https://www.w3.org/WAI/test-evaluate/>
- **OpenAPI Specification (Contract Testing):** <https://spec.openapis.org/oas/latest.html>
- **Unicode CLDR (L10n/RTL Formatting):** <https://cldr.unicode.org/>

## جودة مستمرة
مقاييس: معدل فشل التغييرات، زمن الإصلاح، عيوب الإنتاج مقابل ما اكتُشف قبله، عمر العيوب المفتوحة، استقرار الاختبارات.
