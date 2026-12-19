# Beyond the Frame — ما وراء اللقطة

A Remotion assembly project for Episode 01, **مفتاح الزمن الضائع**.

## Locked episode target
- 1080×1920 portrait, 30 fps, exactly 30 seconds.
- Egyptian Arabic narration with English subtitles.
- Eight story beats from `episodes/episode-001.json`.
- The same approved Explorer character, compass and wardrobe throughout.

## What the pipeline does
1. Validates eight exported portrait clips against the intake manifest.
2. Requires the canonical Explorer master asset to be visually and deformation-approved by a named reviewer.
3. Requires every selected take to be explicitly marked approved after visual review.
4. Requires eight Egyptian Arabic VoiceTut-TTS audition takes and a named human reviewer to approve the chosen speaker.
5. Assembles only those approved voice takes; it does not silently generate or substitute a different narrator.
6. Uses Remotion to cut the actual source clips, add bilingual captions and attach the approved narration.
6. Runs FFprobe and a full FFmpeg decode check before publishing the final MP4 artifact.

The old procedural motion-graphic composition has been removed from the release path. The current composition expects real shot footage and approved narration; it must not be mistaken for a finished film when those inputs are absent.

## Footage intake
Export eight 9:16 clips from the chosen video-generation service and place them in:

`production/incoming/meta-ai/episode-001/`

Required files: `shot-01.mp4` through `shot-08.mp4`.

Update the adjacent `manifest.json` with each shot's prompt, generation timestamp, duration, selected take and review decision. Set the manifest status to `approved_for_production` only after all eight clips have been reviewed for character continuity, motion quality, story relevance and technical integrity. Do not mark unreviewed or placeholder footage approved.

## Voice intake
Run the audition described in `docs/EGYPTIAN_VOICE_AUDITION.md`. Place the eight reviewed WAV takes under:

`production/voice/episode-001/Mohammed/` or `production/voice/episode-001/Ahmed/`

Add `production/voice/episode-001/voice_review.json` with:
- `status: "APPROVED"` only after listening to the complete selected performance;
- `selected_speaker: "Mohammed"` or `"Ahmed"`;
- a non-empty `reviewer` field identifying the person who listened.

The workflow intentionally blocks if any clip or voice take is missing or unapproved.

## Run locally
```bash
npm install
npm run check
npm run render:episode1
```

## Current character status
The MPFB2 base human and rig are a technical prototype. The dressed candidate is a procedural wardrobe/prop blockout with first-pass weight transfer and remains unapproved. It is not yet the final sculpted Explorer, and the rigged garments still require deformation and visual review. Do not use the candidate as the canonical episode character until the turnaround and motion tests pass.

## License and production boundary
Remotion and Blender are used as local/open-source production tools. Meta AI currently has a manual export/import handoff in this repository; no direct Meta account API is assumed. Do not store passwords, session cookies or browser tokens in GitHub. Do not trigger paid generation services or bypass service plan limits. Check licenses for every external model, font, sound and generated asset before commercial publication.
