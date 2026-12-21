# Pinterest integration — Beyond the Frame

## Scope
Pinterest is a two-lane part of production:
1. **Research / visual development:** maintain a separate visual reference board per story world and collect references for environments, lighting, color, props, composition and costume. References are inspiration only; do not download/reuse third-party images in the episode without a clear license.
2. **Per-episode distribution:** generate a title, description, keywords and a vertical cover image for each episode. When Pinterest API credentials and a publicly reachable HTTPS cover URL are configured, the exporter can create/find the series board and publish an image Pin linking to the episode.

## Current implementation
- `scripts/pinterest_episode_export.py` writes `out/pinterest/pin-draft.json` and `out/pinterest/research-searches.md` with focused Pinterest searches for the story world.
- Publishing is conditional; without the OAuth token and public cover URL it stays in draft mode.
- Uses Pinterest API v5 endpoints for boards and Pins.
- No token is stored in source control. Required GitHub Actions secret: `PINTEREST_ACCESS_TOKEN`; optionally set `PINTEREST_VIDEO_URL` to the public episode destination URL. The workflow extracts a cover frame and sends it as Pinterest `image_base64` media, so no public image host is needed.
- OAuth app must have appropriate Pinterest API scopes (boards:read, boards:write, pins:write). Tokens may expire and require a secure refresh-token process.
- Do not publish until the generated cover has been checked for identity continuity, safe margins, legible text and rights.

## Important limitation
Pinterest visual research and API publishing are separate capabilities. A token alone is not enough: This integration publishes the generated episode cover as an image Pin, not a video Pin. Video Pins require Pinterest's separate media-upload flow and a hosted cover image.

## Free-only and rights policy
- Never use paid image generation credits for Pin artwork.
- Prefer original episode frames/cover compositions and properly licensed CC0 assets.
- Third-party Pinterest images are reference material, not automatically licensed production assets.
- Keep all Pins as drafts when rights, visual QA, OAuth scopes or destination URL are unresolved.
