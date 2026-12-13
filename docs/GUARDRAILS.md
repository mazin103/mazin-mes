# ضوابط الموافقة في MES (Guardrails)

> MES يطبّق على نفسه ما يطلبه من المشاريع: القرارات لصاحب المشروع، والأفعال المدمِّرة لا تُنفَّذ بلا موافقة مسجّلة.
> السياسة هنا **تُفرَض** بـ`mes guard` و`mes decision`، وليست نصاً للقراءة فقط.

## المسارات المحمية (Protected paths)
| المسار | لماذا محمي | من يوافق |
|---|---|---|
| `mes.config.yml` | البروفايل والبوابة وحدود المشروع | مالك المشروع (Mazin) |
| `checklists/QUALITY_GATES.md` | لا بند يُعلَّم منجزاً بلا دليل | مالك المشروع |
| `AGENTS.md` | تعليمات كل وكيل يعمل على المستودع | مالك المشروع |
| `docs/DECISION_LOG.md` | سجل القرارات والاستثناءات | مالك المشروع |
| `docs/ARCHITECTURE_DECISIONS.json` | قرارات المعمارية الأربعة | مالك المشروع |
| `docs/doc-sources.json` | مصادر الوثائق الحالية | مالك المشروع |
| `docs/design-tokens.json` | نظام التصميم المعتمد | مالك المشروع |
| `docs/specs/*` | المواصفات المتتبَّعة (`FR-###`) | مالك المشروع |
| `.github/workflows/*` | بوابة CI والإصدار | مالك المشروع |

الوكيل (`mes agent run`) لا يكتب أي مسار محمي بمفرده: تُعاد إليه الحالة `approval_required` مع رقم الطلب،
ثم يوقّع الإنسان: `mes guard approve REQ-001 --by "Mazin"`.

## جهات الموافقة (Approval owners)
| الاسم | الدور | ما يوافق عليه |
|---|---|---|
| Mazin Mohamed | مالك المشروع | كل المسارات المحمية، وقرارات المعمارية، وإصدار نسخة على PyPI |
| مراجع مستقل (عند توفره) | مراجع أمني/معماري | تغييرات `G7` و`G8-12` (موافقتان في بروفايل Critical) |

## الأفعال المدمِّرة (Destructive actions)
هذه الأفعال تتحول دائماً إلى طلب موافقة، حتى لو طلبها وكيل أو سكربت:
حذف ملفات/بيانات (`rm -rf`، `Remove-Item -Recurse`)، `DROP`/`TRUNCATE`، `DELETE` بلا شرط، تراجع ترحيل
(`alembic downgrade`، `prisma migrate reset`)، `git push --force`، `git reset --hard`، `git clean -fd`، حذف فرع،
`terraform destroy/apply`، `kubectl delete`، `docker system prune`، النشر (`twine upload`، `npm publish`، `gh release create`)،
`curl | sh`، وأي أمر يستهدف بيئة إنتاج.

## الأوامر
```bash
mes guard check . --action "git push --force"         # هل مسموح؟ (يخرج 1 لو ممنوع)
mes guard request . --action "..." --reason "..."     # الوكيل يطلب موافقة
mes guard approve REQ-001 --by "Mazin" --note "..."   # الإنسان يوافق (--deny للرفض)
mes guard pending .                                   # ما ينتظر موافقة بشرية
mes guard scan .                                      # أين توجد أوامر مدمِّرة في السكربتات وCI
mes decision request . --question "..." --option A --option B
mes decision resolve DEC-001 --choice B --by "Mazin"
```

## العلاقة بالبوابات
- قرار معلّق `blocking: true` يمنع `mes gate advance` حتى يُحسم.
- `mes review` يحذّر عند تغيير مسار محمي بلا موافقة مسجّلة.
- `mes release-check` لا يمر بلا مراجعة حديثة (`mes review`) على نفس الـcommit.
