#!/usr/bin/env python3
# Copyright (c) 2026 Mazin Mohamed
# SPDX-License-Identifier: MIT
"""Positional CLI entrypoint for mes-init (`mes-init <dir> [profile] [mode]`)."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from mes_cli import __version__, cli as mes_cli
from mes_cli.resources import configure_utf8


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for positional mes-init."""
    configure_utf8()
    parser = argparse.ArgumentParser(
        prog="mes-init",
        description=f"Initialize a project non-destructively with Mazin Engineering Standard (MES) v{__version__}.",
    )
    parser.add_argument("target", help="Target project directory")
    parser.add_argument("profile", nargs="?", default="standard", choices=mes_cli.PROFILES)
    parser.add_argument("mode", nargs="?", default="new", choices=mes_cli.MODES)
    parser.add_argument("--name", default=None, help="Project name")
    parser.add_argument("--lang", default="ar", choices=mes_cli.LANGS, help="Starter README language")
    args = parser.parse_args(argv)

    res = mes_cli.init_project(Path(args.target), name=args.name, profile=args.profile, mode=args.mode, lang=args.lang)
    if res.get("minimal"):
        print(f"تم: وضع minimal — أُنشئ {res['copied']} ملفاً، وحُدِّث {res['updated']}، وتُخطّي {res['skipped']}. Profile={res['profile']} Mode={res['mode']} Lang={res['lang']}")
        print("Next: run mes validate --root .  (add the full standard later: mes init . --profile standard)")
        return 0
    print(f"تم: نُسخ {res['copied']} ملفاً، وتُخطّي {res['skipped']}. Profile={res['profile']} Mode={res['mode']} Lang={res['lang']}")
    print("Next: fill docs/PROJECT_BRIEF.md and run: mes validate --root . --strict")
    return 0


if __name__ == "__main__":
    sys.exit(main())
