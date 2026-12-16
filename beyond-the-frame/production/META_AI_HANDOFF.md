# Meta AI → Beyond the Frame handoff

Status: **manual export/import handoff only**. This is not a direct Meta account integration.

## Why this boundary exists
Meta's public Movie Gen material describes media-generation and editing experiences, but does not publish a callable video-generation endpoint or SDK for this production pipeline. Do not store Meta passwords, session cookies, or browser tokens in GitHub Actions. Do not use unofficial scraping or browser automation against the Meta AI consumer interface.

Official capability reference: https://ai.meta.com/research/movie-gen/

## Production handoff
1. Generate each shot in the Meta AI interface using the approved character reference and the shot prompt.
2. Export/download the generated clip from Meta AI.
3. Place the exported file in the episode's incoming-assets folder:
   `beyond-the-frame/production/incoming/meta-ai/episode-001/`
4. Use stable filenames: `shot-01.mp4`, `shot-02.mp4`, etc. Keep the original export unchanged; do not overwrite an approved take.
5. Record the prompt, generation date, aspect ratio, duration, and chosen take in `manifest.json` beside the clips.
6. Only after the clips are reviewed for character continuity, framing, motion artifacts, and story relevance should they be copied into the Remotion episode's approved public-assets directory.

## Character continuity prompt block
Use this block in every shot prompt and attach the same approved reference image where Meta AI supports image references:

"Same adult male 3D stylized cinematic adventure protagonist in every shot. Medium warm olive skin, dark brown eyes, short-to-medium naturally tousled black hair, subtle light beard. Preserve the exact same face shape, facial proportions, hairline, beard, age, body proportions, and outfit across shots. Worn dark charcoal-brown travel jacket with a soft raised collar, dark utility trousers, dark hiking shoes, compact dark-brown expedition backpack with two straps and metal buckles, simple dark watch on left wrist, antique round brass compass with glass face and star-shaped needle. No glasses, no hat, no logos, no extra accessories. Do not redesign or reinterpret the character."

## Shot prompt template
- Shot ID and story beat:
- Duration target:
- Aspect ratio: 9:16
- Character reference: same approved reference image
- Location / set:
- Character action:
- Camera framing and movement:
- Lighting and atmosphere:
- Sound / ambience:
- Continuity constraints:
- Negative constraints: no face drift, no outfit changes, no extra fingers/limbs, no morphing, no random text, no logos, no abrupt camera jumps.

## Intake manifest example
```json
{
  "episode": "episode-001",
  "source": "Meta AI",
  "status": "incoming_not_approved",
  "shots": [
    {
      "id": "shot-01",
      "file": "shot-01.mp4",
      "prompt": "",
      "generated_at": "",
      "duration_seconds": null,
      "aspect_ratio": "9:16",
      "selected_take": false,
      "review": "pending"
    }
  ]
}
```

## Approval gate
Incoming clips are **not** production-approved by being exported. Review:
- Same face, hair, beard, costume, backpack, watch, and compass.
- No temporal flicker, face drift, warped hands, extra limbs, or object teleportation.
- Shot action is readable and supports the storyboard.
- Camera movement and lighting match adjacent shots.
- Audio is either intentionally retained or replaced in the final mix.

The existing creative preflight remains fail-closed. Do not bypass its asset or voice-approval checks. Remotion remains responsible for edit timing, transitions, titles, sound mix, and final render after the clips pass review.
