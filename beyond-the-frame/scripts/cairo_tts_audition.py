#!/usr/bin/env python3
"""Generate Egyptian Arabic Cairo-TTS audition takes and validate their WAV timing.

Audition only: no generated voice is ever marked approved automatically.
"""
from __future__ import annotations

import argparse
import json
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EPISODE = ROOT / "episodes" / "episode-001.json"
VOICE_IDS = (
    "mohamed", "ahmed", "ali", "omar", "youssef",
    "mostafa", "karim", "hassan", "tarek", "yehia",
)


def load_beats() -> list[dict]:
    data = json.loads(EPISODE.read_text(encoding="utf-8"))
    beats = sorted(data.get("beats", []), key=lambda beat: beat["time"][0])
    if len(beats) != 8:
        raise SystemExit("Expected exactly eight episode beats.")
    for beat in beats:
        if not str(beat.get("narration", "")).strip():
            raise SystemExit(f"Beat {beat.get('id')} has empty narration.")
        if not isinstance(beat.get("time"), list) or len(beat["time"]) != 2:
            raise SystemExit(f"Beat {beat.get('id')} has invalid timing.")
    return beats


def wav_info(path: Path) -> tuple[float, int]:
    with wave.open(str(path), "rb") as audio:
        frames = audio.getnframes()
        rate = audio.getframerate()
        channels = audio.getnchannels()
        if frames <= 0 or rate <= 0 or channels <= 0:
            raise SystemExit(f"Invalid WAV stream: {path}")
        return frames / rate, rate


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-dir", default="production/voice/episode-001")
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
    tts = CairoTTS.from_pretrained(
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
        "notice": "Generated files require human listening review; check model-weight terms before commercial use.",
    }

    for index, beat in enumerate(load_beats(), start=1):
        line = str(beat["narration"]).strip()
        slot_seconds = float(beat["time"][1] - beat["time"][0])
        target = speaker_dir / f"beat-{index:02d}.wav"

        # Cairo-TTS API: tts.save(text, output_path, voice=<preset id>).
        tts.save(line, str(target), voice=args.voice)
        if not target.is_file() or target.stat().st_size < 10_000:
            raise SystemExit(f"Cairo-TTS did not create a valid take: {target}")

        duration, sample_rate = wav_info(target)
        if sample_rate != 24000:
            raise SystemExit(f"Unexpected sample rate for {target}: {sample_rate} Hz")
        if duration > slot_seconds:
            raise SystemExit(
                f"beat-{index:02d} take is {duration:.2f}s but its caption slot is "
                f"{slot_seconds:.2f}s. Revise the line or audition a faster delivery; "
                "do not time-stretch blindly."
            )

        manifest["takes"].append({
            "beat": index,
            "text": line,
            "path": str(target),
            "duration_seconds": round(duration, 3),
            "slot_seconds": slot_seconds,
            "sample_rate_hz": sample_rate,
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
    print("AUDITION ONLY: files are in the production voice folder but remain blocked until a human reviewer approves them.")


if __name__ == "__main__":
    main()
