#!/usr/bin/env python3
"""Fail-closed creative/technical preflight for Beyond the Frame episodes.

This does not pretend to judge acting or story quality automatically. It checks
objective prerequisites and marks the render blocked until real scene assets and
a voice audition decision are present.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EPISODE = ROOT / "episodes" / "episode-001.json"
ASSET_ROOT = ROOT / "public" / "episode-001"
REQUIRED_ASSETS = ("traveler_reference.png", "compass_reference.png",
                   "shot-01.mp4", "shot-02.mp4")

def fail(message):
    print(f"BLOCKED: {message}")
    return False

def main():
    data = json.loads(EPISODE.read_text(encoding="utf-8"))
    errors = []
    if data.get("format", {}).get("aspect_ratio") != "9:16":
        errors.append("episode must be vertical 9:16")
    beats = data.get("beats", [])
    if len(beats) < 5:
        errors.append("at least five causal story beats are required")
    previous_end = 0
    for beat in beats:
        start, end = beat.get("time", [None, None])
        if not isinstance(start, (int, float)) or not isinstance(end, (int, float)):
            errors.append(f"{beat.get('id', 'unknown')}: missing numeric time range")
            continue
        if start < previous_end or end <= start:
            errors.append(f"{beat.get('id', 'unknown')}: overlapping or invalid timing")
        previous_end = end
        if not beat.get("narration", "").strip():
            errors.append(f"{beat.get('id', 'unknown')}: narration is empty")
        if not beat.get("shot", "").strip():
            errors.append(f"{beat.get('id', 'unknown')}: shot action is empty")
    if previous_end > data.get("format", {}).get("target_duration_seconds", 0):
        errors.append("beat timings exceed target runtime")

    missing = [name for name in REQUIRED_ASSETS if not (ASSET_ROOT / name).is_file()]
    if missing:
        errors.append("cinematic assets missing: " + ", ".join(missing))
    if data.get("creative_status") != "APPROVED_FOR_RENDER":
        errors.append("story has not passed creative review (creative_status != APPROVED_FOR_RENDER)")
    if not data.get("voice_review", {}).get("approved", False):
        errors.append("voice audition has not been approved by a reviewer")

    if errors:
        print("CREATIVE PREFLIGHT: BLOCKED")
        for item in errors:
            print(f"- {item}")
        print("No final MP4 will be produced. This is intentional: do not publish placeholders.")
        output = __import__("os").environ.get("GITHUB_OUTPUT")
        if output:
            with open(output, "a", encoding="utf-8") as handle:
                handle.write("ready=false\\n")
        return 0

    print("CREATIVE PREFLIGHT: prerequisites present; technical render may proceed.")
    output = __import__("os").environ.get("GITHUB_OUTPUT")
    if output:
        with open(output, "a", encoding="utf-8") as handle:
            handle.write("ready=true\\n")
    return 0

if __name__ == "__main__":
    sys.exit(main())
