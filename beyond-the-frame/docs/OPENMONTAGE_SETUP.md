# OpenMontage integration — Beyond the Frame

Upstream project: https://github.com/OpenMontageInc/OpenMontage
License: GNU AGPL-3.0. Read upstream LICENSE before modifying, redistributing, or offering a modified network service.

## Integration decision

Use OpenMontage as the agent-driven production toolkit, while retaining this repository's existing Remotion composition until the OpenMontage cinematic pipeline is installed and verified. The setup helper clones upstream into `vendor/OpenMontage`; it does not copy upstream source into this repository, preserving upstream history and notices.

## Install

From the repository root on a compatible computer:

```bash
bash beyond-the-frame/scripts/setup-openmontage.sh
```

Prerequisites: Python 3.10+, FFmpeg, Git, make, and Node.js 22.23.4+ (or a supported patched 24.x/26.x release). Installation needs internet and can take several minutes. It does not create API keys or start paid generation.

## Episode 01 production brief

- Series: Beyond the Frame — ما وراء اللقطة
- Episode: 01 — مفتاح الزمن الضائع
- Delivery: YouTube Shorts, 9:16, 1080×1920, 30 fps, 30 seconds
- Language: Egyptian Arabic
- Genre: Mystic Sci-Fi
- Emotional arc: mystery → wonder → escalation → unresolved cliffhanger
- Source mode: still-led/generated support until actual motion footage is available
- Final delivery promise: motion-required. Do not label a still-image animatic as finished cinematic footage.

### Beat map

1. 00:00–00:10 — A lone traveler in a moonlit desert finds an ancient brass compass. A luminous portal begins to open. Hook caption: «لقى بوصلة بتفتح بوابة.. واللي حصل بعدها محدش توقعه».
2. 00:10–00:20 — The traveler approaches; the desert transitions into a vast alien corridor. Caption: «الخطوة الأولى بدأت.. والرحلة قلبت الموازين».
3. 00:20–00:27 — The traveler faces a monumental sealed gateway with faint pulsing runes.
4. 00:27–00:30 — Cliffhanger: «الباب ده ليه مفتاح.. هنشوفه في الحلقة الجاية» plus series mark «BEYOND THE FRAME | ما وراء اللقطة».

### Continuity and audio

Keep the same traveler silhouette, cloak and brass compass in every shot. Palette: midnight navy, cyan portal light, aged brass. Use slow push-ins and forward tracking, with Arabic typography added during composition (never baked into generated images). Audio direction: Egyptian Arabic suspense narration, desert wind, compass activation, portal swell, low architectural rumble, restrained final impact, and dark ambient royalty-free music.

## Mandatory OpenMontage workflow

1. Read `AGENT_GUIDE.md`, `PROJECT_CONTEXT.md`, `pipeline_defs/cinematic.yaml`, and the cinematic stage-director skills.
2. Run registry preflight and report actually available tools, providers, costs and local resource requirements.
3. Build the brief and proposal; stop at approval gates.
4. Build script and scene plan; approve one sample per scene before batch production.
5. Use real motion clips for the motion-required final. If only stills are available, label as an animatic and request approval before downgrading.
6. Use the approved composition runtime; do not silently swap Remotion/HyperFrames/FFmpeg.
7. Validate with ffprobe and full decode; check dimensions, frame rate, duration, subtitle safe margins, narration intelligibility and audio peaks.
8. Export MP4, thumbnail and publishing metadata. Do not publish without explicit approval.

## Status

The existing repository has a Remotion storyboard prototype. OpenMontage has been inspected upstream but is not installed or executed in this GitHub branch yet. The setup helper is committed separately. No cloud provider has been selected and no paid media generation has been started.
