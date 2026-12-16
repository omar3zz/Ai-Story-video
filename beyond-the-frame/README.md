# Beyond the Frame — ما وراء اللقطة

A Remotion starter for the first 30-second vertical episode, **مفتاح الزمن الضائع**.

## Current implementation
- 1080×1920, 120 fps, 3600 frames (30 seconds).
- Four timed sections: desert/compass (0–10s), portal transition (10–20s), mysterious door (20–27s), cliffhanger outro (27–30s).
- Arabic title cards and procedural motion-graphic visuals.
- No paid APIs, credentials, or external assets are required for the initial render.

> The visuals are a procedural storyboard/prototype, not generated photorealistic footage. Replace or augment them with original/licensed image or video assets before publishing for a more cinematic result.

## Requirements
- Node.js 18.18+ (Node 20 LTS recommended)
- npm
- FFmpeg installed and available on PATH (Remotion bundles its own encoder workflow, but FFmpeg is useful for audio mastering and post-processing).

## Run locally
```bash
cd beyond-the-frame
npm install
npm run dev
```

## Render
```bash
npm run render:episode1
```
Output: `out/episode-001.mp4`

## Optional audio
Put your own narration/music assets in `public/audio/` and integrate them into the composition. Only use audio you own or are licensed to use. Do not commit API keys or private credentials.

## Next production steps
1. Replace the procedural storyboard layers with generated/owned cinematic scene assets.
2. Record or generate Arabic narration and add timed subtitles.
3. Add sound design and mix to platform-safe loudness.
4. Render and inspect the MP4 on mobile before publishing.

## License
Project source: MIT. Remotion itself is distributed under its own license and terms; review those terms for your intended use before commercial deployment.