#!/usr/bin/env bash
# Prepare a local, self-contained environment for rendering AWS architecture diagrams
# with Japanese labels:
#   - Graphviz (`dot`): system binary if present, otherwise conda-forge via micromamba
#   - A font with Japanese glyphs (downloads Noto Sans JP, SIL OFL, if none is visible)
#   - Python venv with the `diagrams` package
#   - Official AWS Architecture Icons package (downloaded here, never committed)
#
# Usage:
#   bash .kiro/skills/aws-diagrams-ja/scripts/setup_diagram_env.sh [TOOLS_DIR]
#   source "${TOOLS_DIR:-.tools}/env.sh"
#
# TOOLS_DIR defaults to "<git repo root>/.tools" (listed in .gitignore).
set -euo pipefail

SKILL_SCRIPTS_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(git -C "$SKILL_SCRIPTS_DIR" rev-parse --show-toplevel 2>/dev/null || pwd)"
TOOLS_DIR="${1:-${TOOLS_DIR:-$REPO_ROOT/.tools}}"
mkdir -p "$TOOLS_DIR"
TOOLS_DIR="$(cd "$TOOLS_DIR" && pwd)"

DIAGRAMS_VERSION="${DIAGRAMS_VERSION:-0.25.1}"
ICON_PAGE="https://aws.amazon.com/architecture/icons/"
# Pinned fallback (package released 2026-07-31). The script tries the latest link first.
ICON_ZIP_FALLBACK="https://d1.awsstatic.com/onedam/marketing-channels/website/public/shared/architecture-icon-release/Icon-package_07312026.5846e92413caa21490223536cc97f1269e44fa92.zip"
FONT_URL="https://github.com/google/fonts/raw/main/ofl/notosansjp/NotoSansJP%5Bwght%5D.ttf"

log() { printf '[setup] %s\n' "$*"; }

# Some sandboxes mount $HOME read-only (sometimes only ~/.cache is writable);
# micromamba and fontconfig need a writable HOME.
ORIG_HOME="${HOME:-}"
if ! touch "${HOME:-/nonexistent}/.awsdiag-write-test" 2>/dev/null; then
  export HOME="$TOOLS_DIR/home"
  mkdir -p "$HOME/.cache"
  log "HOME is not writable; using HOME=$HOME"
fi
rm -f "$HOME/.awsdiag-write-test" 2>/dev/null || true

# ---------------------------------------------------------------- 1. Graphviz
CONDA_GV=0
if command -v dot >/dev/null 2>&1; then
  GV_BIN="$(dirname "$(command -v dot)")"
  log "Graphviz (system): $(dot -V 2>&1)"
else
  if [ ! -x "$TOOLS_DIR/gv/bin/dot" ]; then
    case "$(uname -s)-$(uname -m)" in
      Linux-x86_64) MM_PLATFORM=linux-64 ;;
      Linux-aarch64|Linux-arm64) MM_PLATFORM=linux-aarch64 ;;
      Darwin-x86_64) MM_PLATFORM=osx-64 ;;
      Darwin-arm64) MM_PLATFORM=osx-arm64 ;;
      *) echo "Unsupported platform for automatic Graphviz install. Install Graphviz manually." >&2; exit 1 ;;
    esac
    log "installing Graphviz from conda-forge via micromamba ($MM_PLATFORM) ..."
    mkdir -p "$TOOLS_DIR/mm"
    curl -fsSL "https://micro.mamba.pm/api/micromamba/$MM_PLATFORM/latest" | tar -xj -C "$TOOLS_DIR/mm" bin/micromamba
    MAMBA_ROOT_PREFIX="$TOOLS_DIR/mm/root" "$TOOLS_DIR/mm/bin/micromamba" create -y -q \
      -p "$TOOLS_DIR/gv" -c conda-forge graphviz > "$TOOLS_DIR/micromamba.log" 2>&1 \
      || { echo "micromamba failed; see $TOOLS_DIR/micromamba.log" >&2; tail -n 20 "$TOOLS_DIR/micromamba.log" >&2; exit 1; }
  fi
  GV_BIN="$TOOLS_DIR/gv/bin"
  CONDA_GV=1
  export FONTCONFIG_PATH="$TOOLS_DIR/gv/etc/fonts"
  log "Graphviz (conda-forge): $("$GV_BIN/dot" -V 2>&1)"
fi
export PATH="$GV_BIN:$PATH"

