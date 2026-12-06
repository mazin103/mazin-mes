# دليل النظام وفهم البنية (`System Guide`) — MES v3.6.0

## 1. اختيار اللغة والتقنيات (`Tech Choice & Stack Rationale`)
- **اللغة المختارة:** `Python 3.10+` باستخدام **المكتبة القياسية فقط (`stdlib` — صفر اعتماديات وقت تشغيل)**.
- **مبرر الاختيار:** ضمان التشغيل الفوري عبر Windows وLinux وmacOS وبيئات CI المغلقة دون تعارضات `node_modules` أو أذونات تثبيت معقدة، مع توافر أدوات `json`, `re`, `hashlib`, `ast`, `urllib`, و`unittest` مدمجة.
- **البدائل المستبعدة:** Node.js (يتطلب حزماً إضافية لتوسعات معينة أو يثقل توزيع أدوات Python في مشاريع البايثون)، وإضافة `PyYAML` (المستبعدة للحفاظ على صفر اعتماديات والاعتماد على `Markdown + JSON + flat mes.config.yml`).

## 2. تدفق التشغيل الكامل (`Runtime Flow`)
1. قراءة `mes.config.yml` وتحديد `profile`, `current_gate`, و`primary_language`.
2. تنفيذ أمر CLI المطلوب عبر `mes_cli/cli.py` (مثل `init`, `spec`, `gate`, `verify`, `bug`, `analyze`, `audit`, `validate`).
3. التحقق الحتمي عبر `scripts/mes_validate.py` من البوابات المرتبة `GATE_ORDER` (`none` ثم `G0..G10`)، الروابط النسبية، التتبع، وملفات JSON/Markdown، دون أي اتصال شبكي أو LLM في مسار التحقق.

## 3. التشغيل من الصفر بأمر واحد (`Quick Run / Zero-to-Run`)
```bash
python -X utf8 scripts/mes.py doctor .
```
ولتشغيل جميع الاختبارات والتحقق من الصفر:
```bash
python -X utf8 -m unittest discover -s tests
```

## 4. جولة المراجعة (`Architecture Walkthrough`)
- تمت مراجعة البنية والحدود عبر مجموعة الاختبارات الشاملة في `tests/`.
