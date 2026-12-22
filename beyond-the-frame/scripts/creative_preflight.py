#!/usr/bin/env python3
"""Fail-closed preflight for reviewed footage and an approved Egyptian voice."""
import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EPISODE = ROOT / "episodes" / "episode-001.json"
INCOMING = ROOT / "production" / "incoming" / "meta-ai" / "episode-001"
SHOT_DURATIONS = (3, 4, 4, 4, 5, 4, 4, 2)
VOICE_ROOT = ROOT / "production" / "voice" / "episode-001"


def probe(path):
    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        raise RuntimeError("ffprobe is required for media validation")
    result = subprocess.run(
        [ffprobe, "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)],
        capture_output=True, text=True,
    )
    if result.returncode:
        raise RuntimeError("ffprobe could not read " + path.name + ": " + result.stderr[-500:])
    return json.loads(result.stdout)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--report-only', action='store_true', help='Report blocked production gates without failing the CI health-check job.')
    args = parser.parse_args()
    errors = []
    data = json.loads(EPISODE.read_text(encoding="utf-8"))
    beats = data.get("beats", [])
    if len(beats) != 8:
        errors.append("episode manifest must contain exactly eight approved shot beats")
    if data.get("creative_status") != "APPROVED_FOR_RENDER":
        errors.append("story creative_status is not APPROVED_FOR_RENDER")
    if data.get("format", {}).get("aspect_ratio") != "9:16":
        errors.append("episode must be vertical 9:16")
    if (data.get("format", {}).get("width"), data.get("format", {}).get("height")) != (1080, 1920):
        errors.append("episode target must be 1080x1920")

    hero_manifest_path = ROOT / "production" / "HERO_ASSET_MANIFEST.json"
    if not hero_manifest_path.is_file():
        errors.append("canonical hero asset manifest is missing")
    else:
        hero_manifest = json.loads(hero_manifest_path.read_text(encoding="utf-8"))
        approval = hero_manifest.get("visual_approval", {})
        if hero_manifest.get("asset_status") != "APPROVED_FOR_EPISODE_USE":
            errors.append("Explorer master asset is still a candidate, not approved for episode use")
        if approval.get("approved") is not True or not str(approval.get("reviewer", "")).strip():
            errors.append("Explorer master asset has not passed named visual and deformation review")
        if not hero_manifest.get("canonical_artifact"):
            errors.append("approved canonical Explorer artifact is not recorded")

    intake_path = INCOMING / "manifest.json"
    intake = {}
    if not intake_path.is_file():
        errors.append("incoming shot manifest is missing")
    else:
        intake = json.loads(intake_path.read_text(encoding="utf-8"))
        if intake.get("status") != "approved_for_production":
            errors.append("incoming manifest must be explicitly approved_for_production")
        shots = {shot.get("id"): shot for shot in intake.get("shots", [])}
        for index, seconds in enumerate(SHOT_DURATIONS, start=1):
            shot_id = f"shot-{index:02d}"
            item = shots.get(shot_id)
            if not item:
                errors.append(f"{shot_id}: missing manifest entry")
                continue
            if item.get("file") != f"{shot_id}.mp4":
                errors.append(f"{shot_id}: filename must be {shot_id}.mp4")
            if item.get("selected_take") is not True or item.get("review") != "approved":
                errors.append(f"{shot_id}: selected take has not passed human visual review")
            if not str(item.get("prompt", "")).strip() or not str(item.get("generated_at", "")).strip():
                errors.append(f"{shot_id}: prompt or generation timestamp is missing")
            clip = INCOMING / f"{shot_id}.mp4"
            if not clip.is_file() or clip.stat().st_size < 100_000:
                errors.append(f"{shot_id}: video file is missing or implausibly small")
                continue
            try:
                media = probe(clip)
                video = next((s for s in media.get("streams", []) if s.get("codec_type") == "video"), None)
                if not video:
                    errors.append(f"{shot_id}: no video stream")
                    continue
                width, height = int(video.get("width", 0)), int(video.get("height", 0))
                if width <= 0 or height <= 0 or abs((width / height) - (9 / 16)) > 0.015:
                    errors.append(f"{shot_id}: expected portrait 9:16 footage, got {width}x{height}")
                duration = float(media.get("format", {}).get("duration", 0))
                if duration + 0.05 < seconds:
                    errors.append(f"{shot_id}: {duration:.2f}s is shorter than its {seconds}s edit slot")
                ffmpeg = shutil.which("ffmpeg")
                if ffmpeg:
                    decode = subprocess.run(
                        [ffmpeg, "-v", "error", "-i", str(clip), "-f", "null", "-"],
                        capture_output=True, text=True,
                    )
                    if decode.returncode:
                        errors.append(f"{shot_id}: full video decode failed: {decode.stderr[-300:]}")
            except Exception as exc:
                errors.append(str(exc))

    review_path = ROOT / "production" / "voice_review.json"
    review = {}
    if not review_path.is_file():
        errors.append("voice_review.json is missing; the Egyptian voice has not been approved")
    else:
        review = json.loads(review_path.read_text(encoding="utf-8"))
        if review.get("status") not in ("APPROVED", "APPROVED_FOR_PROJECT_USE"):
            errors.append("voice review is not approved for project use")
        if not str(review.get("reviewer", "")).strip():
            errors.append("voice review must identify the reviewer or user authorization")
        rights = review.get("usage_rights", {})
        if rights.get("commercial_use_cleared") is not True or not str(rights.get("evidence", "")).strip():
            errors.append("voice is approved for project use, but commercial-use rights are not cleared with evidence")
        speaker = review.get("selected_speaker")
        if speaker not in ("Mohammed", "Ahmed", "Shakir", "CairoTTS_mohamed", "CairoTTS_ahmed", "CairoTTS_ali", "CairoTTS_omar", "CairoTTS_youssef", "CairoTTS_mostafa", "CairoTTS_karim", "CairoTTS_hassan", "CairoTTS_tarek", "CairoTTS_yehia"):
            errors.append("voice review must select a supported reviewed VoiceTut, Shakir, or Cairo-TTS speaker")
        else:
            total_voice_seconds = 0.0
            for index in range(1, 9):
                take = VOICE_ROOT / speaker / f"beat-{index:02d}.wav"
                if not take.is_file() or take.stat().st_size < 10_000:
                    errors.append(f"approved voice take is missing: {take.relative_to(ROOT)}")
                    continue
                try:
                    take_media = probe(take)
                    take_duration = float(take_media.get("format", {}).get("duration", 0))
                    if take_duration <= 0.25:
                        errors.append(f"beat-{index:02d}: approved voice take is empty or too short")
                    if take_duration > SHOT_DURATIONS[index - 1]:
                        errors.append(
                            f"beat-{index:02d}: voice take is {take_duration:.2f}s, "
                            f"longer than its {SHOT_DURATIONS[index - 1]}s caption slot"
                        )
                    total_voice_seconds += take_duration
                except Exception as exc:
                    errors.append(f"beat-{index:02d}: cannot validate voice take: {exc}")
            if total_voice_seconds + 7 * 0.28 > 29.8:
                errors.append(
                    f"approved voice takes plus pauses total {total_voice_seconds + 7 * 0.28:.2f}s; "
                    "the 30-second episode would clip the narration"
                )

    output = os.environ.get("GITHUB_OUTPUT")
    if errors:
        print("CREATIVE PREFLIGHT: BLOCKED")
        for item in errors:
            print("- " + item)
        print("No episode render was attempted. Resolve every listed gate; do not approve placeholders.")
        if output:
            with open(output, "a", encoding="utf-8") as handle:
                handle.write("ready=false\n")
        return 0 if args.report_only else 1

    print("CREATIVE PREFLIGHT: all eight reviewed shots and approved voice are present.")
    if output:
        with open(output, "a", encoding="utf-8") as handle:
            handle.write("ready=true\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
