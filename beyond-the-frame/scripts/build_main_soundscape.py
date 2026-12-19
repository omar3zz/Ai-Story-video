#!/usr/bin/env python3
"""Generate a royalty-free procedural ambience bed and mix it under the approved narration."""
from __future__ import annotations
import argparse, json, shutil, subprocess, tempfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
EPISODE=ROOT/"episodes"/"episode-001-main.json"
NARRATION=ROOT/"public"/"episode-001-main"/"narration-mix.mp3"
OUTPUT=ROOT/"public"/"episode-001-main"/"final-mix.mp3"
AMBIENCE=ROOT/"public"/"episode-001-main"/"ambient-bed.wav"
SAMPLE_RATE=48000
# Frequency and filtering choices are original procedural sound design, not sampled music.
SCENE_TONES={
    "scene-01":(48,55,650),
    "scene-02":(74,80,1100),
    "scene-03":(38,42,520),
    "scene-04":(112,95,1700),
    "scene-05":(54,48,480),
    "scene-06":(32,36,420),
    "scene-07":(185,160,2400),
}

def run(command):
    subprocess.run(command,check=True,capture_output=True,text=True)

def main():
    ffmpeg=shutil.which("ffmpeg"); ffprobe=shutil.which("ffprobe")
    if not ffmpeg or not ffprobe: raise SystemExit("FFmpeg and FFprobe are required")
    ap=argparse.ArgumentParser()
    ap.add_argument("--ambience-only",action="store_true",help="generate and validate the ambience bed without narration")
    args=ap.parse_args()
    episode=json.loads(EPISODE.read_text(encoding="utf-8"))
    scenes=episode["scenes"]
    expected=sum(float(scene["duration_seconds"]) for scene in scenes)
    OUTPUT.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="btf-ambience-") as temp:
        temp=Path(temp); parts=[]
        for index,scene in enumerate(scenes,1):
            sid=scene["id"]
            if sid not in SCENE_TONES: raise SystemExit(f"No original ambience profile for {sid}")
            duration=float(scene["duration_seconds"])
            drone_hz,noise_high,noise_low=SCENE_TONES[sid]
            seed=index*1729
            noise=f"anoisesrc=color=pink:amplitude=0.055:sample_rate={SAMPLE_RATE}:duration={duration:.3f}:seed={seed}"
            drone=f"sine=frequency={drone_hz}:sample_rate={SAMPLE_RATE}:duration={duration:.3f}"
            filters=(
                f"[0:a]highpass=f=42,lowpass=f={noise_high},volume=0.20,"
                f"afade=t=in:st=0:d=1.2,afade=t=out:st={max(0,duration-1.2):.3f}:d=1.2[n];"
                f"[1:a]lowpass=f={noise_low},volume=0.12,tremolo=f=0.16:d=0.22[d];"
                "[n][d]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.75[a]"
            )
            path=temp/f"ambient-{index:02d}.wav"
            run([ffmpeg,"-y","-f","lavfi","-i",noise,"-f","lavfi","-i",drone,
                 "-filter_complex",filters,"-map","[a]","-ar",str(SAMPLE_RATE),"-ac","2","-c:a","pcm_s16le",str(path)])
            parts.append(path)
        listing=temp/"ambience-concat.txt"
        listing.write_text("".join("file '"+str(p)+"'\n" for p in parts),encoding="utf-8")
        run([ffmpeg,"-y","-f","concat","-safe","0","-i",str(listing),"-ar",str(SAMPLE_RATE),"-ac","2","-c:a","pcm_s16le",str(AMBIENCE)])
    ambience_duration=float(subprocess.check_output([ffprobe,"-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(AMBIENCE)],text=True).strip())
    if abs(ambience_duration-expected)>0.75:
        raise SystemExit(f"Ambience bed is {ambience_duration:.2f}s; expected {expected:.2f}s")
    if args.ambience_only:
        print(f"AMBIENCE BED READY: {AMBIENCE.relative_to(ROOT)} duration={ambience_duration:.2f}s.")
        return
    if not NARRATION.is_file(): raise SystemExit("Reviewed narration-mix.mp3 is missing")
    # Ambience stays deliberately quiet under dialogue; no external or copyrighted samples are used.
    run([ffmpeg,"-y","-i",str(NARRATION),"-i",str(AMBIENCE),
         "-filter_complex","[1:a]volume=0.16[amb];[0:a][amb]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11[mix]",
         "-map","[mix]","-t",f"{expected:.3f}","-ar",str(SAMPLE_RATE),"-b:a","192k",str(OUTPUT)])
    actual=float(subprocess.check_output([ffprobe,"-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(OUTPUT)],text=True).strip())
    if abs(actual-expected)>0.75:
        raise SystemExit(f"Final soundscape is {actual:.2f}s; expected {expected:.2f}s")
    print(f"FINAL SOUND DESIGN MIX READY: {OUTPUT.relative_to(ROOT)} duration={actual:.2f}s; procedural ambience only.")

if __name__=="__main__": main()
