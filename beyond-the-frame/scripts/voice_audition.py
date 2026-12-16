#!/usr/bin/env python3
"""Render phrase-sized Egyptian Arabic voice audition takes with VoiceTut-TTS.

Run in a Colab GPU runtime after installing the upstream dependencies.
This script intentionally renders two candidate voices; it does not choose one.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path

LINES = [
    "البوصلة دي كانت مدفونة من سنين… بس أول ما لمسها، الإبرة ما دارتش للشمال.",
    "دارت ناحيته هو… وبعدها الأرض تحت رجله بدأت تنوّر.",
    "كان المفروض يجري… لكنه قرّب إيده أكتر.",
    "في ثانية، الرمل اتشقّ… والصحراء اختفت من حواليه.",
    "لقى نفسه في ممر أسود… وكل كرة نور فيه كانت بتتحرك كأنها بتراقبه.",
    "بس اللي جمّده مكانه… إن التماثيل على الجانبين كانت شبهه.",
    "آخر تمثال فتح عينه… وقال له: اتأخرت.",
    "مين اللي وصل قبله؟",
]
SPEAKERS = ("Mohammed", "Ahmed")

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-dir", default="artifacts/voice-audition")
    parser.add_argument("--speed", type=float, default=1.0)
    parser.add_argument("--num-step", type=int, default=32)
    args = parser.parse_args()
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)

    try:
        from voicetut_tts import VoiceTutTTS
    except Exception as exc:
        raise SystemExit(
            "VoiceTut-TTS is not installed. Use the documented Colab GPU setup; "
            "do not silently fall back to a low-quality narrator."
        ) from exc

    model = VoiceTutTTS.from_pretrained("mohammedaly22/VoiceTut-TTS")
    manifest = {
        "model": "mohammedaly22/VoiceTut-TTS",
        "sample_rate_hz": 24000,
        "speed": args.speed,
        "num_step": args.num_step,
        "status": "AUDITION_ONLY",
        "takes": [],
    }
    for speaker in SPEAKERS:
        speaker_dir = out / speaker
        speaker_dir.mkdir(parents=True, exist_ok=True)
        for index, line in enumerate(LINES, start=1):
            target = speaker_dir / f"beat-{index:02d}.wav"
            model.synthesize(
                line,
                speaker=speaker,
                speed=args.speed,
                num_step=args.num_step,
                output=str(target),
            )
            manifest["takes"].append({
                "speaker": speaker,
                "beat": index,
                "text": line,
                "path": str(target),
            })
    (out / "audition_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    review = {
        "status": "NEEDS_REVIEW",
        "selected_speaker": None,
        "selected_speed": args.speed,
        "notes": "Listen to all takes; reject metallic, flat, clipped or mispronounced speech.",
    }
    (out / "voice_review.json").write_text(
        json.dumps(review, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"Rendered {len(manifest['takes'])} audition takes into {out}")

if __name__ == "__main__":
    main()
