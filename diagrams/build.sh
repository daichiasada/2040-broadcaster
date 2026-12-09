#!/usr/bin/env bash
# Build all draw.io diagrams from diagrams/specs/*.py into docs/*.drawio, check them against the steering,
# validate with the upstream validator and export docs/img/*.png.
#
# Usage: bash diagrams/build.sh [spec-name-without-.py ...]   (default: all specs)
# Needs: .tools/env.sh (bash .kiro/skills/aws-diagrams-ja/scripts/setup_diagram_env.sh), node + Playwright Chromium for PNG export.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
# shellcheck disable=SC1091
source .tools/env.sh

SK=.kiro/skills/aws-architecture-diagram/scripts
export PYTHONPATH="$PWD/$SK/gen${PYTHONPATH:+:$PYTHONPATH}"

if [ "$#" -gt 0 ]; then
  specs=(); for n in "$@"; do specs+=("diagrams/specs/$n.py"); done
else
  specs=(diagrams/specs/*.py)
fi

out=()
for s in "${specs[@]}"; do
  python3 "$s"
  out+=("docs/$(basename "$s" .py).drawio")
done

python3 "$SK/gen/check_steering.py" "${out[@]}"
for f in "${out[@]}"; do python3 "$SK/lib/validate_drawio.py" "$f" | grep -E "VALIDATION|ERROR" || true; done
if [ "${SKIP_PNG:-0}" != "1" ]; then
  node "$SK/render-drawio-png.mjs" docs/img "${out[@]}"
fi
