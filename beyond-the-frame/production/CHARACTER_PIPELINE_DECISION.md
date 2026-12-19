# Beyond the Frame — Character Pipeline Decision

Date: 2026-12-16
Branch: `beyond-the-frame`
Status: **technical direction selected; character asset not yet built or approved**

## 1. Why the Ara 3D candidate is not the master character

The latest Ara 3D workflow completed schema export, GLB generation, Blender import/render, MP4 validation and artifact upload. The resulting full-body preview is technically usable as a pipeline smoke test, but its visible costume and silhouette do not satisfy the series identity brief. It is therefore retained as a technical experiment only and must not be used as the canonical character or as an episode reference.

The official schema also confirms that Ara's preset and garment vocabulary is constrained. A successful export does not prove that a requested custom travel jacket, backpack construction, face identity or compass prop has been realized.

## 2. Canonical design reference — conflict to resolve

The repository currently contains conflicting creative descriptions:

- `production/CHARACTER_IDENTITY_BIBLE.md`: young adult male explorer, charcoal-brown travel jacket, utility trousers, boots, compact backpack, wristwatch and brass compass.
- `docs/CHARACTER_CONTINUITY_BIBLE.md`: hooded explorer, dark cloak layered over rugged clothing, gloves/forearm protection, large backpack and cyan-lit compass; it references a poster.
- `episodes/episode-001.json`: dark travel silhouette and brass compass in a 30-second lost-time-key story.
- `episodes/EP001_LOST_TIME_KEY_STORYBOARD.md`: a different hourglass / frozen-time / hooded-figure story with a 34–38 second target.

Do not silently combine these designs. Until the story owner explicitly approves a single visual reference and story version, the safer production default is the latest structured episode manifest plus the jacketed explorer identity bible; the hooded-cloak concept remains a separate, unapproved alternate.

## 3. Recommended free character-generation stack

Use **MPFB2 inside Blender 4.2 or newer**, then **Rigify**, rather than relying on Ara presets for the final design.

Reasons:
- MPFB2 is actively maintained in the MakeHuman Community GitHub organization and is designed to run inside Blender.
- MPFB2 documents support for generating a human base mesh and adding a Rigify metarig / generated rig.
- MPFB2's own license file separates GPLv3 source code from CC0 bundled character assets and states that generated outputs are the user's data. Keep those license boundaries documented; independently sourced clothing, hair, textures and props still require their own license checks.
- Rigify is bundled with Blender and licensed GPL; it provides a reusable character rig with facial rig capabilities.

Primary project: https://github.com/makehumancommunity/mpfb2
MPFB2 documentation: https://static.makehumancommunity.org/mpfb/docs.html
Rigify manual: https://docs.blender.org/manual/en/latest/addons/rigify/index.html

Do not start with archived MB-Lab as the production dependency. Its original repository is archived and the maintainers describe MPFB2 / the newer MakeHuman workflow as the successor direction.

## 4. Production asset plan

1. Pin a Blender 4.2+ runtime in CI; do not assume the runner's apt Blender package is new enough.
2. Install MPFB2 and enable Rigify in the Blender runtime.
3. Generate one base human with fixed body proportions, face settings, skin and hair parameters. Save the source `.blend` as the master.
4. Create or fit the approved travel jacket, trousers, boots and backpack as separate fitted garments/props. Do not rely on a generic preset to imply these assets exist.
5. Create the brass compass as a separate modeled prop with a stable origin, dimensions, materials and hand attachment point.
6. Generate the Rigify rig, bind garments and props, and test idle / walk / reach / turn actions.
7. Export a canonical rigged FBX or GLB plus the editable `.blend`; preserve the source rig and materials.
8. Render a neutral front / 3-quarter / profile / rear turnaround and a 5–8 second motion test.
9. Compare face, hairline, jacket silhouette, backpack, watch and compass across beginning / middle / end frames. Reject identity drift before episode production.

## 5. CI acceptance gates

The candidate workflow must fail if:
- Blender is below 4.2 or MPFB2 / Rigify cannot be imported.
- The generated file lacks a mesh or armature.
- The expected master `.blend`, rigged export or reference renders are missing.
- The character is not framed full-body in the turnaround.
- Required props or garment objects are missing.
- A motion test cannot be decoded or does not contain the expected duration / frame rate.

Technical success is not creative approval. The final approval still requires visual inspection of the rendered turnaround and motion test.

## 6. Release discipline

- Keep the episode creative preflight fail-closed until real shot assets exist and voice performance is auditioned.
- Do not claim a finished episode from a character preview, storyboard, still-image sequence or skipped render job.
- Do not trigger paid generation services or use a negative-credit account.
- Preserve the current Ara workflow as a separate experiment until the MPFB2 pipeline produces a better, inspected master asset.


## 7. Updated clothing implementation research (2026-12-19)

The first dressed candidate was rejected because it used ellipsoid/cube wardrobe blockouts and nearest-vertex weight transfer. The next candidate now extracts garment shells from the MPFB2 surface and binds them to the same Rigify deform rig. This is an improvement in topology and deformation continuity, **not final garment approval**.

The official MPFB2 ClothesService documentation describes a stronger long-term asset workflow:
- Fit a clothing mesh using an MHCLO mapping (three base-mesh vertices, barycentric weights and offsets).
- Interpolate Rigify bone weights from the basemesh to the garment through that mapping.
- Use delete groups / masks to hide covered body faces and avoid body poke-through.
- Author reusable clothing assets through MakeClothes and validate meshes before generating MHCLO data.

References:
- MPFB2 ClothesService API: https://github.com/makehumancommunity/mpfb2/blob/master/docs/services/clothesservice.md
- MPFB2 MakeClothes workflow: https://github.com/makehumancommunity/mpfb2/blob/master/docs/ui/create_assets/makeclothes.md
- MPFB2 MakeClothes asset workflow: https://github.com/makehumancommunity/mpfb2/blob/master/docs/ui/create_assets/index.md

The open-source OpenSew 2 project offers pattern drafting, garment sewing, cloth simulation and weight transfer, but its current README targets Blender 5.2. Do not add it to the pinned Blender 4.2 CI until compatibility is verified:
- https://github.com/MarcelloMorettoni/opensew-2

Immediate implementation remains Blender/MPFB2-native to avoid a new dependency. The fitted-shell candidate must be inspected for silhouette, body poke-through, material quality and deformation. The next production-quality iteration should replace the shell-derived garments with reusable MHCLO clothing assets and explicit delete masks.
