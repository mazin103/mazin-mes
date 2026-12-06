# 06 — Engineering Practices

## Repository
- `README` explains: what it is, how to run it locally in ≤ 5 commands, how to run tests, and how to deploy.
- `.editorconfig`, automated formatting and linting, strict `.gitignore` (no secrets/env files).
- `.env.example` file with no real values.
- **Reproducibility**: committed lockfile, pinned tool versions (`.tool-versions`/`engines`), deterministic builds wherever possible.

## Git
- Small, meaningful commits using **Conventional Commits**: `feat(auth): add TOTP enrollment` / `fix`, `docs`, `refactor`, `test`, `chore`, `perf`, `ci`.
- `BREAKING CHANGE:` in the footer or `!` after the type.
- Short-lived branches, small PRs (< ~400 changed lines whenever possible), main branch protection (review + green CI).
- No force-push on shared branches without approval. Never rewrite published history.
- Never commit secrets; upon leakage: **revoke the secret immediately**, then scrub history.

## Code Review
Checklist: `checklists/CODE_REVIEW.md`. The reviewer verifies: correctness, security, tests, readability, reasonable performance, compatibility, documentation.
The goal is product quality, not winning an argument; feedback must be specific, actionable, and categorized (`blocking` / `non-blocking` / `nit`).

## Code Quality
- Intention-revealing names, small functions, separation of concerns, avoid shared mutable state.
- SOLID/DRY/KISS/YAGNI are **tools, not goals**: simple duplication is better than the wrong abstraction.
- System boundaries (HTTP, DB, files, messages): strict validation and parsing into internal types.
- **Errors**: explicit error types, user-facing messages separate from diagnostic details, no silent swallowing, no leaking internal details.
- **Logging**: structured (JSON), log levels, correlation ID, no secrets or raw personal data.
- **Configuration**: from environment, validated at startup (fail fast), secure defaults.
- **Concurrency**: define the concurrency model, use transactions/optimistic locks, make retryable operations idempotent.
- **Time/Timezones**: store UTC, convert at display time, do not rely on server local time.
- **Money**: no floating point; use integer minor units or Decimal with an explicit currency.

## Dependencies
Before adding: Do we need it? Is it maintained? License? Vulnerabilities? Size? Transitive dependency count? Standard library alternative?
After adding: pin version, lockfile, SCA scan, security update monitoring (Dependabot/Renovate), critical dependencies register.
**Major upgrade** = impact analysis + rollback plan + regression tests.

## Performance During Development
Do not optimize before measuring. Watch for: N+1 queries, missing indexes, payload sizes, memory usage, synchronous I/O loops.

## In-Code Documentation
Comments explain **why**, not **what**. Document public interfaces. Link to an ADR for non-obvious decisions.

## Technical Debt
Log it in `docs/TECH_DEBT_REGISTER.md` with impact, cost, and priority. Allocate a fixed portion of every cycle to paying it down. "We'll fix it later" without a record = lost.

## AI-Assisted Development
Generated code is treated like any code: **review + test + security scan**. Never paste secrets or customer data into external tools without an approved policy.
Verify that referenced interfaces/packages actually exist (package hallucination = Slopsquatting attack vector). Never accept a suggestion you do not understand.
