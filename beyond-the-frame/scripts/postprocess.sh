#!/usr/bin/env bash
set -euo pipefail

INPUT="${1:-out/episode-001.mp4}"
OUTPUT="${2:-out/episode-001-final.mp4}"
AUDIO="${3:-}"

if ! command -v ffmpeg >/dev/null 2>&1; then
  echo "FFmpeg is required. Install it and ensure it is available on PATH." >&2
  exit 1
fi
if [[ ! -f "$INPUT" ]]; then
  echo "Input video not found: $INPUT" >&2
  exit 1
fi

mkdir -p "$(dirname "$OUTPUT")"
if [[ -n "$AUDIO" ]]; then
  if [[ ! -f "$AUDIO" ]]; then
    echo "Audio file not found: $AUDIO" >&2
    exit 1
  fi
  ffmpeg -y -i "$INPUT" -i "$AUDIO" \
    -map 0:v:0 -map 1:a:0 \
    -c:v copy -c:a aac -b:a 192k -af "loudnorm=I=-16:TP=-1.5:LRA=11" \
    -shortest -movflags +faststart "$OUTPUT"
else
  ffmpeg -y -i "$INPUT" -c:v copy -movflags +faststart "$OUTPUT"
fi

echo "Created: $OUTPUT"
