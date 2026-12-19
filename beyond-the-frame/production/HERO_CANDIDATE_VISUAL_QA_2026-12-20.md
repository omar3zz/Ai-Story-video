# Episode 001 Hero Candidate Visual QA — 2026-12-20

## Decision
**REJECTED — NOT APPROVED FOR EPISODE USE**

Candidate identity: `BTF-EXPLORER-2069`  
Workflow run: `50553652446`  
Artifact: `17335922498` (`beyond-frame-dressed-hero-candidate`)  
Build commit: `f3127984dadadeb2d27e6d8a76dbb43a3201540c`

## Evidence inspected
- `hero-mpfb2/turnaround/front.png`
- `hero-mpfb2/turnaround/three_quarter.png`
- `hero-mpfb2/turnaround/profile.png`
- `hero-mpfb2/dressed-build-report.json`
- `dressed-build.log`

## Visual findings
1. Face is not a finished, readable adult male identity; facial features are absent/underdeveloped.
2. Hair reads as a crude cap/strands rather than the specified thick, tousled black hair.
3. Wardrobe does not match the locked charcoal-brown travel jacket and dark utility trousers; the render shows pale, overexposed garment surfaces and a skirt-like lower silhouette.
4. Required hiking boots are not convincingly represented; feet/footwear look unfinished.
5. Required backpack, brass compass, and left-wrist watch are not visibly established as usable hero props.
6. Severe overexposure and pale materials obscure surface quality and make the turnaround unsuitable for identity review.
7. The current turnaround does not demonstrate the specified character identity or production-ready consistency.

## Technical findings
- Workflow completed successfully, but this only confirms that the build script executed.
- Build report itself correctly labels the output `FITTED_GARMENT_SHELL_CANDIDATE_NOT_APPROVED`.
- Geometry counts and SHA-256 hashes are useful provenance evidence, not visual-quality approval.
- GLB export logged rig/skin warnings and unavailable Draco compression; investigate export integrity before runtime use.

## Required remediation before another approval attempt
- Replace/refine the face and hair with a recognizable, consistent adult male identity.
- Fit the specified jacket, utility trousers, hiking boots, backpack, watch, and brass compass.
- Correct material values, lighting, exposure, and camera framing so colors and silhouette can be judged.
- Produce front, three-quarter, profile, and rear turnarounds plus neutral and action/deformation checks.
- Validate GLB import, rig parenting/skin weights, and prop attachment.
- Re-run visual QA against `EXPLORER_VISUAL_REFERENCE_V1.md`.

## Gate status
- Character approval: **false**
- Episode-use approval: **false**
- This report does not authorize promotion of the candidate to the canonical hero asset.
