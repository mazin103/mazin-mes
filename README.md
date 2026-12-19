# Mazin Engineering Standard (MES) & Workbench v3.6

**[النسخة العربية (Arabic README)](https://github.com/mazin103/mazin-mes/blob/main/README.ar.md)** · **[Contributing](https://github.com/mazin103/mazin-mes/blob/main/CONTRIBUTING.md)** · **[Changelog](https://github.com/mazin103/mazin-mes/blob/main/CHANGELOG.md)** · **[License (MIT)](https://github.com/mazin103/mazin-mes/blob/main/LICENSE)**

A **zero-dependency, fully bilingual (English & Arabic) Spec-Driven Engineering Standard and CLI Workbench** built for individual developers, software teams, and AI coding agents (**Antigravity, Claude Code, Cursor, GitHub Copilot, Codex, Gemini CLI**, plus a built-in multi-provider autonomous agent).

MES unifies:
- **Full English & Arabic Editions:** Complete standard modules (`standard/`, 18 files including `15-MENA-COMPLIANCE.md` and `testing-matrix.json`), 7 playbooks, 38 Markdown/JSON templates (covering `G0`, `G3b`, `G4-UX`, `G4-UI`, `G5b`, `G5c`, `G8b`, adaptive `test-plan.json`, `test-results.json`, `TEST_RESULTS.md`, `Given/When/Then` + **EARS** criteria, brownfield `DELTA_SPEC.md`, and `MENA_COMPLIANCE_CHECKLIST.md`), 9 checklists, 5 open `skills/` (`SKILL.md` with anti-rationalization tables), and bilingual validator messages (`--lang en` emits English diagnostics).
- **Enforceable Gates, Receipts & Fail-to-Pass Bugfix (`none` → `G0..G10`):** State-machine gate progression (`G0, G1..G3, G3b, G4, G4-UX, G4-UI, G5, G5b, G5c, G6..G8, G8b, G9, G10`) with automated `stdlib` checks (WCAG contrast math, `SUS >= 68`, `OpenAPI 3.x`, `STRUCTURE_MAP.md` & public docstrings), SHA-256 hash-chained receipts verifiable offline (`mes verify`), fail-to-pass defect verification (`mes bug assess/verify`), EARS specs & archiving (`mes spec new --ears` / `archive`), and spec-to-code drift detection (`mes analyze`).
- **Enterprise & Solo Tooling:** Multi-stack detection (`detect`), lockfile-aware dependency planning (`prepare`), hybrid + ecosystem `--deep` audit (`ruff`, `bandit`, `npm audit`), **SARIF v2.1.0** export for GitHub Code Scanning (`--sarif`), **multi-repo portfolio dashboard** (`mes portfolio`), **quality ratchet** (`score --ratchet`), pre-commit secret-guard hooks (`install-hooks`), and progressive context summaries (`context --compact`).
- **Isolated Multi-Provider Agent (`mes agent run`):** Stdlib-only tool-calling loop for **Gemini, DeepSeek, OpenAI, Anthropic, and OpenAI-compatible local endpoints** with optional **`--worktree` git isolation**, **`edit_project_file`**, `search_project_files`, read-only `git_status_diff`, `stdio` MCP servers (`--mcp-config`), atomic `.bak` backups, JSON run audit logs, and opt-in allowlisted checks.

![MES v3.5 CLI Demo](https://github.com/mazin103/mazin-mes/raw/main/docs/assets/mes-demo.svg)

---

## Try it in your browser

No install and no account: open <https://codespaces.new/mazin103/mazin-mes> and you get a Python
container with MES installed from this checkout (`pip install -e .`), so `mes --version` reports the
commit you are looking at.

```bash
mes --version
mes validate demo     # the demo project fails one real check, on purpose
cat demo/README.md    # the five-step walkthrough: fix it, advance G0, verify the receipt
```

---

## Installation

### Option 1: Install from PyPI (`pipx` / `pip`)
```bash
# CLI only via pipx (Python 3.10+, zero third-party runtime dependencies)
pipx install mazin-mes

# Prefer the latest commit over the released version? Install from GitHub instead:
# pipx install "git+https://github.com/mazin103/mazin-mes.git"
```

### Option 1b: One-Line Remote Install from GitHub (`PowerShell` / `Bash`)
```powershell
# Windows (PowerShell one-liner: downloads, extracts to ~\.local\share\mes-src, installs CLI + Antigravity plugin)
$d="$env:USERPROFILE\.local\share\mes-src"; $z="$env:TEMP\mes.zip"; Invoke-WebRequest "https://github.com/mazin103/mazin-mes/archive/refs/heads/main.zip" -OutFile $z; Remove-Item $d -Recurse -Force -EA 0; Expand-Archive $z "$env:TEMP\mes_x" -Force; Move-Item (Get-ChildItem "$env:TEMP\mes_x" | Select-Object -First 1).FullName $d; & "$d\install.ps1"
```
```bash
# macOS / Linux (one-liner: downloads, extracts to ~/.local/share/mes-src, installs CLI + Antigravity plugin)
mkdir -p "$HOME/.local/share" && curl -fsSL "https://github.com/mazin103/mazin-mes/archive/refs/heads/main.tar.gz" | tar -xz -C "$HOME/.local/share" && mv "$HOME/.local/share/"*-main "$HOME/.local/share/mes-src" 2>/dev/null || true && bash "$HOME/.local/share/mes-src/install.sh"
```

### Option 2: Double-Click / Local Bundle Install (Windows / macOS / Linux)
- **Windows (Double-Click One-Click):** Extract the ZIP and double-click **`install.bat`** (or run `.\install.ps1` in PowerShell).
- **macOS / Linux:** `bash install.sh`
- **Local Python (`pipx` / `pip`):** `pipx install .` or `pip install -e .` (exposes `mes`, `mazin-mes`, `mes-init`, `mes-validate`).

### Option 3: Run directly from a clone
```bash
python scripts/mes.py --help
```

---

## 30-Second Quick Start

### Fastest start: five files (`--minimal`)

```bash
mes init ./my-app --minimal --lang en
mes validate --root ./my-app
```

That writes only `AGENTS.md`, `docs/GUARDRAILS.md`, `.github/workflows/mes-review.yml`, `mes.config.yml`, and the `.mes-artifacts/` line in `.gitignore`, and it validates clean on the first run. Raising the profile later (`mes init ./my-app --profile standard`) adds the full set next to those files without deleting them.

```bash
# 1. Auto-initialize MES with full English edition (--lang en) and sync agent adapters
mes init ./my-app --name "My App" --profile standard --lang en --auto

# 2. Check environment, detect stack, and preview dependency plan
mes doctor ./my-app
mes detect ./my-app
mes prepare ./my-app          # dry-run only; add --install to execute

# 3. Create a tracked specification or brownfield Delta Spec (auto-assigns FR-###)
mes spec new ./my-app "User Authentication" --delta

# 4. Install pre-commit secret & validation hook, inspect context & gates
mes install-hooks ./my-app
mes context ./my-app --compact --stdout
mes gate status ./my-app
mes validate --root ./my-app --strict

# 5. Deep audit + SARIF 2.1.0 + baseline ratchet + dashboard + release check
mes audit ./my-app --deep --sarif
mes score ./my-app --save-baseline
mes report ./my-app
mes dashboard ./my-app
mes release-check ./my-app

# 6. Aggregate multiple repositories for engineering leadership
mes portfolio ./services --discover
```

---

## Command Reference

| Command | Purpose |
|---|---|
| `mes init <dir> [--name ...] [--profile lite\|standard\|critical] [--mode ...] [--lang en\|ar] [--auto]` | Non-destructively scaffold English or Arabic MES standard, adapters, and context |
| `mes doctor [dir]` | Check Python, Git, linters/scanners, agent CLIs, API env keys, and project sync |
| `mes sync-agents <dir> [--force] [--skills]` | Sync `AGENTS.md`, `CLAUDE.md`, `.cursor/rules/mes.mdc`, `.github/copilot-instructions.md`, `GEMINI.md`, and optionally `.agents/skills/` |
| `mes install-hooks <dir>` | Install non-destructive `.git/hooks/pre-commit` for secret & MES validation |
| `mes spec new <dir> "<title>" [--delta] [--ears] [--priority Must\|Should\|Could]` | Create tracked spec or brownfield Delta Spec (with optional EARS criteria) and update `SRS.md` + `TRACEABILITY_MATRIX.md` |
| `mes spec archive <dir> <spec_or_id>` | Archive completed spec into `docs/specs/archive/` and merge summary into `docs/SPEC_ARCHIVE.md` |
| `mes context <dir> [--stdout] [--compact]` | Build token-efficient `.mes-artifacts/context-summary.md` |
| `mes gate status <dir>` | Show `G0–G10` (incl. `G3b`, `G4-UX`, `G4-UI`, `G5b`, `G5c`, `G8b`) completion and missing evidence per profile |
| `mes gate advance <dir> <G0..G10> [--outcome VERIFIED\|PARTIAL\|ACCEPTED-RISK] [--reason "..."] [--sign-key KEY]` | Enforce evidence & strict validation, update gate, and emit SHA-256 chain receipt (with optional SSH Ed25519 signature) |
| `mes test-run <dir> [--cmd "..."]` | Execute declared test command via stdlib subprocess and persist JSON exit status in `.mes-artifacts/test-run.json` |
| `mes verify <dir> [target] [--allowed-signers FILE]` | Verify offline SHA-256 hash chain, post-signoff drift, and SSH signatures on gate/bugfix receipts |
| `mes bug assess <dir> --title "..." [--test-cmd "..."] [--severity S1..S4]` | Prove defect reproduction fails BEFORE editing code (`fail-to-pass` workflow) |
| `mes bug verify <dir> <BUG-###> [--test-cmd "..."] [--sign-key KEY]` | Re-run reproduction test after fix and emit `VERIFIED` bugfix receipt |
| `mes analyze <dir>` | Detect spec-to-traceability, receipt, and `mes.config.yml`-vs-code drift (AI/PII) |
| `mes validate [--root <dir>] [--strict] [--template] [--json]` | Validate required files, relative links, IDs, traceability, gates, and placeholders |
| `mes detect <dir>` | Detect 13 language/runtime stacks, JS framework hints, and tool availability |
| `mes prepare <dir> [--install]` | Generate lockfile-aware dependency plan (`uv`, `poetry`, `pnpm`, `npm ci`, `cargo`, `go`, etc.) |
| `mes audit <dir> [--deep] [--secrets-only] [--git-history [--all-commits]] [--sarif [PATH]] [--format json\|sarif]` | Scan for secrets (regex + entropy + git history), sensitive files, MES compliance, and ecosystem scanners (`ruff`, `bandit`, `mypy`, `pip-audit`, `npm`, `cargo`, `govulncheck`, `flutter`, `dotnet`); export SARIF 2.1.0 |
| `mes portfolio <paths...> [--discover] [--out DIR] [--github-summary]` | Generate multi-repo `portfolio-summary.json`, SARIF counts, `portfolio-history.jsonl` trend, `portfolio-dashboard.html`, and GitHub Step Summary |
| `mes score <dir> [--save-baseline] [--ratchet]` | Heuristic quality score (`0–100`) with regression ratchet |
| `mes report <dir>` | Save `.mes-artifacts/audit-report.md` and `audit-report.json` |
| `mes dashboard <dir>` | Generate XSS-escaped `.mes-artifacts/dashboard.html` |
| `mes arch check \| init <dir>` | Validate or scaffold `docs/ARCHITECTURE_DECISIONS.json`: framework, database, auth and deployment decided before code (`G3`) |
| `mes ui check \| init <dir>` | Validate the design spec: WCAG contrast report, spacing scale, radius and button states (`G4-UI`) |
| `mes docs check \| init <dir>` | Require a current documentation source per dependency in `docs/doc-sources.json` (`G5`) |
| `mes task new \| lint \| list <dir> ...` | Structured task briefs (Context/Task/Constraints/Output shape) and the prompt built from one |
| `mes decision request \| list \| resolve <dir> ...` | Decisions that stay with the human; a pending blocking decision stops `gate advance` |
| `mes guard check \| request \| approve \| pending \| scan <dir> ...` | Approval gate for destructive actions and protected files: an agent can request, only a person can approve |
| `mes review <dir> [--base origin/main] [--cmd "..."] [--skip-tests]` | Pre-ship review: strict validation + secrets + tests + diff review, recorded with a `REVIEW` receipt |
| `mes errors ingest \| list \| plan \| resolve <dir> ...` | Normalize runtime errors, dedupe by fingerprint, and turn one into a fix task plus a PR draft |
| `mes release-check <dir>` | Block release on high/critical findings, strict gate failures, review-gate gaps, or score regression |
| `mes agent run <dir> [--task TASK-001] --goal "..." [--provider auto\|gemini\|deepseek\|openai\|anthropic\|openai-compatible] [--worktree] [--mcp-config FILE] [--allow-checks]` | Run bounded autonomous agent loop (with retries, token tracking, search, git diff, worktree, stdio MCP tools, JSON run log) |
| `mes agent list \| diff \| apply \| cleanup <dir>` | Inspect, merge, and clean up isolated agent git worktrees |

### Guardrails (v3.7): eight practices the tool actually enforces

v3.7 turns the habits of a disciplined AI-assisted developer into artifacts MES checks, so the rule survives even when the agent forgets it.

| Practice | Artifact it lives in | Command |
|---|---|---|
| 1. Architecture decided before code | `docs/ARCHITECTURE_DECISIONS.json` (framework, database, auth, deployment) | `mes arch init` · `mes arch check` |
| 2. Design spec before screens | `docs/design-tokens.json` (contrast, spacing scale, radius, button states) | `mes ui init` · `mes ui check` |
| 3. Current docs, not model memory | `docs/doc-sources.json` (source + version + checked date per dependency) | `mes docs init` · `mes docs check` |
| 4. Structured prompts | `.mes-artifacts/tasks/TASK-*.md` (Context / Task / Constraints / Output shape) | `mes task new` → `mes agent run --task TASK-001` |
| 5. Decisions go back to the human | `.mes-artifacts/decisions/DEC-*.json`; blocks `mes gate advance` | `mes decision request` · `mes decision resolve` |
| 6. Approval for destructive work | `docs/GUARDRAILS.md` + `.mes-artifacts/approvals/REQ-*.json` | `mes guard check` · `request` · `approve` |
| 7. CI gate with review before ship | `mes review` + `.github/workflows/mes-review.yml`, required by `release-check` | `mes review .` |
| 8. Errors become proposed fixes | `.mes-artifacts/errors/ERR-*.json` + fix task + PR draft | `mes errors ingest` → `mes errors plan` |

Guarded actions are **tiered per action**, not governed by one switch: `auto` runs and is logged, `notify` runs and is reported,
`approve` is blocked until a named person approves that exact action (bound to actor, tool, target, parameter hash, expiry and a
single use). New rules and gate items arrive as **warnings** in the release that introduces them and become errors in the next one,
so upgrading never turns an existing project red overnight.

```bash
mes arch init ./my-app && mes docs init ./my-app     # scaffold the up-front artifacts
mes task new ./my-app "Add health endpoint" --task "GET /health returns 200" \
  --context "app.py serves one route" --constraints "no new dependencies" \
  --output-shape "endpoint + test" --done-when "pytest tests/test_health.py passes"
mes guard check ./my-app --action "alembic downgrade -1"     # exits 1 until a human approves
mes review ./my-app --base origin/main                        # what CI runs on every pull request
```

---

## Risk-Proportional Profiles & MENA Compliance

| Profile | When to Use | Scope |
|---|---|---|
| **Minimal** | First five minutes on any project: agent rules, guardrails, PR validation | 5 files, no gates — an on-ramp, not a delivery level; raise it before real users |
| **Lite** | Prototypes, personal tools, scripts without sensitive data | Streamlined gates, lightweight docs, critical-path tests |
| **Standard** | Production apps with real users (default) | Full `G0–G10` (17 gates), adaptive `test-plan.json`, traceability matrix, CI validation |
| **Critical** | Finance, healthcare, identity, large-scale PII, regulated systems | Threat modeling, DPIA, DR drills, independent audit |

Includes dedicated MENA regional engineering guidance ([`locales/en/standard/15-MENA-COMPLIANCE.md`](https://github.com/mazin103/mazin-mes/blob/main/locales/en/standard/15-MENA-COMPLIANCE.md) / [`standard/15-MENA-COMPLIANCE.md`](https://github.com/mazin103/mazin-mes/blob/main/standard/15-MENA-COMPLIANCE.md)) covering PDPL (KSA/Egypt/UAE), financial precision & audit trails, and RTL/BiDi engineering controls.

---

## Repository Map

| Path | Contents |
|---|---|
| [`mes_cli/`](https://github.com/mazin103/mazin-mes/blob/main/mes_cli/__init__.py) | Modular Python package (`cli.py`, `agent.py`, `spec_ops.py`, `v35_ops.py`, `enterprise.py`, `validate.py`, `resources.py`, `init_cli.py`, `mcp_client.py`) |
| [`locales/en/`](https://github.com/mazin103/mazin-mes/blob/main/locales/en/AGENTS.md) | Complete English edition of MES (standards, playbooks, checklists, templates, prompts) |
| [`AGENTS.md`](https://github.com/mazin103/mazin-mes/blob/main/AGENTS.md) | Core agent constitution + tool adapters (`CLAUDE.md`, `.cursor/`, `.github/`) |
| [`standard/`](https://github.com/mazin103/mazin-mes/blob/main/standard/00-PRINCIPLES.md) | 18 standard files (modules 00–15, glossary, and `testing-matrix.json`) |
| [`playbooks/`](https://github.com/mazin103/mazin-mes/blob/main/playbooks/NEW_PROJECT.md) | 7 playbooks (New, Existing, Feature, Bugfix, Refactor, Security Audit, AI Feature) |
| [`checklists/`](https://github.com/mazin103/mazin-mes/blob/main/checklists/QUALITY_GATES.md) | 9 checklists (quality gates `G0–G10`, DoD, security, privacy, AI, accessibility, release, ops) |
| [`docs/`](https://github.com/mazin103/mazin-mes/blob/main/docs/PROJECT_BRIEF.md) | 38 Markdown/JSON doc templates (`docs/templates/`), tracked specs, and blueprints |
| [`prompts/`](https://github.com/mazin103/mazin-mes/blob/main/prompts/01_START_NEW_PROJECT.md) | Ready-to-use prompts for AI coding assistants |
| [`tests/`](https://github.com/mazin103/mazin-mes/blob/main/tests/test_validate.py) | Comprehensive unit and integration test suite |
| [`GOVERNANCE.md`](https://github.com/mazin103/mazin-mes/blob/main/GOVERNANCE.md) | Framework governance and SemVer policy |

## Verification

```bash
python -m compileall -q mes_cli scripts tests
python -X utf8 scripts/mes.py validate --root . --template
python -X utf8 -m unittest discover -s tests -v
```

## License

MIT License — see [`LICENSE`](https://github.com/mazin103/mazin-mes/blob/main/LICENSE).
