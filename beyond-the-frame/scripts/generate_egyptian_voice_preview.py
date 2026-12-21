#!/usr/bin/env python3
"""Generate a review-only Egyptian Arabic narration sample using the Apache-2.0 tiny-voca model.
Version: 1.0.1 — force a free TTS workflow validation run.
"""
import json
import os
import sys
from pathlib import Path

import soundfile as sf
from huggingface_hub import snapshot_download

ROOT = Path.cwd()
MODEL_DIR = Path("dist/egyptian-tts/model")
OUT_DIR = Path("dist/egyptian-tts")
OUT_DIR.mkdir(parents=True, exist_ok=True)

TEXT = (
    "في قلب الصحراء، بوصلة قديمة بدأت تشير لمكان مش موجود على أي خريطة. "
    "تحت الرمال، فيه بئر بيحفظ المستقبل. "
    "ولما المستكشف بص جواه، سمع صوته هو... بيحذّره من اللي لسه ما حصلش."
)
VOICE = os.getenv("EGYPTIAN_TTS_VOICE", "arzcs_male")
if VOICE not in {"arzcs_male", "arzcs_female"}:
    raise SystemExit("EGYPTIAN_TTS_VOICE must be arzcs_male or arzcs_female")

repo_dir = Path(snapshot_download(
    repo_id="oddadmix/tiny-voca-neural-egyptian-code-switching",
    local_dir=str(MODEL_DIR),
))
espeak_build = (repo_dir / "espeak-arz" / "build").resolve()
if not espeak_build.is_dir():
    raise SystemExit(f"Missing compiled Egyptian espeak-ng build: {espeak_build}")

os.environ["ARZ_ESPEAK_ROOT"] = str(espeak_build)
os.environ["DIZIONE_DATA"] = str((repo_dir / "phonemizer").resolve())
sys.path.insert(0, str(repo_dir / "code"))

import tiny_voca_neural as tvn  # noqa: E402

checkpoint = repo_dir / "tiny-voca-neural-egyptian-code-switching.pt"
model = tvn.load(str(checkpoint))
audio = tvn.speak(model, TEXT, VOICE, speed=0.98)
wav_path = OUT_DIR / "egyptian-narration-preview.wav"
sf.write(str(wav_path), audio, 24000)

report = {
    "status": "GENERATED_REVIEW_AUDIO",
    "model": "oddadmix/tiny-voca-neural-egyptian-code-switching",
    "license": "Apache-2.0 (model weights and Python code); bundled Egyptian espeak-ng fork is GPL-3.0",
    "voice": VOICE,
    "language": "Egyptian Arabic",
    "text": TEXT,
    "sample_rate": 24000,
    "commercial_clearance": "Not asserted; verify model/data and project-wide rights before commercial release.",
    "synthetic_voice_disclosure_required": True,
    "output": str(wav_path),
}
(OUT_DIR / "voice-preview-report.json").write_text(
    json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
)
print(f"VOICE_PREVIEW_OK {wav_path}")
