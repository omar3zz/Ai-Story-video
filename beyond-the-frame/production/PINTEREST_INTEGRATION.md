# Pinterest integration — Beyond the Frame

## Scope
Pinterest is a two-lane part of production:
1. **Research / visual development:** maintain a separate visual reference board per story world and collect references for environments, lighting, color, props, composition and costume. References are inspiration only; do not download/reuse third-party images in the episode without a clear license.
2. **Per-episode distribution:** generate a title, description, keywords and a vertical cover image for each episode. When Pinterest API credentials and a publicly reachable HTTPS cover URL are configured, the exporter can create/find the series board and publish an image Pin linking to the episode.

## Current implementation
- `scripts/pinterest_episode_export.py` writes `out/pinterest/pin-draft.json`.
- Publishing is conditional; without the OAuth token and public cover URL it stays in draft mode.
- Uses Pinterest API v5 endpoints for boards and Pins.
- No token is stored in source control. Required GitHub Actions secrets: `PINTEREST_ACCESS_TOKEN`, and optionally `PINTEREST_VIDEO_URL`; the cover URL is supplied as `PINTEREST_PUBLIC_IMAGE_URL`.
- OAuth app must have appropriate Pinterest API scopes (boards:read, boards:write, pins:write). Tokens may expire and require a secure refresh-token process.
- Do not publish until the generated cover has been checked for identity continuity, safe margins, legible text and rights.

## Important limitation
Pinterest visual research and API publishing are separate capabilities. A token alone is not enough: Pinterest's Pin API requires an image that Pinterest can fetch over HTTPS. The workflow must provide a stable, public image URL. Do not expose private GitHub Actions artifacts as if they were public image URLs.

## Free-only and rights policy
- Never use paid image generation credits for Pin artwork.
- Prefer original episode frames/cover compositions and properly licensed CC0 assets.
- Third-party Pinterest images are reference material, not automatically licensed production assets.
- Keep all Pins as drafts when rights, visual QA, OAuth scopes or destination URL are unresolved.
