# THE EXPLORER — Visual Reference Candidate v1

**Character ID:** `BTF-EXPLORER-2069`  
**State:** `REFERENCE_CANDIDATE — NOT CANONICAL / NOT APPROVED`  
**Purpose:** Visual continuity guide for generating still candidates and shot tests. This document does not approve an image, rig, model, or footage.

## Locked identity

- Adult male explorer, medium warm olive skin.
- Dark brown eyes; dense, naturally tousled black hair with loose curls; short, neat dark stubble.
- Face proportions and hairline must remain identical across all shots.
- Rugged dark brown / charcoal travel jacket with raised collar and realistic stitched panels.
- Dark charcoal shirt, dark olive utility trousers, rugged dark hiking boots.
- Practical dark expedition backpack with believable shoulder straps.
- Simple watch on the **left wrist**.
- Aged round brass compass with a star-shaped needle. The compass is a story-critical prop and must retain the same design, scale and patina.

## Generated turnaround reference

A studio turnaround candidate was generated on 2026-12-19 with front, three-quarter and profile views plus a face close-up and compass inset. It is a **visual direction candidate only**. It is not yet stored as the canonical binary asset in this repository and has not been approved by a human reviewer. Do not silently treat it as a final character master.

## Continuity rules

1. Reuse the exact approved character reference image / image reference in every generation call. Do not prompt a new face from text alone.
2. Preserve face, hair, skin tone, jacket, shirt, trousers, boots, backpack, left wristwatch and brass compass.
3. No glasses, hats, hoodies, cloaks, alternate outfits, jewelry changes, or unexplained age changes.
4. Do not create extra versions of the Explorer except the story-required statues / second figure; these must read as the same identity, not a similar-looking actor.
5. For scene 7, the second Explorer remains back-to-camera; do not reveal a different face.
6. Reject frames with facial drift, costume drift, malformed hands, missing compass, wrong wrist, broken backpack geometry, or inconsistent lighting direction.
7. Keep the camera language cinematic and motivated: stable screen direction, deliberate movement, match cuts on compass/star/door shapes, no random zoom transitions.

## Base prompt

`Use the supplied approved BTF-EXPLORER-2069 reference image as the exact identity and wardrobe source. Preserve the same adult male face, olive skin, dark eyes, tousled black curly hair, short stubble, dark rugged travel jacket, charcoal shirt, dark olive utility trousers, hiking boots, expedition backpack, left-wrist watch, and aged round brass star-needle compass. Photorealistic cinematic science-fiction mystery, natural anatomy, physically plausible materials, consistent face and costume, motivated camera composition, restrained cyan supernatural light, atmospheric practical lighting. This is the same character, not a redesign.`

## Negative prompt

`different person, face variation, different hairstyle, clean-shaven, long beard, pale skin, glasses, hat, hoodie, cloak, bright modern clothes, missing backpack, missing compass, compass on wrong side, watch on right wrist, extra fingers, malformed hands, duplicate limbs, plastic skin, toy-like fabric, cartoon, anime, text, watermark, logo, random costume details, overexposed cyan glow, arbitrary camera distortion`

## Scene-specific shot intent

| Scene | Visual intent | Camera / continuity |
|---|---|---|
| 01 | Pre-sunset desert; hand uncovers brass compass; needle turns toward his chest | Macro insert, then restrained face reaction; preserve compass design |
| 02 | Faint cyan line travels from compass to boots and reveals buried stone circle | Low tracking shot; light responds to his foot movement |
| 03 | Compass star matches stone engraving; three knocks; sand rises against gravity | Slow motivated push-in; no random camera shake |
| 04 | Sand transforms continuously into dust in black-stone corridor; lights turn and extinguish behind him | One continuous forward movement; compass points backward |
| 05 | Stone statues share the exact Explorer identity and wardrobe; each holds a broken matching compass | Slow lateral reveal; final statue opens one eye |
| 06 | Statue remains still; cyan outline reveals massive door; compass heats and points toward it | Controlled reverse / push; no statue movement except eye |
| 07 | Door slit reveals same desert at night and a second Explorer from behind | Back view only; do not reveal second face; compass needle breaks; cut to black |

## Approval checklist

A reviewer must inspect the actual generated stills and, separately, motion tests:

- [ ] Face identity and hair match the reference.
- [ ] Wardrobe silhouette, fabric and colors match.
- [ ] Backpack and straps are plausible and consistent.
- [ ] Left wristwatch is present and on the correct wrist.
- [ ] Brass compass is the same prop and is held correctly.
- [ ] Hands, face and anatomy are clean.
- [ ] Lighting and screen direction are coherent with adjacent shots.
- [ ] Motion test has no face morphing, clipping, or costume deformation.

**Approval policy:** A candidate remains unapproved until a named reviewer records the exact asset SHA-256, decision, date and notes in the asset manifest. Never fill approval fields automatically.
