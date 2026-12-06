# Copyright (c) 2026 Mazin Mohamed
# SPDX-License-Identifier: MIT
"""Locate a bash that can actually run shell scripts on this machine."""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

_WINDOWS_CANDIDATES = (
    r"C:\Program Files\Git\bin\bash.exe",
    r"C:\Program Files\Git\usr\bin\bash.exe",
    r"C:\Program Files (x86)\Git\bin\bash.exe",
)


def usable_bash() -> str | None:
    """Return a working bash path, or None.

    On Windows the `bash` on PATH is normally the WSL launcher
    (System32\\bash.exe), which exits with "Windows Subsystem for Linux has no
    installed distributions" when no distro is present. Prefer Git Bash there
    and verify the candidate really executes before handing it to a test.
    """
    candidates: list[str] = []
    if sys.platform == "win32":
        candidates.extend(p for p in _WINDOWS_CANDIDATES if Path(p).is_file())
    on_path = shutil.which("bash")
    if on_path:
        candidates.append(on_path)
    for candidate in candidates:
        try:
            proc = subprocess.run(
                [candidate, "-c", "echo ok"], capture_output=True, text=True, timeout=30
            )
        except (OSError, subprocess.SubprocessError):
            continue
        if proc.returncode == 0 and "ok" in proc.stdout:
            return candidate
    return None
