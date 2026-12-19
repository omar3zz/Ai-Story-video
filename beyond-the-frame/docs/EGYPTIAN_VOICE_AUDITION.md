# Egyptian narrator audition — Episode 01

This is an optional GPU/Colab audition, not a GitHub Actions job. VoiceTut-TTS is Egyptian-Arabic fine-tuned and its upstream README documents a Python API, built-in speakers, sentence streaming, and speed/step controls. Upstream performance figures are measured on an NVIDIA T4; they are not a guarantee for CPU-only CI.

## Install in a Colab GPU runtime

    pip install torch --index-url https://download.pytorch.org/whl/cu121
    pip install git+https://github.com/k2-fsa/OmniVoice.git
    pip install voicetut-tts

Use a GPU runtime when available. Do not install or run this heavyweight model in a normal GitHub-hosted CPU runner.

## Run

    python scripts/voice_audition.py --out-dir artifacts/voice-audition

The script creates Mohammed/ and Ahmed/ folders containing sentence-sized WAV takes, plus audition_manifest.json with exact text, voice, speed and output paths.

Listen to the takes and choose a voice in voice_review.json. Do not silently accept the first voice. If Colab has no compatible GPU or model download is unavailable, mark the voice stage BLOCKED; do not fall back to robotic eSpeak/gTTS.

## Direction rules

- Egyptian colloquial delivery, like a friend telling a strange incident—not a news bulletin or formal documentary announcer.
- Keep clauses short. Put the reveal at the end of a sentence; do not flatten every line into the same cadence.
- Render each beat separately so the editor can create real pauses before the reveal and trim breaths naturally.
- Use speed 0.96–1.02 for the dramatic baseline; audition speed 1.0 first. Do not slow the whole narration to fake emotion.
- Keep music below speech and use silence strategically before the line «اتأخرت».
- Never add SSML or emotional tags unless the selected model/API explicitly supports them.

## Episode 01 audition text

1. البوصلة دي كانت مدفونة من سنين… بس أول ما لمسها، الإبرة ما دارتش للشمال.
2. دارت ناحيته هو… وبعدها الأرض تحت رجله بدأت تنوّر.
3. كان المفروض يجري… لكنه قرّب إيده أكتر.
4. في ثانية، الرمل اتشقّ… والصحراء اختفت من حواليه.
5. لقى نفسه في ممر أسود… وكل كرة نور فيه كانت بتتحرك كأنها بتراقبه.
6. بس اللي جمّده مكانه… إن التماثيل على الجانبين كانت شبهه.
7. آخر تمثال فتح عينه… وقال له: اتأخرت.
8. مين اللي وصل قبله؟

The narration is a draft; the writer/editor may revise it after a timing pass. Do not add generic filler or explain the visual twice.

## Review file

Create voice_review.json after audition with status NEEDS_REVIEW, selected_speaker null, selected_speed 1.0, reviewer empty, and notes asking the reviewer to listen on phone speakers and headphones and reject metallic, flat, clipped or mispronounced takes.

After the audition is reviewed, copy only the selected speaker's eight WAV takes into `production/voice/episode-001/<Speaker>/` and place the review file at `production/voice/episode-001/voice_review.json`. Set status to APPROVED, selected_speaker to Mohammed or Ahmed, and reviewer to the name/role of the person who listened. Do not approve a voice based only on a generated manifest. Each take must fit its corresponding storyboard slot; CI blocks any line that would be clipped or run into the next caption.

Only set status to APPROVED after the chosen voice has been auditioned end-to-end. This review is an explicit quality gate, not a fake automated score.


## Free online fallback audition — Egyptian male voice

A lighter alternative to the GPU-only VoiceTut-TTS audition is Microsoft's Egyptian Arabic male neural voice through the community `edge-tts` client. The voice ID is `ar-EG-ShakirNeural`; it is online, not an offline model, and availability/terms can change. The female Egyptian voice `ar-EG-SalmaNeural` is also listed, but the current character direction defaults to a male narrator. Voice inventory references: Microsoft Edge voice list mirror and current voice catalog.

Install:
```bash
pip install edge-tts
```

Generate eight audition lines from the episode JSON:
```bash
python scripts/edge_egyptian_audition.py --out-dir artifacts/edge-egyptian-audition --rate=-4%
```

The script writes MP3 and normalized WAV takes plus a manifest and a `NEEDS_REVIEW` file. Try `--rate=+0%` if -4% feels too slow. This is an online convenience path and may stop working if the upstream service changes; it is not a guaranteed free commercial API. Listen to all eight takes before approval. To use the takes, copy the eight WAV files into `production/voice/episode-001/Shakir/`, copy `voice_review.json` into `production/voice/episode-001/`, and set `status` to `APPROVED` only after listening and fill in the reviewer. The episode build still fails closed until that review is complete.
