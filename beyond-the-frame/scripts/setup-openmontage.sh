#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
DEST="$ROOT/vendor/OpenMontage"
REPO="https://github.com/OpenMontageInc/OpenMontage.git"

for bin in git python3 node npm ffmpeg make; do
  if ! command -v "$bin" >/dev/null 2>&1; then
    echo "Missing prerequisite: $bin" >&2
    exit 1
  fi
done

python3 - <<'PY'
import sys
if sys.version_info < (3, 10):
    raise SystemExit("OpenMontage requires Python 3.10+.")
PY

NODE_MAJOR="$(node -p 'Number(process.versions.node.split(".")[0])')"
if [ "$NODE_MAJOR" -lt 22 ]; then
  echo "OpenMontage requires Node.js 22.23.4+ (or supported newer 24.x/26.x patched releases)." >&2
  exit 1
fi

mkdir -p "$(dirname "$DEST")"
if [ -d "$DEST/.git" ]; then
  echo "OpenMontage checkout already exists: $DEST"
  echo "Update it manually after reviewing upstream changes; this script will not overwrite it."
else
  git clone --depth 1 "$REPO" "$DEST"
fi

cd "$DEST"
echo "Installing OpenMontage dependencies. This may take several minutes and requires internet access."
make setup

echo
echo "OpenMontage installed at: $DEST"
echo "Next: open that folder in your coding agent, read AGENT_GUIDE.md, then run the cinematic pipeline preflight."
echo "No API keys were created and no paid media generation was started."
