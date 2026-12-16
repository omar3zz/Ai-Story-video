# Ara 3D Gen integration — Episode 01

## Decision

Ara 3D Gen is the selected free/open-source character and animation candidate pipeline for a first rigged hero asset. It provides a browser character builder, Ara Studio, a CLI exporter and a JavaScript library. The upstream README describes 261 animation clips, a rigged humanoid export (GLB/FBX), up to five Studio scenes and MP4 export. Source code is MIT; the upstream README states its MakeHuman-derived character data is CC0. Verify every additional asset pack and voice license separately.

Upstream: https://github.com/olatunde85/3d-gen
Builder: https://ara3dgen.com/app/
Studio: https://ara3dgen.com/studio/
Docs: https://ara3dgen.com/docs/

## What we will use it for

1. Generate one repeatable rigged adult male adventurer candidate and export GLB.
2. Use a consistent rig and animation clips for walk, idle, look-around, talk, reach/pick-up and reaction shots.
3. Import the same hero into each scene so the face, body and animation skeleton do not get regenerated independently.
4. Use Ara Studio for rapid blocking and a first editable MP4 assembly, then evaluate whether its set/camera/acting controls meet the series' cinematic requirements.
5. If Studio's directing limits are insufficient, use the exported GLB and animation clips in the existing Three.js/Remotion pipeline, with custom portal, compass, sand, time-freeze and camera choreography.

## Important fit gap

The approved character continuity bible describes a dark hooded cloak, weathered layered travel clothing, short dark beard, large worn backpack and antique brass cyan compass. A generic Adventurer preset is only a rig/mesh starting point. It is not the approved final hero. The exported candidate must be reviewed against the user's character reference; costume, face, hood, beard, backpack and compass must be customized or modelled before the character is marked approved.

Ara Studio's documented film limit is five scenes, up to 60 seconds per scene, and five characters. Its own sets and camera/animation controls are promising for blocking. It is not yet proven to deliver the exact stylized animated-feature look or the custom time-freeze portal choreography. Keep a quality gate; do not publish a generic placeholder.

## Automated candidate build

The GitHub Actions workflow `.github/workflows/ara-character-candidate.yml` uses the upstream CLI to export a rigged Adventurer candidate as GLB and stores it as a 14-day workflow artifact. It does not generate the finished episode. The workflow can be inspected here:

https://github.com/omar3zz/Ai-Story-video/actions/workflows/ara-character-candidate.yml

## Episode 01 production beats

- Compass close-up: needle turns toward the explorer.
- Cyan map line travels under the sand.
- Explorer hesitates, then reaches toward the gateway.
- Circular compass/prop match cut becomes the ancient portal.
- Sand rises and the entire environment freezes.
- A hooded reflection appears behind the explorer.
- The figure whispers: «رجّعت المفتاح… متأخر.»

Every shot must contain meaningful character, prop, environmental or camera movement. Use the same hero asset throughout. Egyptian Arabic narration must be natural and paced to the actual performance; keep the mysterious figure's whisper separate.

## Free-tier and reliability notes

- GitHub Actions hosted runner minutes and artifact retention depend on the account/repository plan and current GitHub limits. The workflow is an automated attempt, not a promise of unlimited free rendering.
- Ara's browser Studio is free according to its upstream project documentation, but phone-browser performance and final export reliability must be tested.
- No Luma generation is dispatched while the connected credit balance is negative.
- Replit app creation was unavailable because the connected Replit account returned `requires_active_subscription`; no Replit project was created.
- A candidate GLB artifact is not the finished MP4. Episode completion requires a valid rendered MP4, audio/video sync check, full decode check, stable character identity and creative review.


## First CI attempt

The first hosted-runner attempt exposed a setup-node cache configuration issue because this repository has no root lockfile. The workflow was corrected to install Node without requesting npm lockfile caching. The next push will validate the actual CLI export; no character artifact is claimed until that run succeeds.

The candidate CLI has now successfully downloaded the CC0 character data and generated a 39.1 MB, 131,522-triangle GLB in the hosted runner. The first run was cancelled before artifact upload because a subsequent push interrupted the workflow; the workflow now keeps the candidate build running across documentation updates. The next run must complete verification and upload before the GLB is considered delivered.


## Blender preview pipeline

The workflow now takes the same exported rigged GLB, imports it into Blender, builds a simple desert/portal/compass environment, assigns an available idle/walk/look animation when present, animates a camera move, renders a vertical H.264 MP4, and runs ffprobe plus a full FFmpeg decode check. This is a technical hero-motion preview, not the final six-shot episode or approved costume. The combined GLB + preview artifact is uploaded only if all checks pass.


## CI checkout correction

The first Blender preview attempt installed Blender and successfully generated the GLB, but Blender could not find the preview script because the workflow had not checked out the repository. The workflow now explicitly checks out source before running Blender. This correction is included in the next production workflow attempt.
