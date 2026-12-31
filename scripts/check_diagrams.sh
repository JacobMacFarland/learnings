#!/usr/bin/env bash
# Draws diagrams with Mermaid, so a broken one never gets published.
#   scripts/check_diagrams.sh <folder for the pictures> [page.md ...]   every page if none are named
# Needs Node and Chrome (set CHROME to use another one).
set -euo pipefail
cd "$(dirname "$0")/.."
export PUPPETEER_SKIP_DOWNLOAD=1
export PUPPETEER_EXECUTABLE_PATH="${CHROME:-/opt/pw-browsers/chromium}"
export OUT="${1:?Name a folder for the pictures}"; shift
mkdir -p "$OUT"
[ $# -gt 0 ] || set -- learnings/*/*.md
TOOLS=$(mktemp -d); export TOOLS; trap 'rm -rf "$TOOLS"' EXIT
npm install --silent --no-audit --no-fund --prefix "$TOOLS" @mermaid-js/mermaid-cli@12.2.0
echo '{"args":["--no-sandbox"]}' > "$TOOLS/browser.json"

draw() {
  local name; name=$(basename "$1" .md)
  sed -n '/^```mermaid$/,/^```$/p' "$1" | sed '/^```/d' > "$TOOLS/$name.mmd"
  "$TOOLS/node_modules/.bin/mmdc" -q -p "$TOOLS/browser.json" -i "$TOOLS/$name.mmd" -o "$OUT/$name.png"
  echo "ok $1"
}
export -f draw
printf '%s\0' "$@" | xargs -0 -n1 -P4 bash -c 'set -euo pipefail; draw "$1"' _
