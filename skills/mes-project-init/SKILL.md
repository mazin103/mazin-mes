---
name: mes-project-init
description: >-
  Initialize a new or existing software project with Mazin Engineering Standard (MES) v3.5.0,
  run environment diagnostics (mes doctor), sync multi-agent adapters (mes sync-agents), detect
  tech stacks, prepare dependency plans, scaffold tracked specs or brownfield Delta Specs with EARS,
  and select the right Profile and Playbook.
---

# MES v3.5 Project Initialization, Specs & EARS

Use this skill when onboarding MES onto a project, syncing agent rules (`AGENTS.md`, `CLAUDE.md`, `.cursor/`, Copilot, `GEMINI.md`), or scaffolding specifications.

## 1. Choose Profile, Mode & Language
Consult `standard/01-PROFILES.md`:
- `lite`: prototypes, scripts, personal tools, no sensitive data.
- `standard`: real product with users (default).
- `critical`: finance, health, identity, large-scale PII, regulated or safety-critical systems.

Modes: `new`, `existing`, `feature`, `bugfix`, `refactor`, `audit`.

## 2. Initialize, Sync Adapters & Inspect Environment
```bash
mes init "<target_dir>" --name "Project Name" --profile standard --lang en --auto
mes doctor "<target_dir>"
mes install-hooks "<target_dir>"
mes detect "<target_dir>"
mes prepare "<target_dir>"
```
`mes init` never overwrites existing project files. `mes prepare` only previews the lockfile-aware plan unless `--install` is explicitly authorized.

## 3. Scaffold Tracked Specs, Delta Specs & EARS Criteria
```bash
mes spec new "<target_dir>" "Feature Name" --ears
mes spec new "<target_dir>" "Change Name" --delta --ears
mes spec archive "<target_dir>" FR-001
mes context "<target_dir>" --compact --stdout
```

## 4. Anti-Rationalization Rules (لا تُبرّر تجاوز الخطوات)
| Rationalization / العذر الشائع | Reality / الحقيقة | Required Action / الإجراء الإلزامي |
|---|---|---|
| "It's a small change, skip spec/context." | Even a 1-file change needs an explicit scope and acceptance check (`lite` or `--delta`). | Run `mes spec new --delta --ears` or `mes bug assess`. |
| "I'll add the dependencies directly." | Unvetted dependencies introduce CVEs and license/lockfile drift. | Run `mes prepare` first and get confirmation before `--install`. |
| "Let's overwrite existing docs cleanly." | Destroying existing project context breaks brownfield teams. | Always use non-destructive `mes init` and `mes sync-agents`. |
