# سجل نتائج اختبار MES الذاتي (v3.6.0)

- **Smoke:** `python scripts/mes.py --version` و`python scripts/mes.py validate --root . --strict` يخرجان برمز 0.
- **Regression:** حزمة `python -m unittest discover -s tests` (تشمل جميع اختبارات الانحدار والبوابات والقدرات).
- **Compatibility:** منفذ على Windows / Python 3.14.3 بمكتبة `stdlib` القياسية فقط (أمر فحص `compileall` و`unittest`).
- **Realistic Data & OAT Dry Run:** تجربة `mes init` + `mes_init.sh` + `mes verify` في مجلدات مؤقتة معزولة ومسحها.
