#!/usr/bin/env python3
"""Generate narration from the canonical episode manifest using Edge TTS.

The episode JSON is the single source of truth: this script must not carry a
second, stale narration draft. Voice output is still provisional until audition.
"""
import asyncio
import json
import os
import sys
from pathlib import Path
import edge_tts

VOICE = os.getenv("TTS_VOICE", "ar-EG-ShakirNeural")
RATE = os.getenv("TTS_RATE", "-10%")
PITCH = os.getenv("TTS_PITCH", "-2Hz")


def load_narration(manifest: Path) -> str:
    data = json.loads(manifest.read_text(encoding="utf-8"))
    beats = data.get("beats", [])
    if not beats:
        raise ValueError(f"No story beats found in {manifest}")
    ordered = sorted(beats, key=lambda beat: beat["time"][0])
    lines = [str(beat["narration"]).strip() for beat in ordered]
    if any(not line for line in lines):
        raise ValueError("Every story beat must have narration before voice generation")
    return " ... ".join(lines)


async def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "out/narration.mp3")
    manifest = (
        Path(sys.argv[2]) if len(sys.argv) > 2
        else Path(__file__).resolve().parents[1] / "episodes" / "episode-001.json"
    )
    text = load_narration(manifest)
    out.parent.mkdir(parents=True, exist_ok=True)
    communicate = edge_tts.Communicate(
        text, VOICE, rate=RATE, pitch=PITCH, volume="+0%"
    )
    await communicate.save(str(out))
    print(
        f"voice={VOICE} rate={RATE} pitch={PITCH} "
        f"output={out} bytes={out.stat().st_size} beats={text.count(' ... ') + 1}"
    )


if __name__ == "__main__":
    asyncio.run(main())
