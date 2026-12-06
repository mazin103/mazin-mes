# 13 — Documentation

## Principle: Sufficient, Living, Close to the Code
Outdated documentation is worse than no documentation. Link docs to code and tests, and update them in the **same PR** that changes behavior.

## Documentation Map (Diátaxis as a Guide)
| Type | Question Answered | Examples |
|---|---|---|
| Tutorial | How do I get started? | First-time setup/run |
| How-to | How do I accomplish task X? | Runbooks, deployment, migration |
| Reference | What are the exact details? | API, configuration, data schema |
| Explanation | Why? | ADRs, architecture, security |

## Minimum Documentation by Profile
| Document | Lite | Standard | Critical |
|---|:--:|:--:|:--:|
| README | ✓ | ✓ | ✓ |
| Project Brief | Brief | ✓ | ✓ |
| SRS + Traceability | List | ✓ | ✓ |
| Architecture + ADRs | Paragraph | ✓ | ✓ |
| Threat Model | Brief | ✓ | ✓ Comprehensive |
| Test Plan | Brief | ✓ | ✓ |
| Runbooks / SLO | — | ✓ | ✓ |
| DPIA / AI Card | If applicable | ✓ | ✓ |
| Release Notes / CHANGELOG | ✓ | ✓ | ✓ |
| Risk Register / Decision Log | — | ✓ | ✓ |

## Style
- Headings state the content. Most important information first. Tables for comparisons, lists for steps, working examples.
- **Clear language with standard English technical terms kept as-is** (API, Token, etc.) and consistent terminology (`GLOSSARY.md`).
- Every verifiable claim carries a source or evidence. Separate facts from assumptions.
- No duplication: link to the single source of truth.

## Docs as Code
Stored in the repository, reviewed in PRs, links checked automatically (`mes_validate.py`). Text-based diagrams (Mermaid) wherever possible.

## Status and Version in Document Header
Every major document: status (Draft / In Review / Approved), version, owner, last reviewed date.

## Archiving
Do not delete decisions (ADRs) or incident reports; mark them as superseded or archived.
