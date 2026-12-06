# Mazin Engineering Standard (MES) v3.2 — Antigravity Plugin

Integrates **Mazin Engineering Standard (MES) v3.2.0** into Antigravity:
- **Permanent rules (`rules/AGENTS.md`):** Risk-proportional profiles (`Lite` / `Standard` / `Critical`), G1–G10 quality gates, security & privacy by design, MENA compliance, prompt-injection defense, and 3-tier permission matrix.
- **Unified CLI (`mes`):** `init --auto --lang en`, `doctor`, `sync-agents`, `install-hooks`, `spec new [--delta]`, `context [--compact]`, `gate status/advance`, `validate`, `detect`, `prepare`, `audit [--deep] [--sarif]`, `portfolio`, `score --ratchet`, `report`, `dashboard`, `release-check`, and `agent run [--worktree]`.
- **On-demand skills (`skills/`):** `mes-project-init`, `mes-quality-gates`, `mes-security-review`, and `mes-code-review`.

Set `MES_HOME` to your local clone path (or install via `install.ps1` / `install.sh` / `pipx install .`).
