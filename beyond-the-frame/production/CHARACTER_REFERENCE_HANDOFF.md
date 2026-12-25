# Character reference handoff — Beyond The Frame

Status: the original PNG is available in the ChatGPT working session and has been visually inspected. It is **not automatically accessible to Colab** and is not yet stored as a binary in this GitHub repository or Google Drive.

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

## One-time transfer from the user's device
The user can download the PNG from the ChatGPT attachment, then run the staging helper from the repository checkout:

```bash
python beyond-the-frame/production/prepare_character_reference.py
```

The helper now checks existing local/Drive paths first. If none exists and it is running inside Colab, it opens the Colab upload picker for the user to select the PNG once, then copies it to the canonical destination and prints size, dimensions, and SHA-256. It never generates or substitutes an image.

## Colab verification
Expected unchanged original:
- size: 2,439,801 bytes
- SHA-256: `f13f60e1649d2571929a111a22986005cb7a4c3cc587b092c19291f80e46907b`
- dimensions: 1199 × 1312

If the hash differs, inspect the selected file and do not silently accept a substitute. Do not download Wan2.1 or start heavy rendering until both the reference and GPU are verified.

Keep `HERO_ASSET_MANIFEST.json` at unapproved status until a 3D asset passes visual identity and deformation QA.
