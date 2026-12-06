# Copyright (c) 2026 Mazin Mohamed
# SPDX-License-Identifier: MIT

"""Locate MES framework templates, standards, and assets cleanly."""
from __future__ import annotations

import os
import sys
from pathlib import Path


def configure_utf8() -> None:
    """Reconfigure stdout/stderr to UTF-8 on Windows to support Arabic and symbols."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def resolve_mes_home() -> Path:
    """Resolve the MES framework root directory across repo checkouts and wheel installs."""
    env_home = os.environ.get("MES_HOME")
    if env_home:
        candidate = Path(env_home).expanduser().resolve()
        if (candidate / "standard").is_dir() and (candidate / "checklists").is_dir():
            return candidate

    pkg_dir = Path(__file__).resolve().parent
    repo_root = pkg_dir.parent
    if (repo_root / "standard").is_dir() and (repo_root / "checklists").is_dir():
        return repo_root

    bundled = pkg_dir / "bundled"
    if (bundled / "standard").is_dir() and (bundled / "checklists").is_dir():
        return bundled

    return repo_root