# ---------------------------------------------------------------- 2. Japanese font
FC_LIST="$(command -v fc-list || true)"
FONT_FAMILY="${DIAGRAM_FONT:-}"
if [ -z "$FONT_FAMILY" ] && [ -n "$FC_LIST" ]; then
  if "$FC_LIST" : family | grep -q "Noto Sans JP"; then
    FONT_FAMILY="Noto Sans JP"
  else
    FONT_FAMILY="$("$FC_LIST" :lang=ja family 2>/dev/null | head -n1 | cut -d, -f1 || true)"
  fi
fi
if [ -z "$FONT_FAMILY" ]; then
  if [ "$CONDA_GV" = 1 ]; then FONT_DIR="$TOOLS_DIR/gv/fonts"; else FONT_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/fonts"; fi
  mkdir -p "$FONT_DIR"
  log "no Japanese font found; downloading Noto Sans JP into $FONT_DIR"
  curl -fsSL -o "$FONT_DIR/NotoSansJP.ttf" "$FONT_URL"
  if command -v fc-cache >/dev/null 2>&1; then fc-cache -f "$FONT_DIR" >/dev/null 2>&1 || true; fi
  FONT_FAMILY="Noto Sans JP"
fi
log "font for labels: $FONT_FAMILY"

# ---------------------------------------------------------------- 3. Python venv + diagrams
VENV="$TOOLS_DIR/venv"
if [ ! -x "$VENV/bin/python" ]; then
  if command -v uv >/dev/null 2>&1; then
    uv venv -q "$VENV"
  else
    python3 -m venv "$VENV"
  fi
fi
if ! "$VENV/bin/python" -c "import diagrams" 2>/dev/null; then
  log "installing diagrams==$DIAGRAMS_VERSION"
  if command -v uv >/dev/null 2>&1; then
    uv pip install -q --python "$VENV/bin/python" "diagrams==$DIAGRAMS_VERSION"
  else
    "$VENV/bin/pip" install -q "diagrams==$DIAGRAMS_VERSION"
  fi
fi
# defusedxml: required by the draw.io validator in .kiro/skills/aws-architecture-diagram
if ! "$VENV/bin/python" -c "import defusedxml" 2>/dev/null; then
  log "installing defusedxml==0.7.1 (draw.io validator)"
  if command -v uv >/dev/null 2>&1; then
    uv pip install -q --python "$VENV/bin/python" "defusedxml==0.7.1"
  else
    "$VENV/bin/pip" install -q "defusedxml==0.7.1"
  fi
fi

# ---------------------------------------------------------------- 4. AWS Architecture Icons
ICON_DIR="$TOOLS_DIR/aws-icons"
if ! ls -d "$ICON_DIR"/Architecture-Service-Icons_* >/dev/null 2>&1; then
  ICON_URL="$(curl -fsSL "$ICON_PAGE" 2>/dev/null | grep -o 'https://d1.awsstatic.com/[^"]*Icon-package[^"]*\.zip' | head -n1 || true)"
  ICON_URL="${ICON_URL:-$ICON_ZIP_FALLBACK}"
  log "downloading AWS Architecture Icons: $ICON_URL"
  curl -fsSL -o "$TOOLS_DIR/aws-icons.zip" "$ICON_URL"
  mkdir -p "$ICON_DIR"
  (cd "$ICON_DIR" && unzip -q -o "$TOOLS_DIR/aws-icons.zip" && rm -rf __MACOSX)
fi
log "icons: $(find "$ICON_DIR" -name '*_64@5x.png' | wc -l | tr -d ' ') service icons in $ICON_DIR"

# ---------------------------------------------------------------- 5. env.sh
ENV_FILE="$TOOLS_DIR/env.sh"
{
  echo "# generated by setup_diagram_env.sh"
  echo "export PATH=\"$GV_BIN:$VENV/bin:\$PATH\""
  [ "$HOME" != "$ORIG_HOME" ] && echo "export HOME=\"$HOME\""
  [ "$CONDA_GV" = 1 ] && echo "export FONTCONFIG_PATH=\"$TOOLS_DIR/gv/etc/fonts\""
  echo "export AWS_ICON_DIR=\"$ICON_DIR\""
  echo "export DIAGRAM_FONT=\"$FONT_FAMILY\""
  echo "export PYTHONPATH=\"$SKILL_SCRIPTS_DIR\${PYTHONPATH:+:\$PYTHONPATH}\""
} > "$ENV_FILE"
log "done. Run: source \"$ENV_FILE\""
