#!/usr/bin/env bash
# Render diagram scripts (Python `diagrams` DSL) to PNG.
#
# Usage:
#   bash .kiro/skills/aws-diagrams-ja/scripts/render_diagrams.sh [SRC_DIR_OR_FILES...]
# Defaults: SRC = diagrams/src/*.py, output = diagrams/out (override with DIAGRAM_OUT_DIR).
set -euo pipefail

SKILL_SCRIPTS_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(git -C "$SKILL_SCRIPTS_DIR" rev-parse --show-toplevel 2>/dev/null || pwd)"
TOOLS_DIR="${TOOLS_DIR:-$REPO_ROOT/.tools}"

if [ ! -f "$TOOLS_DIR/env.sh" ]; then
  bash "$SKILL_SCRIPTS_DIR/setup_diagram_env.sh" "$TOOLS_DIR"
fi
# shellcheck disable=SC1091
source "$TOOLS_DIR/env.sh"

abspath() { (cd "$(dirname "$1")" && printf '%s/%s\n' "$(pwd)" "$(basename "$1")"); }

# Resolve everything to absolute paths before changing directory.
OUT="${DIAGRAM_OUT_DIR:-$REPO_ROOT/diagrams/out}"
mkdir -p "$OUT"
export DIAGRAM_OUT_DIR="$(cd "$OUT" && pwd)"

targets=()
if [ "$#" -eq 0 ]; then
  set -- "$REPO_ROOT/diagrams/src"
fi
for arg in "$@"; do
  if [ -d "$arg" ]; then
    while IFS= read -r f; do targets+=("$(abspath "$f")"); done < <(find "$arg" -maxdepth 1 -name '[0-9]*.py' | sort)
  else
    targets+=("$(abspath "$arg")")
  fi
done
cd "$REPO_ROOT"

if [ "${#targets[@]}" -eq 0 ]; then
  echo "no diagram scripts found" >&2
  exit 1
fi

status=0
for f in "${targets[@]}"; do
  printf '[render] %s ... ' "$(basename "$f")"
  if python "$f"; then
    echo ok
  else
    echo FAILED
    status=1
  fi
done
ls -la "$DIAGRAM_OUT_DIR"/*.png 2>/dev/null || true
exit "$status"
