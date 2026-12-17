# Beyond the Frame — ما وراء اللقطة

A Remotion production project for the first vertical episode, **مفتاح الزمن الضائع**.

## Production target
- 1080×1920, 30 fps, 30 seconds (900 frames).
- Egyptian Arabic narration, sentence-timed captions, cinematic sound design.
- Final footage must be real animated character/environment shots, not a slideshow or procedural motion-graphic substitute.

## Current state
- Story and shot timing are standardized in `episodes/episode-001.json` and `episodes/EP001_LOST_TIME_KEY_STORYBOARD.md`.
- The Remotion composition is an animatic / timing prototype only. It is not the final film.
- The reusable hero identity is specified in `production/CHARACTER_IDENTITY_BIBLE.md`; the 3D master still requires a successful build, visual inspection, rig test and approval.
- Voice audition is separate from CPU-based GitHub Actions. Do not accept a synthetic voice without listening to the full Egyptian Arabic performance.
- The final render gate remains closed until the character, scene assets, voice, captions, audio mix and full MP4 decode all pass.

## Run locally
```bash
npm install
npm run dev
```

## Render the animatic
```bash
npm run render:episode1
```
Output: `out/episode-001.mp4`.

This command renders the current animatic only. It must not be labeled or published as the finished animated episode.

## License and assets
Project source is MIT. Remotion and all external models, fonts, audio, character assets and plugins retain their own licenses. Review each asset's license before commercial use. Never commit API keys or private credentials.
