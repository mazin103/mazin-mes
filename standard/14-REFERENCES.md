# 14 — المراجع وحالة التحقق

> **هذه نقطة بداية لا مرجع نهائي.** المعايير والقوانين تتغير. تحقق من أحدث إصدار عند بدء كل مشروع وكل ربع سنة (انظر `GOVERNANCE.md`).
> تاريخ آخر مراجعة لهذا الملف: **2026-12-05**.

## أ) مراجع تم التحقق منها بالبحث في 2026-12-05
| المرجع | الحالة المُتحقَّق منها | المصدر |
|---|---|---|
| OWASP Top 10:2025 | منشور؛ الفئات A01–A10: Broken Access Control، Security Misconfiguration، Software Supply Chain Failures، Cryptographic Failures، Injection، Insecure Design، Authentication Failures، Software or Data Integrity Failures، Security Logging & Alerting Failures، Mishandling of Exceptional Conditions | top10.owasp.org/2025 |
| OWASP ASVS 5.0 | صدر 2025 (أول إصدار رئيسي منذ 6 سنوات)؛ 3 مستويات؛ المستوى 1 أسهل منالاً؛ حد كلمة المرور 8 (يوصى بـ 15+)؛ L3 يتضمن خطة ترحيل لما بعد الكم؛ لا ضوابط AI (تُترك لمشروع AISVS) | softwaremill.com/whats-new-in-asvs-5-0 ، asvs.dev |
| OWASP Top 10 for Agentic Applications (2026) | نُشر في ديسمبر 2025 كأول قائمة لمخاطر الوكلاء | genai.owasp.org |
| NIST SSDF | SP 800-218 v1.1 (فبراير 2022) هو النهائي؛ **Rev.1 / v1.2 مسودة عامة أولية صدرت 17 ديسمبر 2025 ولم تُعتمد بعد** حسب صفحة NIST | csrc.nist.gov/projects/ssdf |
| EU AI Act (Digital Omnibus) | اتفاق سياسي مايو 2026: Annex III → **2 ديسمبر 2027**؛ Annex I → **2 أغسطس 2028**؛ حظر جديد على "nudifiers"/CSAM (انتقالي حتى 2 ديسمبر 2026). **تحقق من نشر النص النهائي في الجريدة الرسمية** | gibsondunn.com/eu-ai-act-omnibus-agreement ، orrick.com |
| EU Cyber Resilience Act | التزامات الإبلاغ عن الثغرات المستغَلة والحوادث تسري من **11 سبتمبر 2026** | تقارير CSA وCMS وSkadden (سبتمبر 2026) |
| Egypt PDPL 151/2020 | اللائحة التنفيذية: قرار وزاري 816/2025 (1 نوفمبر 2025)، نُشرت 25 ديسمبر 2025، مهلة سنة؛ PDPC؛ DPO مسجَّل؛ إخطار خرق 72 ساعة؛ تراخيص وتصاريح نقل عبر الحدود. **موعد الإنفاذ الدقيق غير محسوم** | cms.law (Egypt PDPL executive regulations) |
| Model Context Protocol | أحدث مواصفة **2026-07-28**: بلا حالة، MRTR، ترويسات توجيه، التحقق من `iss` (RFC 9207)، إيقاف DCR لصالح CIMD، إيقاف SSE القديم | blog.modelcontextprotocol.io/posts/2026-07-28 |

## ب) مراجع مستقرة من المعرفة العامة — **تُتحقق عند الاستخدام**
| المرجع | ملاحظة |
|---|---|
| WCAG 2.2 | توصية W3C (2023)؛ هدف MES AA. تحقق من حالة WCAG 3.0 (مسودة عند آخر علمنا) |
| OWASP Top 10 for LLM Applications (2025) | تحقق من الإصدار الأحدث |
| NIST AI RMF 1.0 · ISO/IEC 42001 | إدارة مخاطر/نظام إدارة الذكاء الاصطناعي |
| NIST CSF 2.0 · ISO/IEC 27001:2022 | إطار/نظام إدارة أمن المعلومات |
| SLSA (v1.x) · CycloneDX · SPDX | أمن سلسلة التوريد وSBOM |
| OpenTelemetry | معيار الرصد المفتوح |
| Semantic Versioning 2.0.0 · Conventional Commits 1.0.0 · Keep a Changelog 1.1.0 | التسمية والإصدار والسجل |
| C4 Model · Diátaxis · MoSCoW | التوثيق والمعمارية والأولويات |
| RFC 9457 (Problem Details for HTTP APIs) | شكل أخطاء API |
| RFC 9207 (OAuth Issuer Identification) · OAuth 2.1 / PKCE | تفويض آمن |
| DORA metrics · Google SRE Book/Workbook | قياس التسليم والاعتمادية |
| GDPR · PCI DSS · HIPAA | حسب النطاق |

## ج) كيف تُحدِّث هذا الملف
1. ابحث عن الإصدار/الحالة الرسمية الحالية.
2. انقل البند من (ب) إلى (أ) بتاريخ وتحقق ومصدر، أو عدّل ما تغيّر.
3. حدّث `CHANGELOG.md` وارفع PATCH.
