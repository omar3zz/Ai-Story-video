#!/usr/bin/env python3
"""Fail-closed deterministic preflight for a Beyond The Frame episode manifest."""
import argparse, json, math, shutil, subprocess, sys
from pathlib import Path

def fail(message):
    print("FAIL: " + message, file=sys.stderr)
    raise SystemExit(1)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode", required=True, type=Path)
    ap.add_argument("--video", type=Path)
    ap.add_argument("--min-duration", type=float, default=25.0)
    ap.add_argument("--max-duration", type=float, default=35.0)
    args = ap.parse_args()
    try:
        data = json.loads(args.episode.read_text(encoding="utf-8"))
    except Exception as exc:
        fail("cannot parse episode JSON: " + str(exc))
    for key in ("series", "episode", "title", "format", "beats", "continuity_bible", "qa_gates"):
        if key not in data:
            fail("missing top-level field: " + key)
    fmt = data["format"]
    if (fmt.get("width"), fmt.get("height"), fmt.get("fps"), fmt.get("aspect_ratio")) != (1080, 1920, 30, "9:16"):
        fail("format must be vertical 1080x1920 at 30fps")
    beats = data["beats"]
    if not isinstance(beats, list) or len(beats) < 4:
        fail("at least four story beats are required")
    previous_end, ids = 0.0, set()
    for i, beat in enumerate(beats, 1):
        for key in ("id", "time", "purpose", "narration", "narration_en", "shot", "camera", "sound"):
            if key not in beat:
                fail("beat %d missing %s" % (i, key))
        if beat["id"] in ids:
            fail("duplicate beat id: " + str(beat["id"]))
        ids.add(beat["id"])
        span = beat["time"]
        if not isinstance(span, list) or len(span) != 2:
            fail("beat %s time must be [start,end]" % beat["id"])
        start, end = map(float, span)
        if not (math.isfinite(start) and math.isfinite(end) and start < end):
            fail("beat %s has invalid time range" % beat["id"])
        if start < previous_end - 0.001:
            fail("beat %s overlaps previous beat" % beat["id"])
        if not str(beat["narration"]).strip() or not str(beat["narration_en"]).strip() or not str(beat["shot"]).strip() or not str(beat["camera"]).strip():
            fail("beat %s lacks Arabic narration, English subtitles or visual direction" % beat["id"])
        previous_end = end
    target = float(fmt.get("target_duration_seconds", previous_end))
    if abs(previous_end - target) > 0.05:
        fail("last beat ends at %.2fs but target is %.2fs" % (previous_end, target))
    if args.video:
        if not args.video.is_file() or args.video.stat().st_size < 100000:
            fail("video missing or implausibly small")
        ffprobe, ffmpeg = shutil.which("ffprobe"), shutil.which("ffmpeg")
        if not ffprobe or not ffmpeg:
            fail("ffprobe and ffmpeg are required")
        probe = subprocess.run([ffprobe, "-v", "error", "-show_streams", "-show_format", "-of", "json", str(args.video)], capture_output=True, text=True)
        if probe.returncode:
            fail("ffprobe failed: " + probe.stderr[-1000:])
        meta = json.loads(probe.stdout)
        streams = meta.get("streams", [])
        video = next((s for s in streams if s.get("codec_type") == "video"), None)
        audio = next((s for s in streams if s.get("codec_type") == "audio"), None)
        if not video:
            fail("no video stream")
        if (video.get("width"), video.get("height")) != (1080, 1920):
            fail("wrong video dimensions")
        num, den = video.get("avg_frame_rate", "0/1").split("/")
        rate = float(num) / max(float(den), 1.0)
        if abs(rate - 30) > 0.05:
            fail("expected 30fps, got %.2f" % rate)
        duration = float(meta.get("format", {}).get("duration", 0))
        if not args.min_duration <= duration <= args.max_duration:
            fail("duration %.2fs outside configured range" % duration)
        if not audio:
            fail("no audio stream")
        decode = subprocess.run([ffmpeg, "-v", "error", "-i", str(args.video), "-f", "null", "-"], capture_output=True, text=True)
        if decode.returncode:
            fail("full decode failed: " + decode.stderr[-1000:])
        print("MEDIA_OK duration=%.2fs fps=%.2f size=1080x1920 audio=yes" % (duration, rate))
    print("EPISODE_PREFLIGHT_OK beats=%d target=%.2fs title=%s" % (len(beats), target, data["title"]))

if __name__ == "__main__":
    main()
