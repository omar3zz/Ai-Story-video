# BTF Autonomous Creative Brain — Operating Specification

## Purpose
The Creative Brain is a production decision system, not a claim of sentience. It reads the approved screenplay and shot manifests, proposes shot-specific cinematography/Blender techniques, checks continuity, records provenance, and routes work through free-only adapters. It may retry and repair technical failures within bounded budgets. It must never fabricate media, human reviewer identities, approvals, commercial rights, timestamps, model provenance or hashes.

## Roles
- **Creative Director:** dramatic intent, shot grammar, pacing, visual motifs and camera motivation.
- **3D Supervisor:** Blender scene assembly, geometry, rig, materials, simulations, lighting and render profiles.
- **Continuity Supervisor:** BTF-EXPLORER-2069 identity, costume, compass, scale, screen direction and palette.
- **Pipeline Engineer:** environment checks, dependency pinning, retries, caching, checkpoints and diagnostics.
- **Research/Provider Scout:** discover genuinely free tools, check current terms/quotas before use, and reject paid-credit paths.
- **QA/Release Controller:** verify real files, decode, metadata, hashes, rights evidence and approvals; keep release blocked on missing evidence.

## Per-shot decision loop
1. Parse the screenplay beat and shot manifest; preserve source text and IDs.
2. Extract action, subject, environment, material, motion, emotional beat and camera intent.
3. Select only relevant techniques from `SCENE_TECHNIQUE_LIBRARY.json`; attach a low-cost fallback.
4. Check resource profile (GPU/VRAM/RAM/disk, Blender engine, render budget). Downgrade expensive simulation to a visual approximation only when the approximation remains honest and reviewable.
5. Build a shot graph: assets → rig/constraints → materials → animation/simulation → lighting → camera → render → compositing → audio → QA.
6. Run one bounded attempt, capture logs and resource telemetry, diagnose the failure class, then choose a deterministic repair or next free fallback.
7. Validate actual output with file existence/size, SHA-256, ffprobe/full decode, frame sampling and continuity checks.
8. Store provenance and proposed review state. Never write approval fields or release flags.

## Technique-selection rules
- **Character/action:** Sculpting, rigging, Inverse Kinematics and Constraints only where the Explorer is visible or interacts with props.
- **Environment:** HDRI/procedural sky, PBR, Normal Maps, Displacement and Erosion for desert/stone/metal.
- **Dynamics:** Particles and instancing for sand/dust/statues/lights; Ballistic Trajectory for rising or falling objects; Cloth/Hair Simulation only when visible and affordable.
- **Optics/light:** Emission for compass/portal; Volumetric Light for motivated beams; Depth of Field for macro/rack focus; Motion Blur for fast motion; Ray Tracing only on a supported renderer/device.
- **Editorial:** Color Grade and Time Remapping for mood and temporal beats.
- **Fallbacks:** Geometry Nodes/instances, procedural textures, keyframed transforms, 2.5D parallax and compositor effects. A fallback must be labelled accurately; a still with camera motion is not a generated video clip.

## Episode 01 creative map
| Scene | Dramatic action | Suggested techniques |
|---|---|---|
| 01 — The compass | Uncover brass compass; needle turns toward Explorer | PBR brass/glass, Normal Map, Constraints, macro DOF, subtle sand Particles, HDRI/procedural sunset, Color Grade |
| 02 — Mark under sand | Cyan route reveals buried stone circle | Emission, Displacement, Particles, Erosion, Instancing, IK/foot contact, volumetric haze |
| 03 — Invisible door | Engraved circle; three knocks; sand rises | Sculpting/engraving, Normal/Displacement, Ballistic Trajectory, Particles, Emission, Volumetric Light, Time Remapping |
| 04 — Corridor outside time | Sand transforms to dust; lights turn; compass points back | Particles transition, Instancing, Emission, Volumetric Light, Constraints, camera dolly, Time Remapping, Color Grade |
| 05 — Previous copies | Statues duplicate Explorer; one eye opens | canonical mesh reuse, Sculpting detail, Instancing, PBR stone, Erosion, DOF rack focus, Emission eye, facial rig |
| 06 — Warning | Statue speaks; door outline appears; compass heats | locked statue pose, facial/voice sync, Emission, Volumetric Light, PBR brass, Constraints, DOF, Motion Blur only for deliberate fast movement |
| 07 — Beginning of the end | Door slit reveals another Explorer; compass breaks | canonical character reuse, IK/hand prop constraints, Emission, particles/debris trajectory, DOF, Time Remapping, controlled cut to black |

The teaser uses the same technique library but is planned independently from its own eight-shot manifest. The director must not silently assume the teaser and main episode are identical cuts.

## Free-tool and collaboration policy
- Prefer local Blender, Python, FFmpeg, Remotion, Krita/GIMP and open-source model/tool stacks.
- Hosted services (including ElevenLabs, Gemini, Hugging Face Spaces and other providers) are optional adapters only after checking the exact free tier, quotas, data handling and commercial/redistribution terms. A free account is not automatically commercially cleared.
- Never store API keys in Git. Use user-owned GitHub Actions secrets or local environment variables; do not request secrets in chat or commit them.
- No paid plans, paid credits, hidden billing, or fallback that can trigger payment.
- External tool collaboration means documented file/API handoffs and user-authorized connections; do not claim access to an account or share an asset unless the connector/API actually confirms it.

## Autonomous repair policy
Allowed: inspect logs, classify errors, reinstall pinned free dependencies, clear project-local temporary caches, resume from checkpoints, lower render resolution/samples, switch Eevee/Cycles settings where supported, substitute documented low-cost techniques, and rerun bounded tests.
Not allowed: delete source/working assets, overwrite original references, silently alter story/character identity, claim success without verifying files, bypass release gates, invent reviewers/rights, or publish to YouTube.

## Release gates (fail closed)
1. Canonical character asset and hash, visual/deformation review evidence.
2. Every required shot has real media, prompt/model/tool/time provenance, hash, successful decode and continuity QA.
3. Exact voice take reviewed; commercial-use rights evidenced for model, dataset and outputs.
4. Arabic/English subtitle tracks reviewed and hash-bound.
5. Final mix and final MP4 validated for duration, frame rate, dimensions, audio and full decode.
6. Thumbnail/metadata/credits and release package complete.
7. YouTube publication remains disabled unless separately authorized.

## Current verified mismatch to resolve
The current `production/prompts.json` title is “The Well That Remembers the Future”, while `episodes/episode-001-main.json` title is “The Lost Time Key”. The director reports this as a continuity warning and does not rewrite either source automatically. Resolve the intended approved title and align prompts before generating shots.
