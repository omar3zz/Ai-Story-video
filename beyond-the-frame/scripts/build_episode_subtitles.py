#!/usr/bin/env python3
"""Build separate Arabic and English SRT scene-summary caption tracks."""
from __future__ import annotations
import hashlib, json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
EPISODE=ROOT/"episodes"/"episode-001-main.json"
OUT=ROOT/"public"/"episode-001-main"
REVIEW_DIR=ROOT/"production"/"subtitles"/"episode-001-main"

def stamp(seconds: float) -> str:
    millis=round(seconds*1000)
    hours,millis=divmod(millis,3_600_000)
    minutes,millis=divmod(millis,60_000)
    secs,millis=divmod(millis,1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"

def make_track(scenes, key):
    cues=[]
    cursor=0.0
    for index,scene in enumerate(scenes,1):
        duration=float(scene["duration_seconds"])
        text=str(scene[key]).strip()
        if not text: raise ValueError(f"{scene['id']} has empty {key}")
        cue_duration=min(8.0,duration)
        cue_start=cursor+(duration-cue_duration)/2
        cues.extend([str(index),f"{stamp(cue_start)} --> {stamp(cue_start+cue_duration)}",text,""])
        cursor+=duration
    return "\n".join(cues),cursor

def main():
    episode=json.loads(EPISODE.read_text(encoding="utf-8"))
    scenes=episode["scenes"]
    if len(scenes)!=7: raise SystemExit("Expected seven main-episode scenes")
    expected=float(episode["runtime_seconds"])
    OUT.mkdir(parents=True,exist_ok=True)
    REVIEW_DIR.mkdir(parents=True,exist_ok=True)
    tracks={}
    for lang,key in (("ar","arabic_caption"),("en","english_caption")):
        content,total=make_track(scenes,key)
        if abs(total-expected)>0.05: raise SystemExit(f"{lang} subtitle coverage {total}s != runtime {expected}s")
        path=OUT/f"subtitles.{lang}.srt"
        path.write_text(content+"\n",encoding="utf-8")
        tracks[lang]={"path":str(path.relative_to(ROOT)),"sha256":hashlib.sha256(path.read_bytes()).hexdigest(),"cues":len(scenes)}
    review_path=REVIEW_DIR/"review.json"
    if not review_path.exists():
        review={"status":"NEEDS_REVIEW","reviewer":"","reviewed_at":"","tracks":{},"notes":"Review Arabic RTL rendering, English wording, line breaks, readability and placement against scene cuts. These are scene-summary captions, not verbatim dialogue subtitles."}
        review_path.write_text(json.dumps(review,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    manifest={"episode_id":episode["episode_id"],"runtime_seconds":expected,"status":"GENERATED_NEEDS_HUMAN_REVIEW","tracks":tracks}
    (REVIEW_DIR/"subtitle_manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("SUBTITLES_GENERATED: Arabic and English scene-summary SRT tracks; review remains pending.")
    for lang,item in tracks.items(): print(f"{lang}: {item['path']} sha256={item['sha256']}")
if __name__=="__main__": main()
