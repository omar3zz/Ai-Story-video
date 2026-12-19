# External project review — Beyond the Frame

Review date: 2026-12-19

## Executive decision

Do **not** replace this repository with another full filmmaking application. Keep Remotion as the deterministic final compositor and adapt the production-control ideas from [Castcut](https://github.com/doodersrage/castcut), the character-reference workflows from ComfyUI/Wan, and a separately reviewed Egyptian TTS engine.

The closest comparable project found is Castcut. It addresses the same recurring problems: stable cast identity, screenplay-to-shot planning, persistent server-side runs, take selection, image/pose checks, voice continuity, and long-form film assembly. Its MIT license applies to Castcut's code, not to every model or generated asset it can call.

## What the comparable project does better

Castcut's documented episode workflow has several practices directly relevant here:

1. **One canonical cast plate per character and outfit.** Every shot reuses the saved character reference rather than generating a fresh identity from text.
2. **Script → scene → storyboard → shot → take.** It turns each planned shot into a separately tracked job and preserves its prompt/settings/provenance.
3. **Server-side resumable runs.** Work continues after the browser closes or the server restarts; each step records what completed and why it stopped.
4. **Best-take selection with bounded retries.** It retries failed checks a limited number of times and exposes uncertain shots for human review.
5. **Explicit checks.** Face match, pose, outfit, hand count and other visual checks are separate from the render itself. A missing checker is not treated as a pass.
6. **Long-form finishing.** The episode is cut in pieces, with dialogue, music, subtitles and final encoding handled as distinct steps.

References:
- https://doodersrage.github.io/castcut/guide-episode/
- https://doodersrage.github.io/castcut/troubleshooting/
- https://doodersrage.github.io/castcut/limitations/
- https://github.com/doodersrage/castcut

## Important limitation: Castcut is not a free cloud renderer

Castcut's own installation guide asks for a local/network ComfyUI host, roughly 100 GB of model storage, and a GPU around 24 GB for the full toolset (12–16 GB for stills and short clips). Its model guide lists large checkpoints and dependencies. Installing the MIT app on Replit or a phone does not provide the GPU memory or model storage needed to render Wan/LTX video. Therefore:

- Replit may host a small control dashboard or API, but it is not the image/video inference engine.
- GitHub Actions is suitable for tests, packaging and orchestration, not for heavy generative-video inference.
- A free Colab session may be used for a small, bounded experiment when a suitable GPU is actually assigned; it is not a dependable always-on render farm.
- Do not silently introduce RunPod, Replicate, Fal, paid APIs or credits. They require explicit budget approval.

## Character consistency references

### Recommended workflow pattern

- Create and approve one master Explorer reference plate first (front, three-quarter, profile, rear).
- For each shot, generate a still using that same plate plus a shot-specific pose guide; review the still before animating it.
- Animate only approved stills, using image-to-video / character-animation workflows with the same reference. Keep the action simple and the clip short.
- Record model, workflow version, seed, prompt, reference-image hash, output hash and review decision for every take.
- Compare face identity and pose against the master plate; if the checker is unavailable, mark the take UNCHECKED and keep it out of the final render.

Useful references:
- Official ComfyUI Wan 2.2 Animate guide: https://github.com/Comfy-Org/docs/blob/main/tutorials/video/wan/wan2-2-animate.mdx
- Official ComfyUI workflow template: https://github.com/Comfy-Org/workflow_templates/blob/main/templates/template_purz_wan22_animate_auto_character_replace.json
- BindWeave ComfyUI wrapper: https://github.com/MaTeZZ/ComfyUI-WAN-wrapper-bindweave
- Tutorial Day 1: https://www.youtube.com/watch?v=QsG0CRAxIHw
- Tutorial Day 2 (outfit/background and multi-character controls): https://www.youtube.com/watch?v=AWkkoO5yoCs
- Character/LoRA masterclass: https://www.youtube.com/watch?v=PhiPASFYBmk

Wan 2.2 Animate is a heavy model. Do not assume it will run on free Colab or a phone. Start with small dimensions and short frame counts only on a verified GPU; use still-first production as the fallback.

## Egyptian voice findings

VoiceTut-TTS is a real Egyptian-Arabic TTS project with a public GitHub repository, a Colab quickstart, multiple built-in voices and an Apache-2.0 project/model declaration. However, the maintainer explicitly clarified that its built-in reference-speaker identities are demonstration/evaluation voices and are **not cleared for commercial use**. For monetized YouTube, use your own recorded reference voice or a voice actor who has granted the necessary rights, then retain the evidence in the review manifest.

References:
- https://github.com/MohammedAly22/VoiceTuT-TTS
- https://github.com/MohammedAly22/VoiceTuT-TTS/issues/2
- https://huggingface.co/mohammedaly22/VoiceTut-TTS

The current Edge-TTS audition route is useful as a quick listening test, but free access is not proof of commercial rights. Do not publish a monetized episode on that basis alone.

## Remotion findings

Keep Remotion for deterministic compositing, captions, audio mix and final H.264 export. For memory-constrained rendering, use low concurrency and consider disabling parallel encoding; Remotion documents that overlapping Chromium rendering and FFmpeg encoding can increase peak memory. Long films should be rendered in validated sections and concatenated only after each segment passes ffprobe/decode checks.

References:
- https://remotion.dev/docs/troubleshooting/sigkill
- https://remotion.dev/docs/renderer/render-media
- https://convert.remotion.dev/docs/parallel-encoding

## Changes to make in this repository

### P0 — production correctness
- Keep the short teaser and 235-second main episode as separate compositions, manifests and output files.
- Add a per-shot manifest with states: PLANNED → STILL_GENERATED → STILL_REVIEWED → CLIP_GENERATED → CLIP_REVIEWED → APPROVED.
- Add provenance fields: engine, workflow version, prompt, seed, reference hash, generated timestamp, file hash and reviewer.
- Add an explicit UNCHECKED state for unavailable face/pose checks; it must never satisfy an approval gate.
- Preserve the canonical Explorer ID and exact master-asset version in every shot record.

### P1 — still-first shot production
- Generate one still per shot before any motion generation.
- Use a consistent reference plate and pose guide; do not ask text prompts alone to preserve identity.
- Approve composition, face, costume, compass/watch, hand anatomy and lighting before animating.
- Generate short motion clips only from approved stills; retry at most twice, then send to human review.

### P2 — resilient orchestration
- Run generation as independent jobs with durable status and logs; do not tie a long render to a browser tab.
- Keep GitHub Actions for static tests, schema validation, artifact checks and release packaging only.
- Store large media as workflow artifacts or external object storage with retention/size checks; do not commit generated video into Git.
- Keep Replit optional for a control panel only. It does not solve GPU/model execution.

### P3 — long-form assembly
- Main episode target: 1920×1080, 30 fps, 235 seconds.
- Render shot segments separately, validate every segment, then assemble with Remotion/FFmpeg.
- Validate final duration, dimensions, fps, audio presence, subtitle presence, full decode and output file size.
- Never render a placeholder as if it were approved footage.

## Acceptance criteria

The project is production-ready only when:
- the Explorer master asset has passed visual and motion review;
- every required shot has a real media file, provenance record and human approval;
- the narration is human-auditioned and its commercial rights are evidenced;
- both the short and main compositions pass type-check, render, ffprobe and full-decode checks;
- a final MP4 artifact exists and its SHA-256 is recorded.

A successful code/manifest CI run alone does not mean the episode video has been produced.


## Actual character artifact inspection (2026-12-19)

The latest MPFB2 dressed candidate artifact was downloaded from workflow run [50424222987](https://github.com/omar3zz/Ai-Story-video/actions/runs/50424222987), and all four turnaround images (front, three-quarter, profile, rear) were inspected. The artifact is **rejected as the final Explorer character**: it remains a pale base human mesh with rough procedural wardrobe blockout, protruding backpack/strap geometry, a cap-like hair mass rather than the locked tousled hairstyle, and unfinished materials. The rigging prototype may be retained for technical experiments only. No motion/deformation test was approved.

A dedicated rebuild issue was opened: [#3 — Rebuild Explorer master character](https://github.com/omar3zz/Ai-Story-video/issues/3). The character manifest records the failed visual inspection and keeps the release gate closed. This is an evidence-based rejection, not a change to the character's approved design bible.
