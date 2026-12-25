# Character reference handoff — Beyond The Frame

Status: **reference image recovered and identified, but its binary is not yet hosted in this repository or Google Drive**.

## Exact image
- Filename: `BTF_Explorer_Reference_Turnaround.png`
- Dimensions: 1199 × 1312
- Size: 2,439,801 bytes
- SHA-256: `f13f60e1649d2571929a111a22986005cb7a4c3cc587b092c19291f80e46907b`
- Contents: four full-body views (front, three-quarter, profile, rear) and five facial expressions.
- Visual identity: dark wavy hair, short beard/stubble, brown explorer jacket, dark shirt, cargo trousers, boots, backpack, wristwatch and brass compass.
- Approval: **REFERENCE CANDIDATE ONLY**. This is a 2D turnaround sheet, not a 3D model or rig.

## Canonical Colab destination
`/content/Beyond_The_Frame/reference/BTF_Explorer_Reference_Turnaround.png`

The current Colab screenshot shows that this directory does not yet contain the image. The ChatGPT working-container path is private to this session and is not reachable from Colab, so do not try to fetch it from a guessed URL.

## Preparation helper
Run from the repository checkout:

```bash
python beyond-the-frame/production/prepare_character_reference.py
```

The helper checks the canonical path and common Google Drive/repository staging paths, then copies an existing image into the canonical destination. It does not generate or substitute an image.

## If the helper reports REFERENCE_NOT_FOUND
Upload the PNG once to the canonical Colab path above, or put it in:
- `/content/drive/MyDrive/Beyond_The_Frame/reference/BTF_Explorer_Reference_Turnaround.png`
- `/content/drive/MyDrive/BTF_Explorer_Reference_Turnaround.png`

Then rerun the helper. Do not download Wan2.1 or start heavy rendering until the image and GPU are both verified.

## Colab verification
After the helper succeeds, verify:
- file exists and is 2,439,801 bytes (or close if the file was re-encoded);
- SHA-256 matches the manifest if the original PNG was copied unchanged;
- image opens successfully;
- all four views and five expressions are present.

Keep `HERO_ASSET_MANIFEST.json` at unapproved status until a 3D asset passes visual identity and deformation QA.
