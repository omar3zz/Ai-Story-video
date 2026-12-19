# Episode 001 — Production status

Updated: 2026-12-19

## Automated checks

- Code/manifest quality: passed on the latest verified code commit. See [quality run](https://github.com/omar3zz/Ai-Story-video/actions/runs/50435073982).
- Episode build/type-check workflow: passed. See [build run](https://github.com/omar3zz/Ai-Story-video/actions/runs/50435073987).
- Tiny-Voca Egyptian male audition: seven 48kHz stereo WAVs generated; exact SHA-256 values recorded; 30 Arabic and 30 English dialogue cues generated. See [voice audition run](https://github.com/omar3zz/Ai-Story-video/actions/runs/50434446251).
- Main release gate: correctly blocked, not a render. See [latest main readiness run](https://github.com/omar3zz/Ai-Story-video/actions/runs/50435064570).

## Ready for human review

- Seven Tiny-Voca male audition WAVs under `production/voice/episode-001-main/TinyVoca_Male/`.
- `audition_manifest.json` records the exact model revision and SHA-256 of each WAV.
- `subtitles.ar.srt` and `subtitles.en.srt` contain 30 line-timed dialogue cues each.
- `episode-001-main-subtitles.json` drives the Remotion subtitle layer.
- A 235-second procedural ambience bed is generated and validated; it uses no external music or sampled SFX.

## Release blockers — do not bypass

1. Voice review remains `NEEDS_REVIEW`; exact take hashes have not been approved by a named reviewer.
2. Commercial-use rights for the Tiny-Voca model/dataset/output have not been evidenced. Apache-2.0 model/code and GPL-3.0 phonemizer notices are documented, but rights approval remains false.
3. Canonical Explorer asset file, path and SHA-256 are missing from the approved master manifest.
4. All seven scene stills and clips remain unapproved/missing.
5. Subtitle review remains `NEEDS_REVIEW`.
6. No final MP4 has been rendered or published.

## Safety of the workflow

- The main workflow automatically imports only portable, SHA-bound audition WAVs and verifies each file hash.
- Existing human `voice_review.json` is preserved; new audio hashes cannot inherit old approval.
- Subtitle approval is invalidated when either SRT hash changes.
- Shot-manifest checks preserve human review metadata and do not overwrite existing reviews by default.
- The final composition reads the generated bilingual subtitle cue JSON and the 235-second `final-mix.mp3` only after the approved narration and soundscape steps pass.
