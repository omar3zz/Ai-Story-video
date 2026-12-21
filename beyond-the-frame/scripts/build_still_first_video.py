#!/usr/bin/env python3
"""Build a review-only still-first video. Never silently substitutes unrelated images."""
import base64
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

import requests

ROOT = Path.cwd()
OUT = Path(os.getenv("OUTPUT_DIR", "dist/still-first")).resolve()
ASSETS = OUT / "scene-assets"
OUT.mkdir(parents=True, exist_ok=True)
ASSETS.mkdir(parents=True, exist_ok=True)

PROMPTS = Path(os.getenv("PROMPTS_FILE", "beyond-the-frame/production/prompts.json"))
DURATION = int(os.getenv("DURATION_SECONDS", "8"))
if DURATION not in (5, 6, 7, 8, 30):
    raise SystemExit("DURATION_SECONDS must be one of: 5, 6, 7, 8, 30")

cfg = json.loads(PROMPTS.read_text(encoding="utf-8"))
scenes = cfg.get("scenes")
if not isinstance(scenes, list) or len(scenes) < 2:
    raise SystemExit("Prompt manifest must contain at least two scenes.")
selected_scenes = scenes[:2] if DURATION < 30 else scenes
if not selected_scenes:
    raise SystemExit("No scenes selected from prompt manifest.")

API_URL = os.getenv("STILL_IMAGE_API_URL", "").strip()
API_KEY = os.getenv("STILL_IMAGE_API_KEY", "").strip()
FREE_VERIFIED = os.getenv("STILL_IMAGE_API_FREE_VERIFIED", "").strip().lower() == "true"


def run(command):
    subprocess.run(command, check=True)


def normalize_image(source_path: Path, destination: Path):
    """Decode the source and normalize it to a real JPEG; reject corrupt payloads."""
    run([
        "ffmpeg", "-v", "error", "-y", "-i", str(source_path),
        "-frames:v", "1", "-q:v", "2", str(destination)
    ])
    if not destination.is_file() or destination.stat().st_size == 0:
        raise RuntimeError(f"Image decode produced an empty file: {source_path}")


def request_image(scene, destination: Path):
    headers = {"Accept": "image/*, application/json"}
    if API_KEY:
        headers["Authorization"] = "Bearer " + API_KEY

    response = requests.post(
        API_URL,
        json={
            "prompt": scene["prompt"],
            "negative_prompt": cfg.get("global_visual_lock", {}).get("negative_prompt", ""),
            "width": int(cfg.get("width", 1280)),
            "height": int(cfg.get("height", 720)),
        },
        headers=headers,
        timeout=150,
    )
    response.raise_for_status()

    with tempfile.TemporaryDirectory() as temp_dir:
        temp = Path(temp_dir) / "provider-output.bin"
        content_type = response.headers.get("content-type", "").lower()
        if content_type.startswith("image/"):
            temp.write_bytes(response.content)
            source_label = "verified-free external API image bytes"
        else:
            payload = response.json()
            items = payload.get("images") or [{}]
            item = items[0] if items else {}
            image_url = payload.get("image_url") or item.get("url")
            encoded = payload.get("image_base64") or item.get("b64_json")
            if image_url:
                image_response = requests.get(image_url, timeout=120)
                image_response.raise_for_status()
                temp.write_bytes(image_response.content)
                source_label = "verified-free external API image URL"
            elif encoded:
                temp.write_bytes(base64.b64decode(encoded, validate=True))
                source_label = "verified-free external API base64"
            else:
                raise RuntimeError("Image API response contained no image URL or image data.")
        normalize_image(temp, destination)
        return source_label


def get_image(scene, destination: Path):
    # Never call a provider merely because a secret happens to be configured.
    if API_URL and FREE_VERIFIED:
        try:
            return request_image(scene, destination)
        except Exception as exc:
            print(f"Verified-free image API failed for {scene.get('id')}: {exc}")
    elif API_URL:
        print("Skipping image API: STILL_IMAGE_API_FREE_VERIFIED is not explicitly true.")

    fallback_value = scene.get("fallback_image")
    if not fallback_value:
        raise RuntimeError(f"{scene.get('id')}: no scene-specific fallback_image is declared.")
    if Path(fallback_value).suffix.lower() in (".svg", ".png") and os.getenv("ALLOW_NONPHOTOREAL_FALLBACK", "").lower() != "true":
        raise RuntimeError(
            f"{scene.get('id')}: non-photorealistic fallback rejected. "
            "Provide a real, character-consistent photographic still; vector placeholders are not production footage."
        )
    fallback = (ROOT / fallback_value).resolve()
    if ROOT.resolve() not in fallback.parents:
        raise RuntimeError(f"{scene.get('id')}: fallback_image must stay inside the repository.")
    if not fallback.is_file() or fallback.stat().st_size == 0:
        raise RuntimeError(
            f"{scene.get('id')}: missing scene-specific fallback image: {fallback_value}. "
            "Add the correct still for this scene; unrelated images are never substituted."
        )
    normalize_image(fallback, destination)
    return "scene-specific repository fallback: " + str(fallback.relative_to(ROOT.resolve()))


