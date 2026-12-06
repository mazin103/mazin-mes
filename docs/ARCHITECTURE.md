# المعمارية وحدود النظام — Mazin Engineering Standard (MES) v3.6.0

## 1. النظرة العامة والمعمارية المختارة (Modular Monolith CLI)
يُبنى MES كحزمة Python قياسية أحادية النواة (`mes_cli/` + `scripts/mes_validate.py`) بصفر اعتماديات خارجية، مع فصل واضح بين طبقة المواصفات (`spec_ops.py`, `validate.py`)، وطبقة الأمن والمحافظ (`cli.py`, `enterprise.py`)، وطبقة الإيصالات والعيوب والانحراف (`v35_ops.py`)، ووكيل الـ LLM المعزول الاختياري (`agent.py`, `mcp_client.py`).

## 2. حدود الوحدات وقواعد الفصل (`Module Boundaries` — `G3B-03`)
- **المُحقِّق الأساسي (`scripts/mes_validate.py`):** مستقل تماماً (`stdlib` فقط)، لا يستدعي أي شبكة ولا LLM ولا `agent.py`.
- **أوامر CLI (`cli.py`, `spec_ops.py`, `v35_ops.py`, `enterprise.py`):** تفصل القراءة/التحليل عن أفعال الوكيل التعديلية.
- **عزل الوكيل (`agent.py`, `mcp_client.py`):** لا يستدعيها `mes validate` مطلقاً؛ وتخضع لقواعد `_safe_path` و`--worktree`.

## 3. تدفق البيانات وحدود الثقة
- ملفات المشروع ونتائج أدوات MCP تُعامل كبيانات غير موثوقة (`SECURITY BOUNDARY`).
- مفاتيح LLM تُقرأ من متغيرات البيئة فقط ولا تُكتب في أي ملف أو إيصال.
