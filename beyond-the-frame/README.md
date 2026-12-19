# Beyond the Frame — ما وراء اللقطة

A Remotion assembly project for Episode 01, **مفتاح الزمن الضائع**.

## Episode formats
- Short teaser: 1080×1920 portrait, 30 fps, 30 seconds, eight beats.
- Main YouTube episode: 1920×1080 landscape, 30 fps, 235 seconds, seven scenes.
- Both formats use Egyptian Arabic audio and bilingual Arabic/English captions.
- The canonical Explorer character must remain visually consistent across every shot.

## Voice audition — fixed route
Open the no-token Colab lab:

https://colab.research.google.com/github/omar3zz/Ai-Story-video/blob/beyond-the-frame/beyond-the-frame/colab/egyptian_voice_lab.ipynb

The lab uses `edge-tts` with `ar-EG-ShakirNeural` to audition eight teaser lines. It does not require Hugging Face login or a token. Generated audio is audition-only and remains `NEEDS_REVIEW`.

**Commercial rights are a separate gate.** Free Edge TTS access does not establish monetization rights. The release pipeline now requires `usage_rights.commercial_use_cleared: true` and non-empty evidence in `voice_review.json`. For monetized publication, use an original recording you own or a model/service whose complete terms explicitly allow the intended use.

VoiceTut-TTS is an optional research comparison, not the default production voice. Its fine-tune card and its OmniVoice/audio-tokenizer dependencies have different license terms; the current GGUF card identifies non-commercial restrictions in the base dependency chain. Do not use that stack for monetized production without complete clearance.

## Release pipeline
1. Validate the episode JSON and timing.
2. Require a visually and motion-approved canonical Explorer asset.
3. Require all eight actual teaser clips (or seven main-episode clips), with timestamps and human review.
4. Require eight human-reviewed WAV takes and explicit commercial-use rights evidence.
5. Assemble the approved narration, render with Remotion, and validate the complete MP4 with FFprobe/FFmpeg.

Missing assets are reported as BLOCKED; no placeholder footage or synthetic approval is generated.

## Run locally
```bash
npm install
npm run check
npm run render:episode1
npm run render:episode1:main
```

See `docs/EGYPTIAN_VOICE_AUDITION.md`, `production/CHARACTER_IDENTITY_BIBLE.md`, and `production/CHARACTER_LOCK.md` for production requirements.
