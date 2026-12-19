#!/usr/bin/env python3
"""Assemble seven independently reviewed Egyptian-Arabic main-episode scene takes."""
from __future__ import annotations
import argparse, hashlib, json, os, shutil, subprocess, tempfile, wave
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
VOICE=ROOT/"production"/"voice"/"episode-001-main"
REVIEW=VOICE/"voice_review.json"
EPISODE=ROOT/"episodes"/"episode-001-main.json"
OUTPUT=ROOT/"public"/"episode-001-main"/"narration-mix.mp3"

def run(command):
    subprocess.run(command,check=True)

def inspect_inputs():
    errors=[]
    if not REVIEW.is_file(): return ["main episode voice_review.json is missing"]
    try: review=json.loads(REVIEW.read_text(encoding="utf-8"))
    except Exception as exc: return ["voice review JSON is invalid: "+str(exc)]
    if review.get("status")!="APPROVED" or not str(review.get("reviewer","")).strip() or not str(review.get("reviewed_at","")).strip():
        errors.append("main episode voice requires named human approval and review date")
    rights=review.get("usage_rights",{})
    if rights.get("commercial_use_cleared") is not True or not str(rights.get("evidence","")).strip():
        errors.append("main episode voice commercial-use rights lack evidence")
    speaker=review.get("selected_speaker")
    if not isinstance(speaker,str) or not speaker.strip(): errors.append("selected_speaker is missing")
    approved_takes=review.get("approved_takes",{})
    episode=json.loads(EPISODE.read_text(encoding="utf-8"))
    for scene in episode["scenes"]:
        p=VOICE/(speaker or "UNSELECTED")/(scene["id"]+".wav")
        if not p.is_file() or p.stat().st_size<10000:
            errors.append(f"missing reviewed take: {p.relative_to(ROOT)}")
            continue
        actual_hash=hashlib.sha256(p.read_bytes()).hexdigest()
        approved_hash=approved_takes.get(scene["id"],{}).get("sha256")
        if not approved_hash or approved_hash!=actual_hash:
            errors.append(f"{scene['id']}: exact WAV SHA-256 has not been approved by the reviewer")
        try:
            with wave.open(str(p),"rb") as audio:
                duration=audio.getnframes()/audio.getframerate()
                if audio.getframerate()!=48000 or audio.getnchannels()!=2:
                    errors.append(f"{scene['id']}: expected stereo 48kHz WAV")
                if duration>float(scene["duration_seconds"])+0.25:
                    errors.append(f"{scene['id']}: voice take {duration:.2f}s exceeds its {scene['duration_seconds']}s slot")
        except Exception as exc:
            errors.append(f"{scene['id']}: invalid WAV: {exc}")
    return errors

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--check",action="store_true",help="check readiness without creating audio")
    args=ap.parse_args()
    errors=inspect_inputs()
    if errors:
        print("MAIN VOICE: BLOCKED")
        for e in errors: print("- "+e)
        output=os.environ.get("GITHUB_OUTPUT")
        if output:
            with open(output,"a",encoding="utf-8") as f: f.write("ready=false\n")
        return 0 if args.check else 1
    output=os.environ.get("GITHUB_OUTPUT")
    if output:
        with open(output,"a",encoding="utf-8") as f: f.write("ready=true\n")
    if args.check:
        print("MAIN VOICE: READY (seven reviewed takes and rights evidence found)")
        return 0
    ffmpeg=shutil.which("ffmpeg")
    if not ffmpeg: raise SystemExit("FFmpeg is required")
    review=json.loads(REVIEW.read_text(encoding="utf-8"))
    speaker=review["selected_speaker"]
    episode=json.loads(EPISODE.read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory(prefix="btf-main-voice-") as tmp:
        tmp=Path(tmp); parts=[]
        for i,scene in enumerate(episode["scenes"],1):
            src=VOICE/speaker/(scene["id"]+".wav")
            normalized=tmp/f"scene-{i:02d}.wav"
            run([ffmpeg,"-y","-i",str(src),"-ar","48000","-ac","2","-c:a","pcm_s16le",str(normalized)])
            with wave.open(str(normalized),"rb") as audio:
                duration=audio.getnframes()/audio.getframerate()
            slot_duration=float(scene["duration_seconds"])
            gap_seconds=max(0.0,slot_duration-duration)
            parts.append(normalized)
            if gap_seconds>0.01:
                gap=tmp/f"scene-gap-{i:02d}.wav"
                run([ffmpeg,"-y","-f","lavfi","-i","anullsrc=channel_layout=stereo:sample_rate=48000","-t",f"{gap_seconds:.3f}","-c:a","pcm_s16le",str(gap)])
                parts.append(gap)
        listing=tmp/"concat.txt"
        listing.write_text("".join("file '"+str(p)+"'\n" for p in parts),encoding="utf-8")
        OUTPUT.parent.mkdir(parents=True,exist_ok=True)
        run([ffmpeg,"-y","-f","concat","-safe","0","-i",str(listing),"-af","loudnorm=I=-16:TP=-1.5:LRA=11","-ar","48000","-b:a","192k",str(OUTPUT)])
    probe=shutil.which("ffprobe")
    if probe:
        duration=float(subprocess.check_output([probe,"-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(OUTPUT)],text=True).strip())
        expected=sum(float(scene["duration_seconds"]) for scene in episode["scenes"])
        if abs(duration-expected)>0.75:
            raise SystemExit(f"Main narration mix duration {duration:.2f}s does not match episode timeline {expected:.2f}s")
    print(f"MAIN VOICE ASSEMBLED: {OUTPUT.relative_to(ROOT)} ({OUTPUT.stat().st_size} bytes)")

if __name__=="__main__": raise SystemExit(main())
