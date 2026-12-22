#!/usr/bin/env python3
"""Assemble only human-approved VoiceTut-TTS audition takes; never synthesize a fallback."""
import json
import shutil
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VOICE_ROOT = ROOT / "production" / "voice" / "episode-001"
REVIEW = ROOT / "production" / "voice_review.json"
BEATS = 8


def run(command):
    subprocess.run(command, check=True)


def main():
    output = Path(sys.argv[1] if len(sys.argv) > 1 else "out/narration-mix.mp3")
    output.parent.mkdir(parents=True, exist_ok=True)
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise SystemExit("FFmpeg is required to assemble the approved voice takes.")
    if not REVIEW.is_file():
        raise SystemExit("production/voice_review.json is missing. Run the documented audition and obtain human approval first.")

    review = json.loads(REVIEW.read_text(encoding="utf-8"))
    if review.get("status") != "APPROVED" or not str(review.get("reviewer", "")).strip():
        raise SystemExit("Voice review is not explicitly approved for production by a named reviewer.")
    rights = review.get("usage_rights", {})
    if rights.get("commercial_use_cleared") is not True or not str(rights.get("evidence", "")).strip():
        raise SystemExit("Commercial-use rights are not explicitly cleared with evidence. Use an owned recording or verify the complete voice-service/model terms before release.")
    speaker = review.get("selected_speaker")
    if speaker not in ("Mohammed", "Ahmed", "Shakir", "CairoTTS_mohamed", "CairoTTS_ahmed", "CairoTTS_ali", "CairoTTS_omar", "CairoTTS_youssef", "CairoTTS_mostafa", "CairoTTS_karim", "CairoTTS_hassan", "CairoTTS_tarek", "CairoTTS_yehia"):
        raise SystemExit("Select a reviewed VoiceTut, Shakir, or Cairo-TTS speaker.")

    with tempfile.TemporaryDirectory(prefix="btf-voice-") as tmp:
        tmpdir = Path(tmp)
        concat_items = []
        for index in range(1, BEATS + 1):
            source = VOICE_ROOT / speaker / f"beat-{index:02d}.wav"
            if not source.is_file() or source.stat().st_size < 10_000:
                raise SystemExit(f"Approved voice take is missing: {source}")
            normalized = tmpdir / f"voice-{index:02d}.wav"
            run([ffmpeg, "-y", "-i", str(source), "-ar", "48000", "-ac", "2",
                 "-c:a", "pcm_s16le", str(normalized)])
            concat_items.append(normalized)
            if index < BEATS:
                silence = tmpdir / f"pause-{index:02d}.wav"
                run([ffmpeg, "-y", "-f", "lavfi", "-i",
                     "anullsrc=channel_layout=stereo:sample_rate=48000",
                     "-t", "0.28", "-c:a", "pcm_s16le", str(silence)])
                concat_items.append(silence)

        listing = tmpdir / "concat.txt"
        listing.write_text("".join("file '" + str(p).replace("'", "'\\''") + "'\n" for p in concat_items), encoding="utf-8")
        run([ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", str(listing),
             "-af", "apad=pad_dur=30,atrim=0:30,loudnorm=I=-16:TP=-1.5:LRA=11",
             "-ar", "48000", "-b:a", "192k", str(output)])

    print(f"Approved Egyptian voice assembled: speaker={speaker}, output={output}, bytes={output.stat().st_size}")


if __name__ == "__main__":
    main()
