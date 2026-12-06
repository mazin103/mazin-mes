#!/usr/bin/env python3
# Copyright (c) 2026 Mazin Mohamed
# SPDX-License-Identifier: MIT
"""Backward-compatible script wrapper for mes_cli.agent."""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from mes_cli.agent import (  # noqa: E402, F401
    CHECK_NAMES,
    _git_status_diff,
    _http_json,
    _read_file,
    _resolve_project_python,
    _run_check,
    _safe_path,
    _safe_root,
    _search_files,
    _step_gemini,
    _tree,
    _write_file,
    apply_agent_worktree,
    cleanup_agent_worktrees,
    diff_agent_worktree,
    list_agent_worktrees,
    resolve_provider,
    run_agent,
)
