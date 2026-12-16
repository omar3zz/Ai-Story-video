# Beyond the Frame — Production Rebuild Blueprint

## Executive decision

Do not keep treating the current Remotion composition as a finished film. It is a procedural animatic. Keep Remotion as the deterministic compositor, but replace the content-generation and editorial logic with a storyboard-first production system.

Recommended architecture:
- **Orchestration:** role-based production pipeline inspired by The Agency and OpenMontage; use explicit structured handoffs and persisted artifacts. Role markdown files alone are not autonomous agents.
- **Narrative:** story beats and narration are authored before visuals. Each spoken line maps to one or more shots in a JSON timeline.
- **Visuals:** establish a character/prop/location bible, then generate or retrieve scene assets. Use still-image motion/parallax only as an intentional fallback, not pretend it is live-action video.
- **Voice:** provider adapter. Edge TTS is a low-friction online fallback; evaluate VoiceTut-TTS on a Colab T4 or compatible GPU before selecting it as primary. Do not put a 3GB-VRAM neural model in CPU-only GitHub Actions.
- **Edit:** Remotion for precise composition; add @remotion/transitions for motivated transitions. FFmpeg for muxing, audio mastering and validation.
- **QA:** separate technical QA from creative QA. Automated checks can reject obvious defects; they cannot certify a compelling story or natural acting without a listening/viewing review.

## What the repository audit found

1. `src/BeyondTheFrame.tsx` draws desert, portal and door from CSS gradients, circles and rectangles. It is a motion-graphic placeholder, not cinematic scene footage.
2. `src/Root.tsx` hardcodes 900 frames at 30fps.
3. Three `Sequence` sections cut at 10 and 20 seconds; there is no transition package or motivated bridge.
4. The composition itself has no narration track or timed subtitle track. The workflow creates narration separately and mixes it after the video render.
5. The TTS script hardcodes a short narration and one Edge voice; there is no voice audition, phoneme/pronunciation check, sentence timing, or emotional direction.
6. `README.md` explicitly calls the visuals a procedural storyboard/prototype and lists generated/licensed cinematic assets as future work.
7. The Agency folder is a set of useful role briefs, not a running multi-agent orchestration runtime.
8. The current workflow's TypeScript check and ffmpeg decode check are technical tests only; they do not test story quality, voice naturalness, subtitle sync or scene continuity.

## Story design algorithm

Represent each episode as a structured object, not a single paragraph:

1. **Premise:** one sentence describing the unusual situation.
2. **Dramatic question:** what specific question makes the viewer need the next beat?
3. **Promise/payoff:** identify what the viewer will learn, see or understand by the end.
4. **Beat ladder:** hook → context only as needed → inciting discovery → decision → complication → reveal → cliffhanger/payoff.
5. **Causality test:** each beat must happen because of the previous beat. Remove any line that only describes the image.
6. **Information gain:** every beat adds a new fact, changes the viewer's interpretation, increases danger, or forces a decision.
7. **Retention audit:** opening image/action in first second; meaningful change every 2–4 seconds; no empty intro/outro; cliffhanger is specific and earned.
8. **Spoken timing:** estimate using actual voice duration, not a fixed words-per-minute guess. Generate each sentence/chunk, measure duration, then retime shots and captions to the audio.
9. **Value check:** the episode must deliver a memorable reveal, useful fact, or emotional payoff, not only tease a future episode.

### Episode 01 story direction (draft)

- **Hook:** "البوصلة دي كانت مدفونة من مئات السنين… بس أول ما لمسها، الإبرة ما دارتش للشمال. دارت ناحيته هو."
- **Discovery:** The compass reacts to his pulse and projects a moving map beneath the sand.
- **Decision:** He follows the map; the dunes fold into a corridor of black stone and floating lights.
- **Reveal:** The corridor contains statues shaped exactly like him, each holding a broken compass.
- **Cliffhanger:** The final statue opens its eyes and whispers: "اتأخرت… النسخة اللي قبلك وصلت." This gives the episode a meaningful twist and a reason to watch the next episode.

Do not lock this draft until it passes story-editor and voice-director review.

## Shot schema

Every shot should carry:
- `id`, `start`, `end`, `duration`
- `story_beat`, `narration_text`, `caption_text`
- `character_refs`, `prop_refs`, `location_ref`
- `image_prompt`, `negative_prompt`, `camera_angle`, `camera_move`, `lens_feel`, `lighting`, `composition`
- `motion_prompt` or `parallax_plan`
- `transition_in`, `transition_out`, `transition_motivation`
- `sfx_cues`, `music_cue`, `voice_performance`
- `asset_path`, `asset_license`, `qa_status`

Keep one canonical traveler design and reference image; repeat the same wardrobe, silhouette, face, compass design, color palette and environment rules in every prompt. Generate a contact sheet and score continuity before video assembly.

## Production stages and gates

1. **Brief & research:** identify audience promise, genre, facts, and reference pacing.
2. **Writer:** produce logline, beat sheet, Egyptian colloquial narration, and ending.
3. **Story editor:** score causality, clarity, originality, information gain and payoff; rewrite weak beats.
4. **Director:** create visual treatment and shot list.
5. **Continuity supervisor:** validate character, costume, prop, lighting and geography references.
6. **Asset generation/retrieval:** create or source each shot; record model, prompt, source and license.
7. **Voice director:** audition voices, normalize Egyptian spelling/pronunciation, direct emphasis/pauses, render sentence chunks.
8. **Editor:** use the voice track as the timing spine; place shots, cut on action, use match cuts/light bridges/sound bridges only when motivated.
9. **Sound designer:** dialogue-first mix, restrained score, purposeful SFX, loudness normalization and ducking.
10. **Captions:** sentence/word timing from the actual audio; safe margins for 9:16.
11. **QA critic:** technical metrics plus story and sensory review. Reject and send a targeted revision request if a gate fails.
12. **Export:** MP4 artifact, QA JSON, shot manifest, captions and final metadata.

