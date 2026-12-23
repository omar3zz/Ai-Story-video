# Beyond the Frame — Hero Character Lock

**Identity key:** `BTF-EXPLORER-2069`  
**Version:** `1.0.0-candidate`  
**Canonical design source:** `CHARACTER_IDENTITY_BIBLE.md`  
**Canonical generator parameters:** `hero-character.ara.json`  
**Status:** DESIGN LOCKED · MODEL VISUAL APPROVAL PENDING

## What is locked

The Explorer is one recurring adult male character. All episode shots and future character renders must derive from the same canonical character asset and identity source. Do not regenerate a new face independently per shot.

- Warm medium-olive skin; dark brown eyes; dense naturally tousled black hair; subtle short stubble.
- Same face geometry, eye spacing, nose, jawline, hairline, hair silhouette and stubble pattern in every appearance.
- Weathered charcoal-brown / dark-umber travel jacket with raised soft collar.
- Dark utility trousers and dark rugged hiking boots.
- Compact dark expedition backpack with two straps and restrained metal buckles.
- Simple dark watch on the left wrist.
- Circular aged-brass glass-faced compass with a star-shaped needle; restrained cyan reflection only when narratively active.
- No hat, sunglasses, logos, random jewelry, extra accessories or unexplained costume changes.

## Asset identity and reuse

1. The generated Ara 3D GLB from `hero-character.ara.json` is the candidate master model.
2. Once the build artifact passes visual review, copy the approved GLB into the versioned production asset location and record its SHA-256 in the asset manifest.
3. Use that exact model for Remotion/Blender shots wherever possible. If a shot must use image/video generation, attach the approved master reference and preserve the locked design.
4. Do not silently replace the master model. Any redesign requires a new version and an explicit continuity review.
5. The Hooded Figure is a separate supporting character and must never be substituted for the Explorer.

## Approval gate (fail closed)

This lock freezes the design specification, not the visual approval status of an uninspected model.

The candidate is **not approved for episode use** until the actual GLB and preview are inspected for:
- recognizable face and consistent proportions;
- correct hair, stubble, skin tone and costume palette;
- backpack, left wristwatch and compass visibility/presence;
- no malformed geometry, duplicate limbs, broken rig or severe clipping;
- usable front, 3/4, side and rear views;
- a successful motion test without mesh/rig breakage.

After review, update this file with the approved artifact name, SHA-256, review date and reviewer decision. Until then keep status at `DESIGN LOCKED · MODEL VISUAL APPROVAL PENDING`.

## Production rule

Every shot manifest must reference `BTF-EXPLORER-2069` and the approved master asset version. A shot that drifts from the identity is rejected and regenerated; do not fix continuity by changing the canonical character.


## 2026-12-23 candidate update

A new 2D concept/reference sheet was generated and recorded in `HERO_REFERENCE_SHEET_CANDIDATE.md`. It is a design candidate only; it is not a canonical image, rigged character, GLB, or approved episode asset. The existing approval gate remains unchanged and closed.
