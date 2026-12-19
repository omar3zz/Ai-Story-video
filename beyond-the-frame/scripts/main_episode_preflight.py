#!/usr/bin/env python3
"""Fail-closed readiness gate for the 235-second landscape main episode."""
from __future__ import annotations
import argparse, json, os, shutil, subprocess, sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
EPISODE=ROOT/"episodes"/"episode-001-main.json"
SHOTS=ROOT/"production"/"shots"/"episode-001-main.json"
HERO=ROOT/"production"/"HERO_ASSET_MANIFEST.json"
VOICE_REVIEW=ROOT/"production"/"voice"/"episode-001-main"/"voice_review.json"
VOICE_DIR=ROOT/"production"/"voice"/"episode-001-main"

def read(path):
    return json.loads(path.read_text(encoding="utf-8"))

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--report-only",action="store_true")
    args=ap.parse_args()
    errors=[]
    episode=read(EPISODE)
    if not HERO.is_file(): errors.append("Explorer master asset manifest is missing")
    else:
        hero=read(HERO); approval=hero.get("visual_approval",{})
        if hero.get("asset_status")!="APPROVED_FOR_EPISODE_USE" or approval.get("approved") is not True or not approval.get("reviewer"):
            errors.append("canonical Explorer asset has not passed named visual and deformation review")
    if not SHOTS.is_file(): errors.append("main episode per-scene production manifest is missing")
    else:
        manifest=read(SHOTS)
        if manifest.get("release_status")!="APPROVED": errors.append("main episode shot manifest is not APPROVED")
        scenes={s["id"]:s for s in episode.get("scenes",[])}
        items={s.get("id"):s for s in manifest.get("shots",[])}
        if set(items)!=set(scenes): errors.append("main episode shot manifest does not exactly match the seven screenplay scenes")
        for scene_id,scene in scenes.items():
            item=items.get(scene_id)
            if not item: continue
            if item.get("production_status")!="APPROVED": errors.append(f"{scene_id}: shot is not approved")
            if item.get("still",{}).get("status")!="APPROVED" or item.get("still",{}).get("decision")!="APPROVED" or not item.get("still",{}).get("reviewer"):
                errors.append(f"{scene_id}: still image has not passed named human review")
            if item.get("clip",{}).get("status")!="APPROVED" or not item.get("review",{}).get("reviewer") or item.get("review",{}).get("status")!="APPROVED":
                errors.append(f"{scene_id}: video clip has not passed named human review")
            clip_value=item.get("clip",{}).get("path")
            clip=ROOT/clip_value if clip_value else None
            if not clip or not clip.is_file() or clip.stat().st_size<100_000:
                errors.append(f"{scene_id}: approved clip file is missing")
                continue
            ffprobe=shutil.which("ffprobe")
            if not ffprobe:
                errors.append("ffprobe is required to validate main episode footage")
                break
            probe=subprocess.run([ffprobe,"-v","error","-show_streams","-show_format","-of","json",str(clip)],capture_output=True,text=True)
            if probe.returncode:
                errors.append(f"{scene_id}: ffprobe failed")
                continue
            meta=json.loads(probe.stdout)
            video=next((x for x in meta.get("streams",[]) if x.get("codec_type")=="video"),None)
            if not video or int(video.get("width",0))<=0 or int(video.get("height",0))<=0:
                errors.append(f"{scene_id}: no valid video stream")
            duration=float(meta.get("format",{}).get("duration",0))
            if duration+0.1<float(scene["duration_seconds"]):
                errors.append(f"{scene_id}: clip is shorter than its {scene['duration_seconds']}s scene slot")
    if not VOICE_REVIEW.is_file(): errors.append("voice_review.json is missing")
    else:
        review=read(VOICE_REVIEW)
        if review.get("status")!="APPROVED" or not review.get("reviewer"):
            errors.append("Egyptian voice has not passed named human audition review")
        rights=review.get("usage_rights",{})
        if rights.get("commercial_use_cleared") is not True or not str(rights.get("evidence","")).strip():
            errors.append("voice commercial-use rights are not evidenced")
    audio=ROOT/"public"/episode.get("audio_file","")
    if not audio.is_file() or audio.stat().st_size<100_000:
        errors.append("main episode narration mix is missing from public/"+episode.get("audio_file",""))
    if errors:
        print("MAIN EPISODE PREFLIGHT: BLOCKED")
        for error in errors: print("- "+error)
        output=os.environ.get("GITHUB_OUTPUT")
        if output:
            with open(output,"a",encoding="utf-8") as f: f.write("ready=false\n")
        return 0 if args.report_only else 1
    print("MAIN EPISODE PREFLIGHT: READY")
    output=os.environ.get("GITHUB_OUTPUT")
    if output:
        with open(output,"a",encoding="utf-8") as f: f.write("ready=true\n")
    return 0

if __name__=="__main__": raise SystemExit(main())
