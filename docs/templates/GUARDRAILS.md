# ضوابط الموافقة (Guardrails)

> هذه السياسة **تُفرَض** بالأوامر: `mes guard` و`mes decision`. الملف يعلنها، والفحص الآلي يقارن بها.

## المسارات المحمية (Protected paths)
| المسار | لماذا محمي | من يوافق |
|---|---|---|
| `mes.config.yml` | يحدد البروفايل والبوابة وحدود المشروع | مالك المشروع |
| `checklists/QUALITY_GATES.md` | لا يُعلَّم بند منجزاً بلا دليل | مالك المشروع |
| `docs/DECISION_LOG.md` | سجل القرارات والاستثناءات | مالك المشروع |
| `docs/ARCHITECTURE_DECISIONS.json` | قرارات المعمارية قبل الكود | مالك المشروع |
| `docs/doc-sources.json` | مصدر الوثائق الحالي لكل اعتمادية | مالك المشروع |
| `docs/design-tokens.json` | نظام التصميم المعتمد | مالك المشروع |
| `migrations/*` | تغيير مخطط البيانات لا رجعة فيه | مالك المشروع + مسؤول البيانات |
| `.github/workflows/*` | بوابة CI نفسها | مالك المشروع |

الوكيل لا يكتب أي مسار محمي بمفرده: الكتابة ترجع `approval_required` مع رقم طلب، والإنسان ينفّذ:
`mes guard approve REQ-001 --by "الاسم"`.

## جهات الموافقة (Approval owners)
| الاسم | الدور | ما يوافق عليه |
|---|---|---|
| TODO | مالك المشروع | كل ما سبق، والقرارات المعمارية |
| TODO | مسؤول البيانات | ترحيلات وحذف البيانات |

## الأفعال المدمِّرة (Destructive actions)
تُعامَل كطلب موافقة دائماً: حذف ملفات أو بيانات، `DROP/TRUNCATE`، `DELETE` بلا شرط، تراجع ترحيل،
`git push --force`، `git reset --hard`، `git clean`، حذف فرع، `terraform destroy/apply`، `kubectl delete`،
`docker system prune`، نشر حزمة (`twine upload` / `npm publish` / `gh release create`)، `curl | sh`،
وأي أمر على بيئة إنتاج.

## درجات الخطر (Risk tiers)
| الدرجة | متى | ما يحدث |
|---|---|---|
| `auto` | فعل قابل للتراجع وضمن النطاق وأثره صغير (قراءة، تعديل ملف مصدر، تشغيل اختبار) | يُنفَّذ ويُسجَّل في `.mes-artifacts/guard-log.jsonl` |
| `notify` | ملحوظ لكنه قابل للتراجع (حذف فرع، `docker system prune`، تعديل `docs/doc-sources.json` أو `design-tokens.json`) | يُنفَّذ، ويُسجَّل، ويظهر تحذيراً في `mes review` |
| `approve` | لا رجعة فيه أو أثره عالٍ (حذف بيانات، تراجع ترحيل، `force-push`، نشر، إنتاج) أو ملف حوكمة | **يُمنع** حتى يوافق إنسان باسمه على نفس الفعل |

الموافقة مربوطة بالفعل نفسه: الفاعل، الأداة، الهدف، بصمة المعاملات (`params_sha256`)، وقت الإنشاء،
مدة الصلاحية (٢٤ ساعة افتراضياً)، و**استخدام واحد** (`--uses` لزيادتها عند الحاجة). فموافقة على
`alembic downgrade -1` لا تُجيز `rm -rf /data`، ولا تُعاد استخدامها.

`guard_mode` مفتاح للطوارئ فقط: `enforce` (افتراضي، يطبّق الدرجات) / `warn` (يخفّض `approve` إلى `notify`) / `off`.

## الأوامر
```bash
mes guard check . --action "alembic downgrade -1"     # هل مسموح؟ (يخرج 1 لو ممنوع)
mes guard request . --action "..." --reason "..."    # طلب موافقة من الوكيل
mes guard approve REQ-001 --by "الاسم" --note "..."  # موافقة إنسان (--deny للرفض)
mes guard pending .                                  # ما ينتظر موافقة
mes guard scan .                                     # أين توجد أوامر مدمِّرة في السكربتات وCI
mes decision request . --question "..." --option A --option B
mes decision resolve DEC-001 --choice B --by "الاسم"
```
