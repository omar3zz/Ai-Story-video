# Main episode subtitle review

Run from `beyond-the-frame/`:

```bash
python scripts/build_episode_subtitles.py
```

The builder creates:

- `public/episode-001-main/subtitles.ar.srt`
- `public/episode-001-main/subtitles.en.srt`
- `production/subtitles/episode-001-main/subtitle_manifest.json`

These are **scene-summary captions**, not verbatim dialogue subtitles. Each caption is displayed for up to eight seconds around the middle of its scene. Review the Arabic RTL shaping, English wording, line breaks, reading speed and placement against the actual cut.

## Approval record

Do not approve until the final SRT files have been opened and visually checked. Then update `review.json` with a real reviewer name/date and the exact hashes printed by the builder:

```json
{
  "status": "APPROVED",
  "reviewer": "actual reviewer",
  "reviewed_at": "YYYY-MM-DD",
  "tracks": {
    "ar": { "sha256": "exact Arabic SRT SHA-256" },
    "en": { "sha256": "exact English SRT SHA-256" }
  },
  "notes": "What was checked and any corrections"
}
```

Any edit to either SRT invalidates that language's approval until the new hash is reviewed. The main episode preflight enforces this exact-hash match. Never set approval automatically from CI.
