#!/usr/bin/env python3
"""Generate Egyptian Shakir Neural audition takes; no automatic approval or rights claim."""
from __future__ import annotations
import argparse, asyncio, json, shutil, subprocess, wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EPISODE = ROOT / "episodes" / "episode-001.json"
VOICE = "ar-EG-ShakirNeural"
SPEAKER = "Shakir"

def load_beats():
    data = json.loads(EPISODE.read_text(encoding="utf-8"))
    beats = sorted(data.get("beats", []), key=lambda beat: beat["time"][0])
    if len(beats) != 8:
        raise SystemExit("Expected exactly eight Egyptian Arabic teaser beats.")
    for beat in beats:
        if not str(beat.get("narration", "")).strip():
            raise SystemExit(f"Beat {beat.get('id')} has empty narration.")
    return beats

async def synthesize(text, target, rate):
    import edge_tts
    await edge_tts.Communicate(text=text, voice=VOICE, rate=rate).save(str(target))

def wav_duration(path):
    with wave.open(str(path), "rb") as audio:
        rate = audio.getframerate()
        frames = audio.getnframes()
        if rate <= 0 or frames <= 0 or audio.getnchannels() <= 0:
            raise SystemExit(f"Invalid WAV output: {path}")
        return frames / rate, rate

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-dir", default="artifacts/edge-egyptian-audition")
    parser.add_argument("--rate", default="+0%", help="Edge TTS rate, e.g. -4% or +3%")
    args = parser.parse_args()
    ffmpeg = shutil.which('ffmpeg')
    if not ffmpeg:
        raise SystemExit("FFmpeg is required. In Colab, install it with apt-get.")
    try:
        import edge_tts  # noqa: F401
    except ImportError as exc:
        raise SystemExit("Install the free community client: pip install edge-tts") from exc
    out = Path(args.out_dir)
    speaker_dir = out / SPEAKER
    speaker_dir.mkdir(parents=True, exist_ok=True)
    beats = load_beats()
    manifest = {
        "status": "AUDITION_ONLY",
        "provider": "Microsoft Edge Neural TTS via edge-tts community client",
        "voice": VOICE, "speaker": SPEAKER, "rate": args.rate, "locale": "ar-EG",
        "sample_rate_hz": 48000, "takes": [],
        "notice": "Online service; free access does not establish commercial-use rights. Verify applicable terms before publication.",
    }
    for index, beat in enumerate(beats, start=1):
        line = str(beat["narration"]).strip()
        slot = float(beat["time"][1]) - float(beat["time"][0])
        mp3 = speaker_dir / f"beat-{index:02d}.mp3"
        wav = speaker_dir / f"beat-{index:02d}.wav"
        asyncio.run(synthesize(line, mp3, args.rate))
        subprocess.run([ffmpeg, '-y', '-i', str(mp3), '-ar', '48000', '-ac', '2', '-c:a', 'pcm_s16le', str(wav)], check=True)
        duration, sample_rate = wav_duration(wav)
        if sample_rate != 48000:
            raise SystemExit(f"Unexpected sample rate for {wav}: {sample_rate}")
        if duration > slot:
            raise SystemExit(f"beat-{index:02d} is {duration:.2f}s but the edit slot is {slot:.2f}s. Try a faster rate or shorten the line; do not time-stretch blindly.")
        manifest["takes"].append({"beat": index, "text": line, "mp3": str(mp3), "wav": str(wav), "duration_seconds": round(duration, 3), "slot_seconds": slot, "sample_rate_hz": sample_rate})
    (out / "audition_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    review = {
        "status": "NEEDS_REVIEW", "selected_speaker": SPEAKER, "selected_speed": args.rate,
        "reviewer": "", "usage_rights": {"commercial_use_cleared": False, "evidence": ""},
        "notes": "Listen to all eight takes. Do not approve until human listening review and usage-rights verification are complete.",
    }
    (out / "voice_review.json").write_text(json.dumps(review, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Created {len(manifest['takes'])} Egyptian Arabic audition takes in {speaker_dir}")
    print("AUDITION ONLY — rights are unverified and review remains NEEDS_REVIEW.")

if __name__ == "__main__":
    main()
