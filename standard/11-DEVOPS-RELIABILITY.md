# 11 — DevOps والاعتمادية (SRE)

## البيئات
| البيئة | الغرض | بيانات |
|---|---|---|
| Local/Dev | تطوير | اصطناعية |
| Test/CI | اختبار آلي | اصطناعية، مؤقتة |
| Staging | بروفة قريبة من الإنتاج | مجهولة/اصطناعية |
| Production | المستخدمون | حقيقية، أقصى حماية |
فصل الحسابات/الاعتمادات بين البيئات. لا اتصال من staging/dev بقواعد الإنتاج.

## خط CI/CD الأدنى (Standard)
```
commit → lint → typecheck → unit → build → integration → SAST/SCA/secrets → SBOM
      → (artifact signed) → deploy staging → smoke/E2E → [approval] → deploy prod → smoke → monitor
```
- كل خطوة حاجزة. البناء الأخضر لا يعني الجاهزية الأمنية وحده.
- **IaC** (Terraform/OpenTofu/Pulumi...) مراجَع كالكود؛ `plan` يُراجع قبل `apply`.
- مبدأ **Build once, deploy many**: نفس الـ artifact عبر البيئات.
- استراتيجيات النشر: Rolling / Blue-Green / Canary حسب الخطر، مع **Feature Flags** لفصل النشر عن الإطلاق.

## الحاويات
صور أساسية صغيرة مُحدَّثة، مستخدم غير root، لا أسرار في الصورة، فحص ثغرات، تثبيت بـ digest، حدود موارد، health/readiness probes.

## القابلية للرصد (Observability)
ثلاثة أعمدة + أحداث: **Metrics, Logs, Traces** (OpenTelemetry كمعيار مفتوح)، مع معرّف ارتباط. لوحات: صحة، RED (Rate/Errors/Duration) للخدمات، USE (Utilization/Saturation/Errors) للموارد.

## SLI / SLO / ميزانية الأخطاء
- **SLI**: قياس تجربة المستخدم (نسبة الطلبات الناجحة، زمن < عتبة).
- **SLO**: هدف (مثلاً 99.9% نجاح/30 يوماً). **ميزانية الأخطاء** = 100% − SLO، وتحكم سرعة الإطلاق مقابل الاستقرار.
- التنبيهات على **حرق الميزانية** (burn rate) وعلى أعراض المستخدم لا على كل مقياس.
- القالب: `docs/templates/SLO.md`.

## الاعتمادية والتعافي
- **RPO/RTO** معتمدان؛ نسخ احتياطي مُختبَر؛ تدريب DR دوري (Critical).
- نمط الفشل: لكل مكوّن، ماذا يحدث عند فشله وكيف يُكتشف وكيف يُستعاد (Failure Mode Analysis).
- تدرّج حمل، حدود معدل، Backpressure، مهل، إعادة محاولة مع backoff، idempotency.
- **التراجع (Rollback)**: خطة مكتوبة ومجرَّبة؛ تغييرات البيانات تُصمَّم قابلة للتراجع أو للتقدم الآمن (roll-forward).

## التكلفة (FinOps)
وسوم الموارد، ميزانيات وتنبيهات، مراجعة دورية، حجم مناسب (Right-sizing)، تقدير تكلفة لكل ميزة كبرى.

## الاستدامة
قياس واستخدام موارد معقول، إيقاف البيئات غير المستخدمة، تجنّب الإفراط في التخزين/النقل.

## قائمة الجاهزية التشغيلية
`checklists/OPERATIONAL_READINESS.md`.
