# Pinterest Visual Research Workflow — Beyond the Frame

Status: DESIGN SPECIFICATION — NOT CONNECTED TO A PINTEREST ACCOUNT OR API.

## Decision
Pinterest is useful as an optional visual-research and moodboard layer, but it is not required to generate, render, or validate episodes. It must never become a production dependency or block the free video pipeline.

## Per-series and per-episode structure
- One board per series/season: `BTF / <Series> / Season <N>`.
- One section per episode, containing references for environment, lighting, palette, composition, props, and atmosphere.
- Each episode receives a local `pinterest-references.json` manifest containing source URLs, creator/source attribution where visible, the visual attribute being studied, and a rights/reuse status.
- The show bible remains canonical. Pinterest references may inspire production prompts but may not override the locked hero identity, costume, compass, or continuity rules.

## Safe use
- Use Pinterest pages as discovery links and inspiration references only.
- Do not scrape Pinterest, bypass access controls, download/repost Pins, or train/clone a character from another creator's artwork.
- Recreate only the general visual principles (lighting, palette, framing, atmosphere) with original assets.
- Any third-party image used in a finished video requires separately verified permission or a compatible license and recorded attribution.
- Do not publish Pins automatically. Account connection, board creation, and posting require an authorized Pinterest API integration and explicit account authorization.

## Free-first integration plan
1. Generate episode-specific search phrases from the script and continuity bible.
2. Create Pinterest search links for each category (environment, lighting, palette, props, composition).
3. Record selected reference URLs in the episode manifest; keep this step optional and non-blocking.
4. Convert approved visual observations into original prompts for the production pipeline.
5. Store the research manifest and prompt decisions with the episode QA package.

## Required manifest fields
`series`, `season`, `episode`, `board_name`, `sections`, `references[]` with `url`, `category`, `visual_observation`, `creator_attribution`, `reuse_rights_status`, and `used_in_final_video`.

## Current limitation
No Pinterest OAuth credentials or connected Pinterest action are available in this repository workflow. Therefore this specification does not claim that a board has been created, that Pinterest has been queried, or that Pins have been published.
