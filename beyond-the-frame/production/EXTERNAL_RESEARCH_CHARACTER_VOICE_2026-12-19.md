# Beyond the Frame — External Research: Character & Voice Consistency
Date: 2026-12-19
Branch: beyond-the-frame
Status: research findings; adapters are candidates, not production-approved dependencies.

## Executive decision

1. Keep the canonical Explorer as a reusable 3D character asset in Blender. A 3D rig with approved wardrobe/props is the strongest continuity anchor for repeated shots. The current MPFB2 blockout remains rejected and must not be used in episode footage.
2. For image-based shots before the 3D asset is ready, test ComfyUI identity conditioning (IP-Adapter FaceID / PuLID / InstantID) against one approved master reference. Use automated face similarity only as a rejection/ranking signal, never as proof of identity or visual quality.
3. Run an isolated VoiceTut-TTS audition in Colab (or another user-controlled GPU session) as the leading Egyptian Arabic voice candidate. Do not run heavyweight TTS inference in GitHub-hosted CI. Keep the existing Tiny-Voca WAV audition as a comparison baseline until listening tests decide.
4. Generate narration per dialogue line, preserve one speaker identity, measure each WAV duration with FFprobe, and build subtitle cues from measured durations plus explicit edit gaps. Do not fabricate timings from scene totals.
5. Castcut is a useful end-to-end workflow reference, not a dependency to copy wholesale. Its local ComfyUI requirement and hardware assumptions must be tested against the project's zero-cost constraint.

## Findings

### A. Egyptian Arabic TTS: VoiceTut-TTS

Repository: https://github.com/MohammedAly22/VoiceTuT-TTS
Model: https://huggingface.co/mohammedaly22/VoiceTut-TTS
Audio demos: https://mohammedaly22.github.io/VoiceTuT-TTS/
Colab quickstart: https://colab.research.google.com/github/MohammedAly22/VoiceTuT-TTS/blob/main/examples/01_quickstart.ipynb

The project describes an Egyptian-Arabic fine-tune of OmniVoice, Arabic/English code-switching, built-in male/female speakers, zero-shot voice cloning, text normalization and streaming. Its README reports measurements on an NVIDIA T4: 2.93 GB peak VRAM (fp16), 24 kHz output, mean real-time factor 1.13x, and naturalness 3.47/5. These are author-reported benchmark figures, not independent guarantees.

License: repository states Apache-2.0. Before commercial publication, separately verify the exact model-weight license, training-data provenance/rights, dependencies and output-use position. The README's code license alone is not enough to clear every upstream asset or training source.

Recommended test:
- Compare a fixed built-in male voice (e.g. Ahmed or Mohammed) on the exact Episode 001 lines against the existing Tiny-Voca audition.
- Use one speaker identity for the narrator, Explorer and statue; create distinction through script performance, pauses, punctuation and restrained rate changes, not large pitch shifts that make the speaker sound like a different actor.
- Synthesize each line separately and save a manifest containing line ID, exact text, speaker, model revision, sample rate, file hash and FFprobe-measured duration.
- Listen for dialect naturalness, consonant clarity, emotional delivery, clipping, repeated-line stability and proper names.
- If no free GPU session is available, do not claim a free hosted inference path; retain a prepared Colab notebook and use the existing audition artifacts.

### B. Character consistency: identity conditioning + scoring

Candidate repository: https://github.com/SiddharthFulia/face-consistency-toolkit
License file: MIT.
README: https://github.com/SiddharthFulia/face-consistency-toolkit#readme

The toolkit describes ArcFace embeddings and cosine-similarity ranking, plus ComfyUI workflow conditioning adapters for PuLID-Flux, IPAdapter-FaceID and InstantID. Its documented thresholds are project defaults, not universal identity thresholds. The repo is marked Beta in its package metadata and depends on InsightFace/ONNX Runtime for embedding features.

Use it only in a small reproducibility test after reviewing its code, model licenses and dependency compatibility. A face score cannot detect wardrobe, body proportions, compass/watch continuity, lighting continuity or whether a frame is aesthetically acceptable. It must not be the only QA gate.

Conditioning trade-offs from the repository's documentation:
- PuLID-Flux: strongest stated identity lock in Flux workflows, but heavier and Flux-specific.
- IPAdapter-FaceID: lighter and applicable to SDXL/SD1.5 families, but may drift more under stylization.
- InstantID: useful when pose control matters, but can constrain composition.

Project decision:
- First priority: build and approve one fully dressed 3D Explorer and reuse the same rig, wardrobe and props.
- Second priority: use one approved master reference sheet for image-generation shots; test IPAdapter-FaceID and PuLID only where the selected base model supports them.
- Add face scoring as an optional frame-level reject/rank stage, with manual visual inspection for all hero shots.
- Keep the compass in the same hand and preserve watch on left wrist; add prop/wardrobe checks separately.

