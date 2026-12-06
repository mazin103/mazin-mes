#!/usr/bin/env python3
# Copyright (c) 2026 Mazin Mohamed
# SPDX-License-Identifier: MIT
"""Backward-compatible script wrapper for mes_cli.cli."""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from mes_cli.cli import (  # noqa: E402, F401
    audit,
    detect,
    init_project,
    main,
    prepare,
    render_dashboard_html,
    save_report,
    score,
)

if __name__ == "__main__":
    sys.exit(main())
