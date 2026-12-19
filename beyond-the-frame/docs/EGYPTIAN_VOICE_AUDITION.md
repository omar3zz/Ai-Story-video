# Egyptian narrator audition — Episode 01

## Default Colab route: no Hugging Face login

The previous Cairo-TTS notebook used a model identifier that returned HTTP 404. The current default audition path is Microsoft Edge Neural TTS through the community `edge-tts` client. It uses the Egyptian Arabic voice `ar-EG-ShakirNeural`, requires internet access, and does not require a Hugging Face account or token.

Open the Colab lab:

https://colab.research.google.com/github/omar3zz/Ai-Story-video/blob/beyond-the-frame/beyond-the-frame/colab/egyptian_voice_lab.ipynb

The notebook installs `edge-tts` and FFmpeg, generates eight WAV takes from `episodes/episode-001.json`, plays them in Colab, and exports a ZIP. The generated `voice_review.json` remains `NEEDS_REVIEW`.

## Important usage and rights boundary

Edge TTS is an online service accessed through a community client. Free generation does not itself grant commercial-use rights or guarantee service availability. Do not treat Shakir Neural as cleared for monetized publication without checking the applicable Microsoft service terms. For a monetized release, use an original recording you own or a voice/model with explicit commercial rights.

VoiceTut-TTS is a newer Egyptian Arabic model with built-in voices, but its model card lists Apache-2.0 for the fine-tune while the base OmniVoice weights and audio tokenizer have separate terms. The current GGUF model card states the base OmniVoice weights are CC-BY-NC and the tokenizer has a separate community license. Do not use that stack for monetized production unless the complete dependency chain is separately cleared.

## Run locally

```bash
pip install edge-tts
python scripts/edge_egyptian_audition.py --out-dir production/voice/episode-001 --rate +0%
```

## Human review

1. Listen to all eight WAV takes on phone speakers and headphones.
2. Reject flat, metallic, clipped, rushed, or mispronounced delivery.
3. Confirm that each line fits its edit slot.
4. Keep `voice_review.json` at `NEEDS_REVIEW` until the reviewer has listened to every take.
5. Record the reviewer and usage-rights decision honestly. Never auto-approve generated audio.

## VoiceTut-TTS optional research route

VoiceTut-TTS can be evaluated separately for internal/non-commercial testing using its official README and model card. Do not paste Hugging Face tokens into this project notebook for the default Edge TTS route.

Official references:
- https://github.com/MohammedAly22/VoiceTuT-TTS
- https://huggingface.co/mohammedaly22/VoiceTut-TTS
- https://huggingface.co/mohammedaly22/VoiceTut-TTS-GGUF

## Main episode route — seven scenes, full Egyptian dialogue

The main episode has its own separate audition lab and voice script; it is not the 30-second teaser notebook.

Open the main-episode Colab lab:
https://colab.research.google.com/github/omar3zz/Ai-Story-video/blob/beyond-the-frame/beyond-the-frame/colab/main_episode_egyptian_voice_lab.ipynb

It generates seven scene WAV files from `episodes/episode-001-main-voice-script.json`. Narrator, Explorer, statue and whisper cues use one Egyptian male voice with restrained rate/pitch variation for audition. The result is intentionally marked `AUDITION_ONLY`; `voice_review.json` remains `NEEDS_REVIEW` and commercial-use rights remain false until independently evidenced.

The main episode assembler expects the seven reviewed scene WAVs under `production/voice/episode-001-main/Shakir/`, plus a named reviewer and evidence of rights clearance. It checks each scene's duration against its edit slot and verifies stereo 48kHz WAV format before assembly.
