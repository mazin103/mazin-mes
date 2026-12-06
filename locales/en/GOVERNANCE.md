# Governance of MES Itself

A framework that is not governed decays. These are the rules for evolving MES.

## Versioning (SemVer)
- **MAJOR**: Breaking changes (renaming gates, removing templates, changing the `mes.config.yml` schema).
- **MINOR**: Adding modules, templates, or checks without breaking compatibility.
- **PATCH**: Wording, link, and reference fixes.

## Review Cadence
| Cadence | Activity |
|---|---|
| Quarterly | Review `standard/14-REFERENCES.md` and verify the latest versions of standards and regulations. |
| Event-driven | Release of a major new standard/regulation, a significant security incident, or a lesson learned from a project. |
| Annual | Comprehensive review of principles, Profiles, and gates; remove anything no longer useful. |

## Changing the Standard
1. Open a proposal (Issue/PR) explaining the problem, impact, and alternatives (use `docs/templates/ADR_TEMPLATE.md`).
2. Update `CHANGELOG.md` and `VERSION`.
3. Run `python3 scripts/mes_validate.py --template`.
4. Never add a rule without: a rationale, how it is verified, and which Profiles it applies to.

## Exceptions
A project that deviates from a rule must document the exception in `docs/DECISION_LOG.md` with the reason, duration, owner, and review date.

## Acceptance Criterion for a New Rule
A good MES rule is **verifiable, proportional to risk, and non-redundant**. A rule that cannot be verified becomes advice and is written as guidance rather than a requirement.
