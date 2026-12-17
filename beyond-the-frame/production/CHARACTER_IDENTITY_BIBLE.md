# Beyond the Frame — Character Identity Bible
## Hero character: The Explorer (provisional production name)

**Purpose:** lock one reusable visual identity for the lead character across Episode 01 and future episodes. This document is a production specification, not a claim that final character artwork or a trained identity model already exists.

## 1. Design direction

- **Format/style:** high-end stylized 3D animated adventure film; cinematic materials and lighting, expressive readable face, believable anatomy and cloth. Avoid photoreal live-action and avoid toy-like proportions.
- **Age/read:** young adult male explorer.
- **Face:** original Egyptian/Arab-inspired character design; warm medium-olive complexion; defined but approachable facial structure; dark expressive brown eyes; straight-to-softly angular nose; natural brows; subtle short stubble. Keep facial proportions, eye spacing, nose, jawline, hairline and stubble pattern unchanged across shots.
- **Hair:** dense, short-to-medium black hair, naturally tousled, slightly windswept; no sudden hairstyle changes.
- **Expression range:** curiosity, concentration, restrained fear, surprise, determination and awe. Expressions may change; underlying facial geometry must not.
- **Silhouette:** practical, athletic-average build; compact rugged backpack; recognizable jacket silhouette.

## 2. Locked costume and props

- Weathered charcoal-brown / dark umber travel jacket with a raised soft collar, visible seams and worn fabric edges.
- Dark utility trousers with practical pockets; dark rugged hiking boots.
- Compact dark brown/charcoal expedition backpack with two shoulder straps and restrained metal buckles.
- Simple dark wristwatch on the left wrist.
- Hero prop: circular aged-brass compass with a glass face and a small star-shaped needle. The compass design, scale, metal finish and needle color must remain consistent. It may emit a restrained cyan reflection when active.
- No random jewelry, sunglasses, hats, logos or costume redesign unless a later episode explicitly motivates a change.

## 3. Color and lighting identity

- Character base palette: charcoal, dark umber, aged leather brown and muted brass.
- Mystery accent: restrained cyan/blue reflected from the compass.
- Environment contrast: warm desert amber/gold against midnight navy/obsidian shadows.
- Preserve natural skin tone under different lighting; lighting may change but must not recolor the character's identity.

## 4. Continuity rules

1. Use the approved master character reference as the identity source for every generated shot.
2. Keep face geometry, hairline, hairstyle, body proportions, jacket, backpack, watch and compass unchanged.
3. Create front, 3/4, profile, rear and full-body turnaround references before final production.
4. Create expression references from the same master identity; do not independently redesign the face for each expression.
5. For multi-shot sequences, reuse the same 3D character asset whenever possible. A 3D rig is preferred over regenerating a new character image for each shot.
6. Keep screen direction, handedness and prop continuity consistent. The compass is held in the same hand within a continuous scene unless an on-screen handoff occurs.
7. Do not use the hooded figure as a substitute for the Explorer. The hooded figure is a separate character identity.

## 5. Episode 01 supporting character — The Hooded Figure

- Tall, slender silhouette in a deep midnight-navy hooded cloak.
- Face remains concealed; only a faint cool-blue glint may appear when the figure turns.
- First appears as a portal reflection. Do not reveal a readable face or identity in Episode 01.
- Cloak silhouette, hood depth and blue glint must remain consistent whenever the figure reappears.

## 6. Reference-sheet deliverables

Before approving the hero asset, produce:
- Neutral front portrait, 3/4 portrait and profile portrait.
- Full-body front, side and rear turnaround.
- Five expressions: neutral, curious, afraid, determined, astonished.
- Prop close-ups: compass, backpack straps/buckles and wristwatch.
- One neutral studio-lit sheet plus one cinematic desert-lighting test.

The master sheet must be reviewed for facial and costume consistency before it is used as a production reference.

## 7. Free/open-source production route

Preferred local/open-source route:
- **ComfyUI** for node-based image workflows.
- **Stable Diffusion-compatible checkpoint** with a license checked for the intended use.
- **IP-Adapter / reference-image conditioning** as a visual consistency aid; it is not a guarantee of identical identity.
- **Blender** for a reusable 3D model, rig and animation; this is the strongest continuity option once a model exists.
- **FFmpeg** for assembly, audio mix and final encode.

A free hosted GPU is not guaranteed. If no free GPU session is available, prepare prompts, reference sheets and Blender assets locally, or use a lower-resolution preview workflow. Do not trigger paid generations or claim a finished asset until an actual output has been created and inspected.

## 8. Character generation prompt

"Create an original young adult male Egyptian/Arab-inspired 3D animated adventure explorer, high-end cinematic feature-animation quality, warm medium-olive skin, expressive dark brown eyes, dense short-to-medium naturally tousled black hair, subtle short stubble, consistent distinctive face, charcoal-brown weathered travel jacket with raised soft collar, dark utility trousers, rugged dark boots, compact dark expedition backpack, simple dark wristwatch, holding a circular aged-brass compass with a star-shaped needle. Full-body three-quarter view, neutral readable pose, believable anatomy, detailed cloth and leather materials, cinematic soft key light, restrained amber and cyan accents, clean uncluttered background. Original character design, not based on a named actor or existing copyrighted character."

**Negative constraints:** "different face, changing hairstyle, changing jacket, changing backpack, extra accessories, sunglasses, hat, logo, duplicate limbs, malformed hands, distorted compass, exaggerated child proportions, plastic toy finish, random neon colors, text, watermark."

## 9. Approval status

- Identity specification: **defined in this document**.
- Final generated master reference sheet: **not yet created**.
- Base 3D character and rig: **created as a provisional candidate; wardrobe is still a geometric blockout and needs inspection**.
- Identity consistency test across three animated shots: **not yet run**.
- Do not mark these production deliverables complete until the corresponding files exist and have been inspected.
