# Egyptian voice audition — Beyond the Frame

## Preferred free CPU candidate: Tiny-Voca Egyptian male voice

The project now has a CPU-friendly Egyptian Arabic model route:

- Model: `oddadmix/tiny-voca-neural-egyptian-code-switching`
- Voice: `arzcs_male`
- Model card declares Apache-2.0 for weights and Python code.
- Bundled Cairene `espeak-ng` fork is GPL-3.0; retain its notices and source when redistributing the software bundle.
- Small model (~23MB) and designed to run on CPU.

Open the Colab lab:

https://colab.research.google.com/github/omar3zz/Ai-Story-video/blob/beyond-the-frame/beyond-the-frame/colab/tiny_voca_egyptian_voice_lab.ipynb

The notebook builds the included Cairene phonemizer, pins the model revision at download time, creates seven 48kHz stereo scene WAVs, plays them in Colab and exports a ZIP. It also creates line-timed Arabic and English dialogue subtitle files.

The automated GitHub audition workflow is here:

https://github.com/omar3zz/Ai-Story-video/actions/workflows/main-voice-tiny-voca.yml

It uploads an audition artifact only. It never approves the voice or commercial rights.

## Rights and release boundary

The Tiny-Voca model card declares Apache-2.0 for weights/code, but the project still records commercial-use approval as false until the exact model revision, dataset provenance, Apache notice, GPL-3.0 phonemizer obligations and generated-output terms are reviewed. Do not change `commercial_use_cleared` to true without actual evidence.

## Quick audition-only comparator: Edge TTS

The main episode also has an Edge-TTS Shakir Neural audition route:

https://colab.research.google.com/github/omar3zz/Ai-Story-video/blob/beyond-the-frame/beyond-the-frame/colab/main_episode_egyptian_voice_lab.ipynb

Edge TTS is an unofficial client for Microsoft's online Read Aloud service. The open-source client license does not grant commercial rights to Microsoft's service or output. Use it for private audition/comparison only; do not publish or monetize its generated audio without written permission.

## VoiceTut-TTS research note

VoiceTut-TTS is Egyptian-first and advertises multiple built-in male voices. Its model card declares Apache-2.0, but it is fine-tuned from OmniVoice; the upstream OmniVoice pretrained checkpoint is stated to be CC-BY-NC, and the audio tokenizer has separate terms. Do not assume the fine-tune is commercially cleared without explicit confirmation from the model author.

Official references:
- https://github.com/MohammedAly22/VoiceTuT-TTS
- https://huggingface.co/mohammedaly22/VoiceTut-TTS
- https://huggingface.co/k2-fsa/OmniVoice

## Human review before production

1. Listen to all seven WAV scene takes on phone speakers and headphones.
2. Reject robotic pacing, clipped syllables, metallic artifacts or mispronunciation.
3. Confirm every line fits its scene slot and matches the script.
4. Review all 30 Arabic and English subtitle cues against the WAVs.
5. Keep `voice_review.json` at `NEEDS_REVIEW` until the complete audition and rights evidence are reviewed by a named human reviewer.

The production assembler accepts only seven reviewed WAVs under `production/voice/episode-001-main/TinyVoca_Male/` (or another selected speaker folder), a named reviewer, and evidence of commercial-use clearance. It normalizes the final mix and checks each take against its scene duration.


## Hash-bound voice review

The main voice assembler now requires a named reviewer, review date, and the exact SHA-256 of every approved WAV take. A sample review structure is:

```json
{
  "status": "APPROVED",
  "selected_speaker": "TinyVoca_Male",
  "reviewer": "actual reviewer",
  "reviewed_at": "YYYY-MM-DD",
  "approved_takes": {
    "scene-01": { "sha256": "exact scene-01 WAV hash" },
    "scene-02": { "sha256": "exact scene-02 WAV hash" },
    "scene-03": { "sha256": "exact scene-03 WAV hash" },
    "scene-04": { "sha256": "exact scene-04 WAV hash" },
    "scene-05": { "sha256": "exact scene-05 WAV hash" },
    "scene-06": { "sha256": "exact scene-06 WAV hash" },
    "scene-07": { "sha256": "exact scene-07 WAV hash" }
  },
  "usage_rights": {
    "commercial_use_cleared": false,
    "evidence": ""
  }
}
```

The GitHub workflow imports only audition WAVs and their manifest. It preserves any existing `voice_review.json`; a changed WAV hash invalidates the old approval. Audio-quality approval and commercial-use clearance are separate decisions. Never set `commercial_use_cleared` to true without evidence.