def allocate_frames(total_frames, weights):
    weight_sum = sum(weights)
    frames = [max(1, round(total_frames * weight / weight_sum)) for weight in weights]
    frames[-1] += total_frames - sum(frames)
    if any(frame <= 0 for frame in frames):
        raise RuntimeError("Invalid scene frame allocation.")
    return frames


def srt_timestamp(seconds):
    milliseconds = max(0, round(seconds * 1000))
    hours, milliseconds = divmod(milliseconds, 3_600_000)
    minutes, milliseconds = divmod(milliseconds, 60_000)
    whole_seconds, milliseconds = divmod(milliseconds, 1000)
    return f"{hours:02}:{minutes:02}:{whole_seconds:02},{milliseconds:03}"


def write_captions(destination: Path):
    explicit_srt = os.getenv("SRT_FILE", "").strip()
    if explicit_srt:
        source = Path(explicit_srt)
    elif DURATION < 30:
        source = ROOT / "beyond-the-frame/subtitles/shorts_teaser.srt"
    else:
        source = None

    if source is None or not source.is_file():
        destination.write_text("", encoding="utf-8")
        return "No duration-aligned SRT supplied; empty captions file created."

    raw = source.read_text(encoding="utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")
    kept = []
    for block in raw.strip().split("\n\n"):
        lines = block.splitlines()
        if len(lines) < 3 or "-->" not in lines[1]:
            continue
        start_text, end_text = [part.strip() for part in lines[1].split("-->", 1)]

        def parse_stamp(value):
            hh, mm, rest = value.replace(".", ",").split(":")
            ss, ms = rest.split(",", 1)
            return int(hh) * 3600 + int(mm) * 60 + int(ss) + int(ms[:3].ljust(3, "0")) / 1000

        start = parse_stamp(start_text)
        end = min(parse_stamp(end_text), float(DURATION))
        if start >= DURATION or end <= start:
            continue
        kept.extend([
            str(len(kept) // 3 + 1),
            f"{srt_timestamp(start)} --> {srt_timestamp(end)}",
            "\n".join(lines[2:]),
            "",
        ])
    destination.write_text("\n".join(kept).rstrip() + ("\n" if kept else ""), encoding="utf-8")
    return f"Timed captions copied and clipped to {DURATION}s from {source}."


weights = [int(scene.get("duration_seconds", 8)) for scene in selected_scenes]
fade_frames = 6  # 0.25 seconds at 24 fps
total_frames = DURATION * 24 + fade_frames * (len(selected_scenes) - 1)
scene_frames = allocate_frames(total_frames, weights)
report = {
    "duration_seconds_target": DURATION,
    "fps": 24,
    "character_id": cfg.get("character_id"),
    "images": [],
    "publish": "DISABLED — ARTIFACT REVIEW ONLY",
    "external_image_api_called": bool(API_URL and FREE_VERIFIED),
    "free_api_verified_flag": FREE_VERIFIED,
}
clips = []

for index, (scene, frame_count) in enumerate(zip(selected_scenes, scene_frames)):
    scene_id = scene.get("id", f"scene-{index + 1:02}")
    if not scene.get("prompt"):
        raise RuntimeError(f"{scene_id}: missing prompt.")
    image_path = ASSETS / f"{scene_id}.jpg"
    source_label = get_image(scene, image_path)
    report["images"].append({
        "scene": scene_id,
        "source": source_label,
        "file": str(image_path.relative_to(ROOT)),
    })

    move = scene.get("camera_move", ["push_in", "pull_out", "drift_left", "drift_right"][index % 4])
    zoom = {
        "push_in": "min(1.10,1+0.00042*on)",
        "pull_out": "max(1,1.10-0.00042*on)",
        "drift_left": "1.055",
        "drift_right": "1.055",
    }.get(move, "min(1.08,1+0.00032*on)")
    x_expr = {
        "drift_left": "iw/2-(iw/zoom/2)-min(90,on*1.8)",
        "drift_right": "iw/2-(iw/zoom/2)+min(90,on*1.8)",
    }.get(move, "iw/2-(iw/zoom/2)")
    vf = (
        "scale=2560:1440:force_original_aspect_ratio=increase,"
        "crop=2560:1440,"
        f"zoompan=z='{zoom}':x='{x_expr}':y='ih/2-(ih/zoom/2)':"
        f"d={frame_count}:s=1280x720:fps=24,"
        "eq=contrast=1.045:saturation=1.045,noise=alls=3:allf=t+u,"
        "vignette=PI/5,format=yuv420p"
    )
    clip = OUT / f"clip-{index:02}.mp4"
    run([
        "ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", str(image_path),
        "-vf", vf, "-frames:v", str(frame_count), "-an",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", str(clip),
    ])
    clips.append(clip)

if len(clips) == 1:
    video_only = clips[0]
else:
    inputs = []
    for clip in clips:
        inputs.extend(["-i", str(clip)])
    filters = []
    previous = "0:v"
    elapsed_frames = scene_frames[0]
    for index in range(1, len(clips)):
        output_label = f"v{index}"
        offset = elapsed_frames / 24 - 0.25
        transition_name = selected_scenes[index].get(
            "transition_in", ["fade", "smoothleft", "fadeblack", "circleopen"][index % 4]
        )
        allowed_transitions = {"fade", "smoothleft", "smoothright", "fadeblack", "fadewhite", "circleopen", "circleclose", "dissolve"}
        if transition_name not in allowed_transitions:
            transition_name = "fade"
        filters.append(
            f"[{previous}][{index}:v]xfade=transition={transition_name}:duration=0.45:"
            f"offset={offset:.6f}[{output_label}]"
        )
        previous = output_label
        elapsed_frames += scene_frames[index] - fade_frames
    video_only = OUT / "video-only.mp4"
    run([
        "ffmpeg", "-v", "error", "-y", *inputs,
        "-filter_complex", ";".join(filters),
        "-map", f"[{previous}]", "-an", "-c:v", "libx264",
        "-pix_fmt", "yuv420p", str(video_only),
    ])

audio = Path(os.getenv("AUDIO_FILE", ""))
final_video = OUT / "review-draft.mp4"
command = ["ffmpeg", "-v", "error", "-y", "-i", str(video_only)]
if audio.is_file() and audio.stat().st_size:
    command += [
        "-i", str(audio), "-map", "0:v:0", "-map", "1:a:0",
        "-c:a", "aac", "-b:a", "192k", "-t", str(DURATION),
    ]
    report["audio_attached"] = True
    report["audio_type"] = "provided voice/music mix"
else:
    # Free procedural ambience adds atmosphere, but is explicitly NOT narration.
    ambience = OUT / "ambient-bed.wav"
    run([
        "ffmpeg", "-v", "error", "-y",
        "-f", "lavfi", "-i", f"anoisesrc=color=pink:amplitude=0.055:sample_rate=48000:duration={DURATION}",
        "-f", "lavfi", "-i", f"sine=frequency=54:sample_rate=48000:duration={DURATION}",
        "-filter_complex",
        "[0:a]lowpass=f=420,highpass=f=55,volume=0.34[n];"
        "[1:a]lowpass=f=90,volume=0.12[d];"
        "[n][d]amix=inputs=2:normalize=0,afade=t=in:st=0:d=1.0,afade=t=out:st=" + str(max(0, DURATION-1.0)) + ":d=1.0",
        "-c:a", "pcm_s16le", str(ambience),
    ])
    command += [
        "-i", str(ambience), "-map", "0:v:0", "-map", "1:a:0",
        "-c:a", "aac", "-b:a", "160k", "-t", str(DURATION),
    ]
    report["audio_attached"] = True
    report["audio_type"] = "procedural ambient sound design only; no spoken voice-over"
command += ["-c:v", "copy", "-movflags", "+faststart", str(final_video)]
run(command)

captions_path = OUT / "captions.srt"
report["captions"] = write_captions(captions_path)
if captions_path.is_file() and captions_path.stat().st_size:
    captioned = OUT / "review-draft-captioned.mp4"
    subtitle_path = str(captions_path.resolve()).replace("\\", "\\\\").replace(":", "\\:")
    subtitle_filter = (
        "subtitles=filename='" + subtitle_path +
        "':force_style='FontName=DejaVu Sans,FontSize=28,Outline=2,Shadow=1,Alignment=2,MarginV=44'"
    )
    run([
        "ffmpeg", "-v", "error", "-y", "-i", str(final_video),
        "-vf", subtitle_filter, "-map", "0:v:0", "-map", "0:a:0?",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
        "-c:a", "copy", "-movflags", "+faststart", str(captioned),
    ])
    shutil.move(str(captioned), str(final_video))
    report["captions_burned_in"] = True
else:
    report["captions_burned_in"] = False
report["note"] = (
    "Review artifact only. No publishing. Vector placeholders are rejected by default. "
    "If no approved narration mix is supplied, only procedural ambient sound is added; "
    "this is not spoken voice-over."
)
(OUT / "production-report.json").write_text(
    json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
)
print(f"ASSEMBLY_OK {final_video}")
