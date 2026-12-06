# Contributing to Mazin Engineering Standard (MES)

Thank you for helping improve **MES**! Please follow MES's own engineering discipline when contributing:

1. **Follow Quality Gates & Governance:** See [`GOVERNANCE.md`](GOVERNANCE.md) for SemVer and rule-acceptance criteria (every rule must be verifiable, risk-proportional, and non-duplicative).
2. **Keep Zero Mandatory Runtime Dependencies:** Core `mes_cli/` and `scripts/mes_validate.py` must run on Python 3.10+ using only the standard library.
3. **Preserve Bilingual Parity:** When updating or adding files in `standard/`, `playbooks/`, `checklists/`, `prompts/`, or `docs/templates/`, update both the Arabic root edition and [`locales/en/`](locales/en/AGENTS.md).
4. **Verify Before Opening a PR:**
   ```bash
   python -m compileall -q mes_cli scripts tests
   python -X utf8 scripts/mes.py validate --root . --template
   python -X utf8 -m unittest discover -s tests -v
   ```
5. **Security & Privacy:** Never commit secrets, credentials, or local machine home paths.
