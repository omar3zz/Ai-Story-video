# Main episode bilingual subtitle review

Run from `beyond-the-frame/`:

```bash
python scripts/build_episode_subtitles.py
```

The builder prefers **line-by-line dialogue subtitles** when the current voice audition manifest contains all 30 spoken lines, exact per-line timings, and English translations. It generates:

- `public/episode-001-main/subtitles.ar.srt`
- `public/episode-001-main/subtitles.en.srt`
- `episodes/episode-001-main-subtitles.json` (the cue data rendered by Remotion)
- `production/subtitles/episode-001-main/subtitle_manifest.json`

If no complete timed voice manifest exists, it creates temporary eight-second scene-summary captions instead. The manifest records which source was used. Scene summaries are not dialogue subtitles and must be replaced before final publication.

## Approval record

Review every cue against the actual WAVs and final scene cuts. Check Arabic RTL shaping, English wording, reading speed, line breaks and timing. Then update `review.json` with a real reviewer name/date and the exact hashes printed in `subtitle_manifest.json`:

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

Any change to either SRT resets approval to `NEEDS_REVIEW`. The release preflight also verifies the Remotion cue JSON SHA-256. Never set approval automatically from CI.