### C. End-to-end filmmaking workflow reference: Castcut

Repository: https://github.com/doodersrage/castcut
Documentation: https://doodersrage.github.io/castcut/

Castcut describes a local-first ComfyUI filmmaking workbench covering character plates, outfit continuity, still generation, image-to-video animation, lip-synced dialogue clips, editing, music, subtitles and export. Its guide expects ComfyUI and models to be installed locally; still generation is described as roughly 20–60 seconds per still. It is therefore a useful architecture and UX reference, but not a guaranteed free cloud-render solution and not automatically compatible with GitHub Actions.

Adopt ideas, not the whole app:
- persistent character/scene/shot/take records;
- per-shot generation provenance;
- best-take selection and explicit uncertain/review states;
- one timeline for picture, dialogue, ambience and subtitles;
- no claim that a check passed when the required model or media was unavailable.

## What we found about our current project

- The Explorer master asset manifest still has no canonical artifact and visual approval is false. The latest MPFB2 wardrobe candidate was rejected as a base mesh with procedural blockout clothing; retain it only as a rigging prototype.
- The current voice script is line-structured and bilingual, but its status is AUDITION_ONLY. It already contains per-line Arabic and English text and role/rate/pitch metadata; it does not contain verified per-line timing.
- The previous Tiny-Voca audition is useful as a comparison artifact, but it is not cleared for commercial use and should not be silently promoted to the final voice.
- No Replit app matching “Beyond the Frame / ما وراء اللقطة” was found in the connected Replit account search, so there was no existing Replit Agent project to question. Public GitHub repositories and their READMEs were inspected instead.

## Implementation order

P0 — Voice benchmark:
1. Add a VoiceTut Colab audition notebook using the exact current voice-script lines.
2. Generate per-line WAVs with a fixed speaker; record actual model revision, parameters, hashes and measured durations.
3. Compare against Tiny-Voca and keep the result in AUDITION_ONLY until reviewed.

P0 — Hero asset:
1. Rebuild the Explorer's wardrobe as real fitted geometry, not blockout primitives.
2. Render front, 3/4, profile, rear, prop close-ups and motion/deformation tests.
3. Store source .blend, GLB, previews, hashes and build report.
4. Keep HERO_ASSET_MANIFEST approval false until visual and deformation review passes.

P1 — Shot continuity:
1. Create one machine-readable character/prop reference manifest.
2. Use the same approved master asset/reference for all seven shots.
3. Generate still candidates before video; rank and reject identity drift, wardrobe/prop mismatch, malformed anatomy and duplicate compositions.
4. Animate only accepted stills; record the source still and model/workflow per clip.

P1 — Dialogue/subtitles:
1. One audio file per script line.
2. Measure duration from the actual encoded audio with FFprobe.
3. Build a dialogue timeline with explicit pauses, overlaps and scene offsets.
4. Generate Arabic/English SRT from exact script text and measured timeline; flag uncertain sync for review.

P2 — Film assembly and QA:
1. Assemble approved shots, line audio, ambience, score and captions in Remotion/FFmpeg.
2. Validate frame size, fps, duration, audio presence, decode, black frames, duplicate frames, subtitle bounds and clipping.
3. Produce a human-readable QA report and keep publish disabled until every release gate passes.

## Cost and operational constraints

- GitHub Actions remains the orchestration and test runner, not a free GPU inference service.
- Colab GPU availability is variable and not guaranteed; notebook sessions may disconnect.
- Do not add Make/n8n until there is a concrete external integration that GitHub Actions cannot handle cleanly.
- No paid API, GPU rental, hosted inference credit or automatic public upload without explicit approval.
- All generated audio/video must be real artifacts with hashes and validation reports; never use placeholder media as a successful render.

## Sources

- VoiceTut-TTS README and license: https://github.com/MohammedAly22/VoiceTuT-TTS
- VoiceTut model card: https://huggingface.co/mohammedaly22/VoiceTut-TTS
- Face Consistency Toolkit README / package metadata / MIT license: https://github.com/SiddharthFulia/face-consistency-toolkit
- Castcut README and first-film guide: https://github.com/doodersrage/castcut
- Project character identity bible: https://github.com/omar3zz/Ai-Story-video/blob/beyond-the-frame/beyond-the-frame/production/CHARACTER_IDENTITY_BIBLE.md
- Project hero asset manifest: https://github.com/omar3zz/Ai-Story-video/blob/beyond-the-frame/beyond-the-frame/production/HERO_ASSET_MANIFEST.json
- Project voice script: https://github.com/omar3zz/Ai-Story-video/blob/beyond-the-frame/beyond-the-frame/episodes/episode-001-main-voice-script.json
