# Hero prototype visual QA — 2026-12-24

## Scope and evidence
- Repository: `omar3zz/Ai-Story-video`
- Branch: `beyond-the-frame`
- Workflow: [MPFB2 hero build run 51220820483](https://github.com/omar3zz/Ai-Story-video/actions/runs/51220820483)
- Artifact: `beyond-frame-mpfb2-hero-base-rig-prototype` (artifact ID `17618048427`, 6,919,384 bytes)
- Artifact ZIP was downloaded and inspected. It contains:
  - `BTF_Explorer_BASE_RIG_PROTOTYPE.blend` (11,724,136 bytes)
  - `BTF_Explorer_BASE_RIG_PROTOTYPE.glb` (5,879,508 bytes)
  - `BTF_Explorer_BASE_RIG_PREVIEW.mp4` (168,143 bytes)
  - `build-report.json`
  - `hero-build.log`

## Media verification
- Preview decodes as H.264, 540x960, 24 fps, 4.0 seconds.
- A sampled frame was visually inspected.
- The rendered subject is visibly a primitive/blockout mannequin: oversized capsule-like torso and legs, simple hands/boots, basic hair cap, rectangular backpack-like block and a small prop.
- It does not visually match the approved Explorer reference identity. There is no finished facial likeness, fitted expedition jacket/trousers, detailed hair, or convincing prop placement.
- The build report explicitly states `BASE_RIG_PROTOTYPE_CREATED` and `NOT_APPROVED_FOR_EPISODE_USE`; its `not_yet_created` list includes final face identity, hair asset, jacket, trousers, boots, backpack, watch, compass and turnaround approval.
- The preview is a turntable render, not evidence of a deformation test. The script describes costume/prop overlays as root-parented prototype pieces; they are not fitted/skinned garments.

## Decision
**FAIL — prototype only; not a canonical production character.**

Do not set character approval, do not bind this prototype as the canonical episode hero, and do not use it in episode shots. The successful workflow confirms that Blender, MPFB2 and Rigify can build/export a base rig; it does not establish character identity or production readiness.

## Production blockers still open
1. Create a finished character mesh matching the exact user-approved reference, including face, hair, clothing and props.
2. Fit and skin garments/accessories to the armature; run and inspect body/cloth deformation tests.
3. Render a multi-angle identity sheet and obtain actual visual acceptance before recording the canonical asset path/hash.
4. Generate and review all eight teaser clips and seven main-episode clips/stills against that canonical character.
5. Resolve voice commercial-use evidence and supported-speaker review.
6. Render only after all readiness gates pass, then validate the final MP4 with ffprobe and full decode.

No episode footage, voice rights clearance, final MP4, or YouTube publication is established by this QA.
