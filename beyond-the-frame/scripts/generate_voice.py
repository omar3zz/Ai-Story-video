#!/usr/bin/env python3
"""Generate free neural Egyptian Arabic narration using the public Edge TTS endpoint.

No API key is required. This is an online free endpoint, not an offline model;
network/service availability can change. The workflow never falls back silently
to robotic eSpeak if neural narration fails.
"""
import asyncio
import os
import sys
from pathlib import Path
import edge_tts

TEXT = (
    "كان فاكر إنها مجرد بوصلة قديمة... "
    "لحد ما الإبرة بدأت تلف لوحدها. "
    "وفجأة، الرمل تحت إيده نور، وظهرت بوابة في نص الصحرا. "
    "مد إيده... وفي لحظة، اختفت الصحرا تمامًا. "
    "قدامه ممر غريب، وفي آخره باب أضخم من أي حاجة شافها. "
    "بس الغريب؟ إن البوصلة اختفت... والباب بدأ يفتح لوحده."
)
VOICE = os.getenv("TTS_VOICE", "ar-EG-ShakirNeural")
RATE = os.getenv("TTS_RATE", "-10%")
PITCH = os.getenv("TTS_PITCH", "-2Hz")

async def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "out/narration.mp3")
    out.parent.mkdir(parents=True, exist_ok=True)
    communicate = edge_tts.Communicate(
        TEXT, VOICE, rate=RATE, pitch=PITCH, volume="+0%"
    )
    await communicate.save(str(out))
    print(f"voice={VOICE} rate={RATE} pitch={PITCH} output={out} bytes={out.stat().st_size}")

if __name__ == "__main__":
    asyncio.run(main())
