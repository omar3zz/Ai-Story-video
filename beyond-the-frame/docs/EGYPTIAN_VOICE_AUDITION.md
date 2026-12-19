# Egyptian narrator audition — Episode 01

## Current production route

The supported audition route is the CPU-first Cairo-TTS Colab notebook:

https://colab.research.google.com/github/omar3zz/Ai-Story-video/blob/beyond-the-frame/beyond-the-frame/colab/egyptian_voice_lab.ipynb

It compares the male presets `ahmed`, `mohamed`, and `tarek`, then generates eight separate WAV takes from the canonical Episode 01 JSON.

Run from the repository's `beyond-the-frame` directory:

```bash
pip install "cairo-tts==0.2.0"
python scripts/cairo_tts_audition.py --voice ahmed --device cpu
```

Try `mohamed` or `tarek` after listening to the first audition. Optional CPU quantization:

```bash
python scripts/cairo_tts_audition.py --voice ahmed --device cpu --quantize
```

The script writes to `production/voice/episode-001/CairoTTS_<voice>/`, creates `audition_manifest.json`, and writes `voice_review.json` with `status: NEEDS_REVIEW`. Running a new audition resets the review file to NEEDS_REVIEW; this is intentional.

## Human review is mandatory

1. Listen to all eight takes on phone speakers and headphones.
2. Reject metallic, flat, rushed, clipped or mispronounced delivery.
3. Confirm that each line fits its shot slot without cutting the final word.
4. Compare the three male presets; do not choose based on speed alone.
5. Only after the full audition is accepted, edit `production/voice/episode-001/voice_review.json`:
   - set `status` to `APPROVED`
   - keep `selected_speaker` exactly as `CairoTTS_ahmed`, `CairoTTS_mohamed`, or `CairoTTS_tarek`
   - fill `reviewer` with the real name/role of the person who listened
   - record any pronunciation or timing notes
6. Keep the selected speaker's eight WAV files in the matching folder. Do not approve a generated manifest without listening.

The renderer and creative preflight remain fail-closed until this review is explicit and all eight approved takes pass timing/media checks.

## Current short-form narration

The source of truth is `episodes/episode-001.json`. The current 30-second narration is deliberately concise so the delivery can breathe inside the storyboard slots. Do not restore older, longer lines without re-running the timing audition.

## Commercial-use and privacy gate

Cairo-TTS package code is described as MIT, but model weights and preset voice terms may differ. Check the exact model card, NOTICE and upstream terms before monetized/public release. Do not assume preset voices are cleared for commercial use. Do not clone a real person's voice without their explicit permission. If the licence is not suitable, treat the audition as internal evaluation only and choose a properly licensed voice or an original human recording.

## Optional online alternative

Microsoft Edge TTS's `ar-EG-ShakirNeural` can be auditioned with `scripts/edge_egyptian_audition.py`. It requires internet access and depends on an upstream service; it is not an offline model or a guaranteed commercial API. It also requires the same human listening review and licence/terms check. Never silently switch to it as a production fallback.
