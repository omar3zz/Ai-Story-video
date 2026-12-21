#!/usr/bin/env python3
"""Fail-closed readiness gate for the 235-second landscape main episode."""
from __future__ import annotations
import argparse, hashlib, json, os, shutil, subprocess, sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
EPISODE=ROOT/"episodes"/"episode-001-main.json"
SHOTS=ROOT/"production"/"shots"/"episode-001-main.json"
HERO=ROOT/"production"/"HERO_ASSET_MANIFEST.json"
SERIES_PROFILE=ROOT/"production"/"SERIES_IDENTITY_PROFILE.json"
VOICE_REVIEW=ROOT/"production"/"voice"/"episode-001-main"/"voice_review.json"
VOICE_SCRIPT=ROOT/"episodes"/"episode-001-main-voice-script.json"
POLICY=ROOT/"production"/"FREE_ONLY_PROVIDER_POLICY.json"

def read(path):
    return json.loads(path.read_text(encoding="utf-8"))

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--report-only",action="store_true")
    args=ap.parse_args()
    errors=[]
    episode=read(EPISODE)
    if not POLICY.is_file():
        errors.append("free-only provider policy is missing")
    else:
        policy=read(POLICY)
        if policy.get("paid_services_allowed") is not False or policy.get("paid_credits_allowed") is not False or policy.get("paid_fallback_allowed") is not False:
            errors.append("production policy does not explicitly prohibit paid services, credits and fallbacks")
        delegated=policy.get("autonomous_quality_review",{})
        required_scope={"canonical_character_visual_asset","egyptian_arabic_voice_asset","scene_asset_quality"}
        if delegated.get("enabled") is not True or delegated.get("delegated_by_user") is not True:
            errors.append("user-delegated criteria-based approval is not enabled")
        if not required_scope.issubset(set(delegated.get("scope",[]))):
            errors.append("delegated approval policy does not cover character, Egyptian voice and scene quality")
        if delegated.get("never_mark_approved_without_asset_and_evidence") is not True:
            errors.append("delegated approval requires real assets and recorded evidence")
        if policy.get("paid_services_allowed") is not False or policy.get("paid_credits_allowed") is not False or policy.get("paid_fallback_allowed") is not False:
            errors.append("delegated approval must prohibit paid tools and credits")
    profile={}
    if not SERIES_PROFILE.is_file():
        errors.append("series character/voice identity profile is missing")
    else:
        profile=read(SERIES_PROFILE)
        character=profile.get("character",{})
        voice=profile.get("voice",{})
        if profile.get("series",{}).get("id")!="BEYOND-THE-FRAME":
            errors.append("series identity profile has the wrong series ID")
        if character.get("id")!="BTF-EXPLORER-2069":
            errors.append("series identity profile has the wrong Explorer character ID")
        if voice.get("profile_id")!="BTF-EG-VOICE-001" or voice.get("language")!="ar-EG":
            errors.append("series identity profile has a missing or mismatched Egyptian voice profile")
        if character.get("approval",{}).get("approved") is not True:
            errors.append("series Explorer visual identity has not been approved")
    hero={}
    if not HERO.is_file(): errors.append("Explorer master asset manifest is missing")
    else:
        hero=read(HERO); approval=hero.get("visual_approval",{})
        if profile.get("character",{}).get("id")!=hero.get("character_id"):
            errors.append("series identity profile and hero manifest character IDs do not match")
        if profile.get("character",{}).get("identity_version")!=hero.get("identity_version"):
            errors.append("series identity profile and hero manifest identity versions do not match")
        if hero.get("asset_status")!="APPROVED_FOR_EPISODE_USE" or approval.get("approved") is not True or not approval.get("reviewer"):
            errors.append("canonical Explorer asset has not passed named visual and deformation review")
        canonical=hero.get("canonical_artifact") or {}
        canonical_path=ROOT/canonical.get("path","")
        canonical_sha=canonical.get("sha256")
        if not canonical.get("path") or not canonical_sha or not canonical_path.is_file():
            errors.append("approved canonical Explorer asset file/path/SHA-256 is missing")
        elif hashlib.sha256(canonical_path.read_bytes()).hexdigest()!=canonical_sha:
            errors.append("canonical Explorer asset SHA-256 does not match HERO_ASSET_MANIFEST.json")
    if not SHOTS.is_file(): errors.append("main episode per-scene production manifest is missing")
    else:
        manifest=read(SHOTS)
        canonical=hero.get("canonical_artifact") or {}
        canonical_sha=canonical.get("sha256")
        if manifest.get("release_status")!="APPROVED": errors.append("main episode shot manifest is not APPROVED")
        scenes={s["id"]:s for s in episode.get("scenes",[])}
        items={s.get("id"):s for s in manifest.get("shots",[])}
        if set(items)!=set(scenes): errors.append("main episode shot manifest does not exactly match the seven screenplay scenes")
        for scene_id,scene in scenes.items():
            item=items.get(scene_id)
            if not item: continue
            if item.get("production_status")!="APPROVED": errors.append(f"{scene_id}: shot is not approved")
            if item.get("character_asset_version")!=hero.get("identity_version"):
                errors.append(f"{scene_id}: shot does not use the current canonical Explorer version")
            if item.get("character_asset_status")!="APPROVED_FOR_EPISODE_USE" or not canonical_sha or item.get("reference_asset_sha256")!=canonical_sha:
                errors.append(f"{scene_id}: shot is not bound to the exact approved canonical Explorer asset SHA-256")
            if item.get("still",{}).get("status")!="APPROVED" or item.get("still",{}).get("decision")!="APPROVED" or not item.get("still",{}).get("reviewer"):
                errors.append(f"{scene_id}: still image has not passed named human review")
            if item.get("clip",{}).get("status")!="APPROVED" or not item.get("review",{}).get("reviewer") or item.get("review",{}).get("status")!="APPROVED":
                errors.append(f"{scene_id}: video clip has not passed named human review")
            clip_value=item.get("clip",{}).get("path")
            clip=ROOT/clip_value if clip_value else None
            if not clip or not clip.is_file() or clip.stat().st_size<100_000:
                errors.append(f"{scene_id}: approved clip file is missing")
                continue
            if not item.get("clip",{}).get("sha256") or hashlib.sha256(clip.read_bytes()).hexdigest()!=item["clip"]["sha256"]:
                errors.append(f"{scene_id}: clip SHA-256 is missing or does not match")
            still_value=item.get("still",{}).get("path")
            still=ROOT/still_value if still_value else None
            if not still or not still.is_file() or not item.get("still",{}).get("sha256") or hashlib.sha256(still.read_bytes()).hexdigest()!=item["still"]["sha256"]:
                errors.append(f"{scene_id}: reviewed still image or SHA-256 is missing")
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
            if not video:
                errors.append(f"{scene_id}: no valid video stream")
            else:
                if (int(video.get("width",0)),int(video.get("height",0)))!=(1920,1080):
                    errors.append(f"{scene_id}: expected 1920x1080 footage")
                num,den=video.get("avg_frame_rate","0/1").split("/")
                rate=float(num)/max(float(den),1.0)
                if abs(rate-30)>0.05: errors.append(f"{scene_id}: expected 30fps, got {rate:.2f}")
            duration=float(meta.get("format",{}).get("duration",0))
            if duration+0.1<float(scene["duration_seconds"]):
                errors.append(f"{scene_id}: clip is shorter than its {scene['duration_seconds']}s scene slot")
            ffmpeg=shutil.which("ffmpeg")
            if ffmpeg:
                decode=subprocess.run([ffmpeg,"-v","error","-i",str(clip),"-f","null","-"],capture_output=True,text=True)
                if decode.returncode: errors.append(f"{scene_id}: full decode failed: {decode.stderr[-500:]}")
    if not VOICE_SCRIPT.is_file():
        errors.append("main episode voice script is missing")
    else:
        voice_script=read(VOICE_SCRIPT)
        voice_profile=profile.get("voice",{})
        if voice_script.get("default_voice")!=voice_profile.get("voice_id"):
            errors.append("voice script default voice does not match the series-wide voice profile")
        if voice_script.get("language")!=voice_profile.get("language"):
            errors.append("voice script language does not match the series-wide voice profile")
    if not VOICE_REVIEW.is_file(): errors.append("voice_review.json is missing")
    else:
        review=read(VOICE_REVIEW)
        if profile.get("voice",{}).get("status")!="APPROVED" or profile.get("voice",{}).get("approval",{}).get("approved") is not True:
            errors.append("series-wide Egyptian voice profile is not approved")
        if review.get("status")!="APPROVED" or not review.get("reviewer"):
            errors.append("Egyptian voice has not passed named human audition review")
        rights=review.get("usage_rights",{})
        if rights.get("commercial_use_cleared") is not True or not str(rights.get("evidence","")).strip():
            errors.append("voice commercial-use rights are not evidenced")
    audio=ROOT/"public"/episode.get("audio_file","")
    if not audio.is_file() or audio.stat().st_size<100_000:
        errors.append("main episode narration mix is missing from public/"+episode.get("audio_file",""))
    subtitle_dir=ROOT/"production"/"subtitles"/"episode-001-main"
    subtitle_review_path=subtitle_dir/"review.json"
    subtitle_manifest_path=subtitle_dir/"subtitle_manifest.json"
    if not subtitle_review_path.is_file() or not subtitle_manifest_path.is_file():
        errors.append("bilingual subtitle review record or generated subtitle manifest is missing")
    else:
        subtitle_review=read(subtitle_review_path)
        subtitle_manifest=read(subtitle_manifest_path)
        if subtitle_review.get("status")!="APPROVED" or not str(subtitle_review.get("reviewer","")).strip():
            errors.append("Arabic/English subtitles have not passed named human review")
        for lang in ("ar","en"):
            track=subtitle_manifest.get("tracks",{}).get(lang,{})
            srt=ROOT/track.get("path","")
            if not srt.is_file():
                errors.append(f"{lang} subtitle SRT file is missing")
                continue
            actual_hash=hashlib.sha256(srt.read_bytes()).hexdigest()
            if not track.get("sha256") or actual_hash!=track["sha256"]:
                errors.append(f"{lang} subtitle SRT SHA-256 does not match its manifest")
            approved=subtitle_review.get("tracks",{}).get(lang,{})
            if approved.get("sha256")!=actual_hash:
                errors.append(f"{lang} subtitle review does not approve this exact SRT version")
        remotion=subtitle_manifest.get("remotion_json",{})
        remotion_path=ROOT/remotion.get("path","")
        if not remotion_path.is_file():
            errors.append("Remotion subtitle cue JSON is missing")
        elif not remotion.get("sha256") or hashlib.sha256(remotion_path.read_bytes()).hexdigest()!=remotion["sha256"]:
            errors.append("Remotion subtitle cue JSON SHA-256 does not match its manifest")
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
