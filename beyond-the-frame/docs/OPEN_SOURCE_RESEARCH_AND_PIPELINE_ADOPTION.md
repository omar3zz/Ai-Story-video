# Open-source production research and adoption plan

Date: 2026-12-16
Project: Beyond The Frame / ما وراء اللقطة

## Repositories inspected

| Project | Useful pattern | Adoption | License / caution |
|---|---|---|---|
| DvaitAI-tech/anim-studio | Agent-authored scene schema; voice-first timing; isolated Blender shot renders; FFmpeg mux; text-keyed voice cache; motion library | Adopt scene-manifest contract, voice-first timing, per-shot isolation, caching, semantic action mapping | README declares MIT. Third-party models and assets have separate licenses. Its described body-rig path does not provide phoneme-accurate lip-sync. |
| AsimAslah/AI-Cartoon-Studio | Versioned storyboard, persistent project IDs, render queue, honest job states, FFprobe validation, non-destructive timeline | Adopt versioned manifests, fail-closed states, independent media validation, timeline assembly | README declares MIT. Remotion and optional providers retain separate terms. |
| pr-dev-ai/animator | Blender-first repeatable film pipeline; local TTS; Rhubarb lip-sync; FFmpeg; modular AI services | Reference for offline TTS/lip-sync and reproducible rendering | README declares MIT; check model/voice assets separately. NVIDIA GPU requirements mean not the default GitHub runner path. |
| ZisIsNotZis/agentic-animation | Deterministic 2D puppet rigs; typed performance calls; keyframed motion; swappable TTS/lip-sync/music/render adapters | Keep Remotion as dependable fallback; consider reusable 2D/2.5D rig shots | Check current license and external asset licenses before importing. |
| Lianhahaha/Flick | Agent-directed animation; local Piper TTS; Rhubarb mouth cues; acting and story pipeline | Evaluate Piper + Rhubarb as offline fallback; voice audition remains a QA gate | Verify exact licenses and Egyptian Arabic quality. |
| aroga2/toon-studio | One story JSON drives character references, storyboard, animation, voices, music and FFmpeg mix | Adopt single source-of-truth episode manifest and speech-fit/ducked mix | Documented defaults depend on paid APIs; not our zero-cost default. |

## Architecture decisions

1. Single source of truth: episodes/episode-001.json remains the episode manifest for story, beat timing, narration, shot intent, camera, sound cues, continuity and QA.
2. Voice is the timing spine: synthesize narration per beat first, measure WAV duration, then calculate shot frame ranges. Never truncate narration to fit arbitrary shot lengths.
3. Shot isolation: render shots independently, retain logs/previews, and rerender only failed or changed shots. Cache speech by normalized text + voice config + engine version.
4. Character continuity: one canonical rig/model and locked costume/material configuration. Shot specs may change pose, expression and camera, not identity geometry, palette or clothing.
5. Animation quality: prefer real rig actions and motivated blocking/camera moves. A still with zoom is not character animation. If no suitable action exists, use deterministic keyframed acting as an explicit fallback.
6. Lip-sync: use phoneme/viseme timing when the rig supports mouth shapes. Amplitude-only mouth movement is a fallback, never described as phoneme-accurate.
7. Assembly: FFmpeg handles deterministic concat, dialogue placement, music ducking, effects, captions and loudness. Preserve shot and audio stems for diagnosis.
8. Fail-closed QA: COMPLETED only after file existence, ffprobe metadata, full decode, non-silent dialogue, caption timing and sync checks pass. CI success or GLB export alone is not a finished film.
9. No hidden paid dependency: default path runs without paid APIs. Optional cloud providers stay disabled unless credentials/quota are explicitly configured.
10. Mobile-first operations: progress and outputs must be downloadable from GitHub Actions artifacts on a phone; no local desktop Blender requirement.

## Production stages

- P0: manifest and deterministic preflight (validator added).
- P1: stable character asset + validated animated hero preview.
- P2: per-beat voice generation and timing manifest; pronunciation and delivery QA.
- P3: eight shot renders with continuity checks and shot-level retry.
- P4: phoneme/viseme lip-sync where supported.
- P5: FFmpeg assembly, captions, score and sound design.
- P6: independent MP4 validation and visual QA contact sheet.
- P7: final MP4, SRT, thumbnail, title/description/hashtags and provenance manifest.

## Release policy

Episode 001 remains a draft until narration and visuals pass quality gates. The pipeline may autonomously build, test, retry and prepare release assets, but must not publish publicly or claim creative approval without explicit authorization. Third-party repositories, models, fonts, sound effects and character assets retain their own license obligations.
