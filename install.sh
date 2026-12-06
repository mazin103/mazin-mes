#!/usr/bin/env bash
# Copyright (c) 2026 Mazin Mohamed
# SPDX-License-Identifier: MIT
set -euo pipefail

MES_HOME="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PY_EXE="$(command -v python3 || command -v python)"
if [ -z "$PY_EXE" ]; then
  echo "Python 3.10+ is required." >&2
  exit 1
fi
"$PY_EXE" -c "import sys; assert sys.version_info >= (3, 10), 'MES requires Python 3.10+'"

BIN_DIR="$HOME/.local/bin"
mkdir -p "$BIN_DIR"

cat > "$BIN_DIR/mes" <<EOF
#!/usr/bin/env bash
set -euo pipefail
export MES_HOME="$MES_HOME"
exec "$PY_EXE" -X utf8 "$MES_HOME/scripts/mes.py" "\$@"
EOF

cp "$BIN_DIR/mes" "$BIN_DIR/mazin-mes"

cat > "$BIN_DIR/mes-validate" <<EOF
#!/usr/bin/env bash
set -euo pipefail
exec "$PY_EXE" -X utf8 "$MES_HOME/scripts/mes_validate.py" "\$@"
EOF

cat > "$BIN_DIR/mes-init" <<EOF
#!/usr/bin/env bash
set -euo pipefail
export MES_HOME="$MES_HOME"
export PYTHONPATH="$MES_HOME\${PYTHONPATH:+:\$PYTHONPATH}"
exec "$PY_EXE" -X utf8 -m mes_cli.init_cli "\$@"
EOF

chmod +x "$BIN_DIR/mes" "$BIN_DIR/mazin-mes" "$BIN_DIR/mes-validate" "$BIN_DIR/mes-init"

PLUGIN_SRC="$MES_HOME/antigravity-plugin/mazin-engineering-standard"
PLUGIN_DST="$HOME/.gemini/config/plugins/mazin-engineering-standard"
if [ -d "$PLUGIN_SRC" ]; then
  mkdir -p "$PLUGIN_DST"
  cp -R "$PLUGIN_SRC"/* "$PLUGIN_DST"/
  echo "Installed Antigravity plugin to: $PLUGIN_DST"
fi

echo "Installed CLI wrappers to: $BIN_DIR"
echo "Add to shell rc if needed: export MES_HOME=\"$MES_HOME\" && export PATH=\"$BIN_DIR:\$PATH\""
