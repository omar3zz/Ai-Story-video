# Episode 001 — Cinematic Shot Prompt Pack V1

Status: **PRODUCTION CANDIDATE — NOT APPROVED FOR GENERATION OR RELEASE**
Episode: `episode-001-main` · Character: `BTF-EXPLORER-2069`
Target: 1920×1080, 16:9, 24 fps preferred for generated footage (conform to 30 fps timeline), cinematic photorealism.

## 1. Identity lock — apply to every shot

Use the exact same adult male Explorer from the approved character reference once one is approved. Medium warm olive skin; dark brown eyes; dense tousled wavy black hair; light natural beard/stubble. Wardrobe is fixed: charcoal-brown travel jacket with raised collar, charcoal shirt, dark olive utility trousers, dark hiking boots, practical expedition backpack and straps, simple watch on the left wrist. The hero prop is the same aged circular brass compass with a small star-shaped needle. Preserve facial geometry, age, hairline, skin tone, body proportions, clothing construction, watch, backpack and compass across every frame. No redesign between shots.

**Important:** the current character reference is still a candidate. Do not treat generated likenesses as canonical until a human approves one master turnaround and its SHA-256 is recorded in `HERO_ASSET_MANIFEST.json`.

## 2. Global visual language

Grounded cinematic mystery / science-fiction, tactile materials, restrained supernatural effects, physically motivated light, coherent geography and screen direction. Desert palette: muted ochre, charcoal, weathered brass. The compass anomaly is the only saturated cyan accent. Naturalistic skin and fabric; realistic hands and object contact; atmospheric depth without hiding story information.

Camera movement must have a motivation: slow push-in for discovery, lateral reveal for new information, controlled rack focus for a clue. Prefer one readable action per shot. Maintain eyelines, compass orientation, light direction and geography across adjacent shots. Leave clean dialogue windows; do not let effects obscure faces or the compass.

## 3. Shot prompts

### Scene 01 — The compass (35 seconds)
Wide establishing frame at pre-sunset in a vast empty desert. The Explorer kneels beside a shallow patch of disturbed sand. Begin with wind shaping the foreground dunes; make a slow, deliberate push toward his hands as he uncovers a weathered circular brass compass. Cut to a macro insert: fine scratches, dust caught in engraved grooves, a small star-shaped needle rotating by itself and settling toward the Explorer's chest. End on his restrained reaction, not exaggerated fear. Warm low sun, long shadows, quiet wind, no cyan portal yet, no music-led spectacle.

### Scene 02 — The buried circle (30 seconds)
Continue the same location, wardrobe, compass and light continuity. Medium low-angle shot as a thin cyan line leaks from the compass and travels over the sand toward the Explorer's boots. Track the line at ground level; it reveals sections of an ancient stone circle buried under the sand. The Explorer follows it with one cautious step. Keep the glow narrow, dim and physically reflected on nearby sand and boot leather. No giant beams, no floating runes, no sudden location change.

### Scene 03 — The answer (35 seconds)
Overhead-to-medium controlled move revealing the complete engraved stone circle. Its central engraving matches the star motif on the compass exactly. Hold three distinct beats for three separated stone knocks. The Explorer raises the compass over the center; sand grains begin to rise slowly against gravity in a localized spiral. Build tension through a measured push-in and subtle sound escalation. Preserve readable hand anatomy and stable compass geometry; the effect must clearly originate at the circle.

### Scene 04 — The corridor (35 seconds)
A continuous, motivated transition: the rising sand fills frame, then resolves into fine dust inside an ancient black-stone corridor. The transformation must feel like one spatial passage, not a random flash transition. The Explorer stands in the corridor, same clothing and gear. Suspended practical lights turn toward him one after another and extinguish behind him, creating a readable depth progression. Insert the compass: its needle now points backward, toward the way he came. Cool charcoal environment; cyan accents remain thin and controlled.

### Scene 05 — The statues (40 seconds)
Slow lateral reveal down the corridor. Several stone statues have the Explorer's exact approved face and clothing silhouette, weathered as carved stone, each holding a broken brass compass with the same star motif. Rack focus from the living Explorer in foreground to the statues in depth. The final statue opens one eye with minimal movement and says, in Egyptian Arabic, **«اتأخرت»**. Do not animate all statues; do not create grotesque faces or duplicate extra limbs. Hold a clean close-up long enough for the line to land.

### Scene 06 — The door (35 seconds)
The statue remains still after speaking. Its voice is heard in the corridor space while the camera slowly reveals a massive sealed stone door behind it. A thin cyan line traces the door's outline, as if the compass is finding a hidden seam. Close on the Explorer's hand: the brass compass warms and the needle turns toward the door. The Explorer reacts with quiet recognition and caution. Keep the statue, door and Explorer in consistent spatial relation.

### Scene 07 — The warning (25 seconds)
The massive door opens only a narrow slit. Through it: the same desert at night, not a new unrelated world. A second Explorer is visible only from behind, with the same silhouette and fixed wardrobe, standing far away in the night desert. Do not reveal the second figure's face. A second voice whispers in Egyptian Arabic: **«لو سمعت صوتي… متصدقنيش»**. Extreme close-up: the compass needle fractures. Cut to black immediately after the break; leave a short clean audio tail. No explanatory title card and no premature reveal.

## 4. Negative prompt — every scene

Different person, face drift, changing age, changing skin tone, straight hair, shaved head, heavy beard, glasses, hat, hood, cloak, armor, modern tactical gear, changed jacket, changed trousers, missing backpack, missing left wristwatch, different compass, rectangular compass, oversized glowing device, extra fingers, fused fingers, malformed hands, duplicated limbs, floating props, inconsistent shadows, random camera shake, whip-pan without motivation, arbitrary zoom, jumpy transitions, flicker, frame morphing, melted architecture, illegible symbols, excessive particles, oversaturated neon, cartoon, anime, plastic skin, beauty retouching, text, watermark, logo, subtitles burned into image.

## 5. Generation and review protocol

1. Generate a **single still per scene first** using the approved master character reference and the scene prompt.
2. Reject the still if face, wardrobe, compass, hands, anatomy, composition or lighting continuity fails.
3. Record provider/model/version/seed, generation timestamp, still path and SHA-256. Never invent provenance.
4. Human-review the still and record reviewer, timestamp and hash-bound decision.
5. Only then animate the approved still into a clip. Use restrained motion and preserve the composition and identity.
6. Probe each clip with FFprobe; verify duration, dimensions, frame rate, decode integrity, audio policy and SHA-256.
7. Human-review the clip for identity drift, temporal artifacts, motion, continuity and story readability.
8. Do not change a scene to `APPROVED` without all required evidence. Keep failed candidates for audit, but never stage them as final footage.

## 6. Release rule

This prompt pack is production guidance, not evidence of generated assets. No scene is approved by the existence of a prompt. Final rendering remains blocked until the canonical character, seven reviewed stills/clips, reviewed Egyptian Arabic voice, documented commercial-use rights, reviewed subtitles and final media checks are complete.
