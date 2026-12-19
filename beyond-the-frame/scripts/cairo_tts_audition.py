#!/usr/bin/env python3
"""Generate Egyptian Arabic audition takes with Cairo-TTS (CPU-first).

This is an audition path only. It never marks a voice approved automatically.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EPISODE = ROOT / "episodes" / "episode-001.json"
VOICE_IDS = (
    "mohamed", "ahmed", "ali", "omar", "youssef",
    "mostafa", "karim", "hassan", "tarek", "yehia",
)


def load_lines() -> list[str]:
    data = json.loads(EPISODE.read_text(encoding="utf-8"))
    beats = sorted(data.get("beats", []), key=lambda beat: beat["time"][0])
    lines = [str(beat.get("narration", "")).strip() for beat in beats]
    if len(lines) != 8 or any(not line for line in lines):
        raise SystemExit("Expected exactly eight non-empty Egyptian Arabic narration beats.")
    return lines


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-dir", default="artifacts/cairo-tts-audition")
    parser.add_argument("--voice", choices=VOICE_IDS, default="ahmed")
    parser.add_argument("--device", choices=("cpu", "cuda", "auto"), default="cpu")
    parser.add_argument("--quantize", action="store_true",
                        help="Enable the package's optional int8 CPU quantization.")
    args = parser.parse_args()

    try:
        from cairo_tts import CairoTTS
    except ImportError as exc:
        raise SystemExit('Install with: pip install "cairo-tts==0.2.0"') from exc

    print(f"Loading Cairo-TTS on {args.device}; first run downloads model weights.")
    model = CairoTTS.from_pretrained(
        "mohammedaly22/Cairo-TTS",
        device=args.device,
        quantize=args.quantize,
    )
    out = Path(args.out_dir)
    speaker = f"CairoTTS_{args.voice}"
    speaker_dir = out / speaker
    speaker_dir.mkdir(parents=True, exist_ok=True)

    manifest = {
        "status": "AUDITION_ONLY",
        "provider": "Cairo-TTS",
        "model": "mohammedaly22/Cairo-TTS",
        "package_version": "0.2.0",
        "device": args.device,
        "quantize": args.quantize,
        "voice_id": args.voice,
        "speaker_folder": speaker,
        "sample_rate_hz": 24000,
        "takes": [],
        "notice": "Generated files require human listening review; package/model terms must be checked before commercial use.",
    }
    for index, line in enumerate(load_lines(), start=1):
        target = speaker_dir / f"beat-{index:02d}.wav"
        model.save(line, str(target), voice=args.voice)
        if not target.is_file() or target.stat().st_size < 10_000:
            raise SystemExit(f"Cairo-TTS did not create a valid take: {target}")
        manifest["takes"].append({
            "beat": index,
            "text": line,
            "path": str(target),
        })

    (out / "audition_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    review = {
        "status": "NEEDS_REVIEW",
        "provider": "Cairo-TTS",
        "selected_speaker": speaker,
        "selected_speed": "model-default",
        "reviewer": "",
        "notes": "Listen to all eight takes on phone speakers and headphones. Reject metallic, flat, clipped, rushed or mispronounced delivery. Do not approve based on generation success alone.",
    }
    (out / "voice_review.json").write_text(
        json.dumps(review, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"Created {len(manifest['takes'])} Cairo-TTS Egyptian Arabic audition WAVs in {speaker_dir}")
    print("AUDITION ONLY: human review is required before copying into production/voice/episode-001.")


if __name__ == "__main__":
    main()
