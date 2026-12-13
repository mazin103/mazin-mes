# Copyright (c) 2026 Mazin Mohamed
# SPDX-License-Identifier: MIT

"""Thin package entrypoint delegating to standalone scripts/mes_validate.py."""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

from mes_cli.resources import resolve_mes_home


def _load_module():
    script = resolve_mes_home() / "scripts" / "mes_validate.py"
    spec = importlib.util.spec_from_file_location("_mes_validate_impl", script)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Unable to load validator script at {script}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["_mes_validate_impl"] = mod
    spec.loader.exec_module(mod)
    return mod


_impl = _load_module()
PROFILES = _impl.PROFILES
MODES = _impl.MODES
GATE_ORDER = _impl.GATE_ORDER
EXTENDED_GATES = _impl.EXTENDED_GATES
Report = _impl.Report
parse_config = _impl.parse_config
validate_project = _impl.validate_project
gate_number = _impl.gate_number
gate_rank = _impl.gate_rank
normalize_gate = _impl.normalize_gate
reached = _impl.reached
contrast_ratio = _impl.contrast_ratio
check_arch_decisions = _impl.check_arch_decisions
check_design_tokens_scale = _impl.check_design_tokens_scale
check_doc_sources = _impl.check_doc_sources
check_guardrails_doc = _impl.check_guardrails_doc
check_task_briefs = _impl.check_task_briefs
collect_v37_findings = _impl.collect_v37_findings
declared_runtime_dependencies = _impl.declared_runtime_dependencies
check_v37_guardrails = _impl.check_v37_guardrails
apply_rule_lifecycle = _impl.apply_rule_lifecycle
gate_item_is_advisory = _impl.gate_item_is_advisory
version_tuple = _impl.version_tuple
RULE_LIFECYCLE = _impl.RULE_LIFECYCLE
GATE_ITEM_LIFECYCLE = _impl.GATE_ITEM_LIFECYCLE


def main(argv: list[str] | None = None) -> int:
    """Delegate CLI validation invocation to scripts/mes_validate.py."""
    return _impl.main(sys.argv[1:] if argv is None else argv)


if __name__ == "__main__":
    sys.exit(main())