## Recommended open-source components and tradeoffs

### Agentic production / editing
- **OpenMontage (AGPL-3.0):** strongest reference for end-to-end production, provider routing, shot-level storyboard, creative gates, contact sheets, audio and multi-point self-review. Its own examples clearly distinguish no-cost motion-footage/archive workflows from API-generated scenes that can cost money. Review AGPL obligations before copying code; use its architecture and skills as a reference first.
- **Smashcut (MIT):** strong reference for storyboard-first editing, scene status/lock, frame-exact motion graphics, transitions, sound and craft rules. It requires a local Claude Code or Codex CLI agent session; it is not a free headless GitHub Actions multi-agent service by itself. Best source of editor craft ideas and reusable MIT code after dependency review.
- **The Agency:** use as role/persona briefs, not a runtime.
- **MovieAgent / ViMax:** useful research for director/screenwriter/storyboard multi-agent decomposition and continuity, but their model and GPU/API dependencies make them unsuitable as the default free CI engine.

### Voice
- **VoiceTut-TTS:** promising Egyptian-specific open-source model, Apache-2.0 repository. Its README reports evaluation on an NVIDIA T4, ~2.93 GB peak VRAM (fp16), ~1.13x real-time factor and 3.47/5 UTMOS naturalness. This is a Colab/T4 candidate, not a safe assumption for GitHub-hosted CPU runners. Verify model checkpoint license, dependencies and output quality before adopting.
- **Edge TTS:** easiest CI-friendly online fallback, but it is network/service-dependent and not a fully offline local model. A voice ID alone does not make narration expressive. Split into phrase-level chunks, use performance markup/pauses if supported, audition alternatives, measure durations and reject weak takes.
- Never silently fall back to eSpeak or gTTS for a cinematic narrator.

### Video / edit
- Keep **Remotion** for frame-accurate rendering and deterministic layout.
- Add **@remotion/transitions** and use short motivated transitions (match cut, light bridge, crosswarp/zoom only when motivated); do not apply random effects between every scene.
- **FFmpeg** handles audio mastering, muxing, loudness and file validation.
- **ComfyUI + Wan** is a possible image-to-video route only when a compatible GPU is available. A free GitHub Actions runner is not a video diffusion workstation; use Colab/compatible GPU or real free/licensed footage.
- If no affordable motion generation is available, create deliberately cinematic still-based sequences with controlled parallax, particles, depth layers and camera motion, and label the output honestly as an animated short.

## QA policy

### Automated technical checks
- ffprobe confirms 1080x1920, 30fps, expected duration, video+audio streams.
- full ffmpeg decode succeeds; no missing frames, black frames, corrupt packets.
- speech track duration covers story; no clipped start/end; peak/loudness target.
- captions align to sentence/word timestamps and remain inside safe areas.
- scene manifest has no missing assets; detect accidental duplicate stills and too-long static holds.
- artifact, QA report and provenance manifest uploaded.

### Creative review (do not fake automation)
- Is the opening action understandable in one second?
- Does every line change the story or viewer's understanding?
- Does the narration sound like a person telling a story rather than reading text?
- Does every scene contain a meaningful action/reveal?
- Is the same character/prop recognizable across shots?
- Are transitions motivated by action, light, shape, geography or sound?
- Does the ending pay off something and create a specific next question?
- If a reviewer cannot confidently judge these, mark `NEEDS_REVIEW`, not `PASS`.

## Free-first execution reality

- GitHub Actions can orchestrate, lint, render Remotion compositions, mux and validate; it cannot provide a free GPU or guarantee unrestricted third-party TTS access.
- Use Colab free GPU as an optional, session-limited asset/voice worker. It is not reliable 24/7 unattended infrastructure.
- For a completely unattended zero-cost run, choose free/licensed archive footage and Edge TTS only if service access is available; quality and availability are not guaranteed.
- Do not advertise the system as "fully AI-generated cinematic video for free" until every generator has a verified no-cost route and a real artifact has passed QA.

## Research references

- OpenMontage: https://github.com/ALE986/openmontage
- Smashcut: https://github.com/legostin/smashcut
- VoiceTut-TTS: https://github.com/MohammedAly22/VoiceTuT-TTS
- MovieAgent: https://github.com/showlab/MovieAgent
- Awesome Video Agents survey: https://github.com/PhiloLabs/awesome-video-agents
- Remotion transitions: https://www.remotion.dev/docs/transitioning
- ComfyUI video workflows: https://comfy.org/hub/workflows/?capability=Video

## Immediate next implementation steps

1. Freeze current output as a prototype; do not publish.
2. Add episode JSON schema and beat/shot manifest.
3. Write and score the story before rendering.
4. Generate/select scene assets with continuity references.
5. Replace CSS circles/gradients with real assets or intentional 2.5D animation.
6. Make narration the edit clock; sentence-level TTS and subtitles.
7. Add Remotion transition system and purposeful sound cues.
8. Add QA report and fail closed on missing/weak assets.
9. Render a 5–8 second proof-of-quality sample before the full 30 seconds.
