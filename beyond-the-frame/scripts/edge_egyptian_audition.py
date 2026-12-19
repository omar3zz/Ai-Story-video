#!/usr/bin/env python3
"""Free online Egyptian Arabic audition using Microsoft's Edge Neural voice.

This is an audition/export path, not an offline model or a guaranteed SLA.
It requires internet access and the third-party edge-tts Python package.
Generated takes remain unapproved until a human listens and records review.
"""
from __future__ import annotations
import argparse
import asyncio
import json
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EPISODE = ROOT / "episodes" / "episode-001.json"
VOICE = "ar-EG-ShakirNeural"
SPEAKER = "Shakir"


def narration_lines() -> list[str]:
    data = json.loads(EPISODE.read_text(encoding="utf-8"))
    beats = sorted(data.get("beats", []), key=lambda beat: beat["time"][0])
    lines = [str(beat.get("narration", "")).strip() for beat in beats]
    if len(lines) != 8 or any(not line for line in lines):
        raise SystemExit("Expected exactly eight non-empty Egyptian Arabic narration beats.")
    return lines


async def synthesize(text: str, target: Path, rate: str) -> None:
    import edge_tts
    task = edge_tts.Communicate(text=text, voice=VOICE, rate=rate)
    await task.save(str(target))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-dir", default="artifacts/edge-egyptian-audition")
    parser.add_argument("--rate", default="+0%", help="Edge TTS rate, e.g. -4%%, +0%%, +3%%")
    args = parser.parse_args()
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise SystemExit("FFmpeg is required to normalize audition takes to WAV.")
    try:
        import edge_tts  # noqa: F401
    except ImportError as exc:
        raise SystemExit("Install the free Python client first: pip install edge-tts") from exc

    out = Path(args.out_dir)
    speaker_dir = out / SPEAKER
    speaker_dir.mkdir(parents=True, exist_ok=True)
    lines = narration_lines()
    manifest = {
        "status": "AUDITION_ONLY",
        "provider": "Microsoft Edge Neural TTS via edge-tts community client",
        "voice": VOICE,
        "speaker": SPEAKER,
        "rate": args.rate,
        "locale": "ar-EG",
        "takes": [],
        "notice": "Online service; availability and terms may change. Human listening approval required.",
    }
    for index, line in enumerate(lines, start=1):
        mp3 = speaker_dir / f"beat-{index:02d}.mp3"
        wav = speaker_dir / f"beat-{index:02d}.wav"
        asyncio.run(synthesize(line, mp3, args.rate))
        subprocess.run(
            [ffmpeg, "-y", "-i", str(mp3), "-ar", "48000", "-ac", "2",
             "-c:a", "pcm_s16le", str(wav)],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        manifest["takes"].append({"beat": index, "text": line, "mp3": str(mp3), "wav": str(wav)})
    (out / "audition_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    review = {
        "status": "NEEDS_REVIEW",
        "selected_speaker": SPEAKER,
        "selected_speed": args.rate,
        "reviewer": "",
        "notes": "Listen to all eight Shakir takes on phone speakers and headphones. Reject flat, metallic, clipped or mispronounced delivery. Do not mark APPROVED until reviewed.",
    }
    (out / "voice_review.json").write_text(
        json.dumps(review, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"Created {len(lines)} Egyptian Arabic Shakir audition takes in {speaker_dir}")
    print("AUDITION ONLY: copy WAVs and the review file into production/voice/episode-001 only after listening.")


if __name__ == "__main__":
    main()
