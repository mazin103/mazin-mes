# Playbook — Existing Project (Inherited Codebase)

**Goal:** Understand reality before changing anything. Do not assume the project is greenfield.

## Steps
1. **Inventory**: Repository structure, languages, frameworks and versions, and **actual** build/test/run commands (execute them; never guess).
2. **Git**: Current branch, unsaved changes (do not discard them), recent commits, contributors, and history size.
3. **Baseline**: Run the build and tests and record: what passes, what fails, and what does not run. This is the "before" state.
4. **Map**: Components, boundaries, data flows, integrations, databases, and secrets/config (names only, never values).
5. **Initial checks**: Dependency vulnerabilities (SCA), secrets in Git history, test coverage on critical paths, and visible technical debt.
6. **Document** in `docs/PROJECT_STATUS.md`: what works (verified), what does not work, what has not been verified, and risks.
7. **Propose a small-step change plan** with Characterization Tests before refactoring.
8. Execute using the appropriate Playbook (feature / bugfix / refactor).

## Rules
- Respect the project's style and structure unless there is a documented reason to change them.
- No unrequested sweeping changes (no repo-wide reformatting inside a functional PR).
- Any major upgrade requires impact analysis + a rollback plan.
- What you do not understand: ask, test, or isolate it; never delete it blindly.
