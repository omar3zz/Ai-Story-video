#!/usr/bin/env python3
"""Fail-closed validator for both the 30s teaser and 235s main episode."""
import argparse, json, math, shutil, subprocess, sys
from pathlib import Path

def fail(message):
    print("FAIL: " + message, file=sys.stderr)
    raise SystemExit(1)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--episode",required=True,type=Path)
    ap.add_argument("--video",type=Path)
    ap.add_argument("--min-duration",type=float)
    ap.add_argument("--max-duration",type=float)
    args=ap.parse_args()
    try:
        data=json.loads(args.episode.read_text(encoding="utf-8"))
    except Exception as exc:
        fail("cannot parse episode JSON: "+str(exc))

    is_short="beats" in data
    if is_short:
        for key in ("series","episode","title","format","beats","continuity_bible","qa_gates"):
            if key not in data: fail("missing top-level field: "+key)
        fmt=data["format"]
        width,height,fps=fmt.get("width"),fmt.get("height"),fmt.get("fps")
        target=float(fmt.get("target_duration_seconds",0))
        entries=data["beats"]
        if (width,height,fps,fmt.get("aspect_ratio")) != (1080,1920,30,"9:16"):
            fail("short format must be vertical 1080x1920 at 30fps")
        previous_end,ids=0.0,set()
        for i,beat in enumerate(entries,1):
            for key in ("id","time","purpose","narration","narration_en","shot","camera","sound"):
                if key not in beat: fail("beat %d missing %s"%(i,key))
            if beat["id"] in ids: fail("duplicate beat id: "+str(beat["id"]))
            ids.add(beat["id"])
            span=beat["time"]
            if not isinstance(span,list) or len(span)!=2: fail("beat %s time must be [start,end]"%beat["id"])
            start,end=map(float,span)
            if not (math.isfinite(start) and math.isfinite(end) and start<end): fail("invalid time range: "+beat["id"])
            if start < previous_end-0.001: fail("overlapping beat: "+beat["id"])
            if not all(str(beat[k]).strip() for k in ("narration","narration_en","shot","camera")): fail("empty creative field: "+beat["id"])
            previous_end=end
        if not entries or abs(previous_end-target)>0.05: fail("teaser beats do not fill target runtime")
        episode_name=data["title"]
    else:
        for key in ("episode_id","title","runtime_seconds","fps","width","height","character_id","release_gate","scenes"):
            if key not in data: fail("missing main-episode field: "+key)
        width,height,fps=data["width"],data["height"],data["fps"]
        target=float(data["runtime_seconds"])
        entries=data["scenes"]
        if (width,height,fps)!=(1920,1080,30): fail("main episode must be 1920x1080 at 30fps")
        total=0
        ids=set()
        for i,scene in enumerate(entries,1):
            for key in ("id","title","duration_seconds","file","arabic_caption","english_caption","visual_direction"):
                if key not in scene: fail("scene %d missing %s"%(i,key))
            if scene["id"] in ids: fail("duplicate scene id: "+scene["id"])
            ids.add(scene["id"])
            if not all(str(scene[k]).strip() for k in ("title","file","arabic_caption","english_caption","visual_direction")):
                fail("scene has empty creative field: "+scene["id"])
            if float(scene["duration_seconds"])<=0: fail("non-positive scene duration: "+scene["id"])
            total+=float(scene["duration_seconds"])
        if len(entries)!=7: fail("main episode requires seven screenplay scenes")
        if abs(total-target)>0.05: fail("main scene durations %.2fs do not equal runtime %.2fs"%(total,target))
        gate=data["release_gate"]
        if not all(gate.get(k) is True for k in ("require_approved_character","require_all_scene_footage","require_approved_voice","require_subtitle_review","require_full_decode_validation")):
            fail("main episode release gates must all be enabled")
        episode_name=data["title"]

    if args.video:
        if not args.video.is_file() or args.video.stat().st_size<100000: fail("video missing or implausibly small")
        ffprobe,ffmpeg=shutil.which("ffprobe"),shutil.which("ffmpeg")
        if not ffprobe or not ffmpeg: fail("ffprobe and ffmpeg are required")
        probe=subprocess.run([ffprobe,"-v","error","-show_streams","-show_format","-of","json",str(args.video)],capture_output=True,text=True)
        if probe.returncode: fail("ffprobe failed: "+probe.stderr[-1000:])
        meta=json.loads(probe.stdout); streams=meta.get("streams",[])
        video=next((s for s in streams if s.get("codec_type")=="video"),None)
        audio=next((s for s in streams if s.get("codec_type")=="audio"),None)
        if not video: fail("no video stream")
        if (int(video.get("width",0)),int(video.get("height",0)))!=(width,height): fail("wrong video dimensions")
        num,den=video.get("avg_frame_rate","0/1").split("/")
        rate=float(num)/max(float(den),1.0)
        if abs(rate-fps)>0.05: fail("expected %dfps, got %.2f"%(fps,rate))
        duration=float(meta.get("format",{}).get("duration",0))
        low=args.min_duration if args.min_duration is not None else target-0.5
        high=args.max_duration if args.max_duration is not None else target+0.5
        if not low<=duration<=high: fail("duration %.2fs outside %.2f–%.2fs"%(duration,low,high))
        if not audio: fail("no audio stream")
        decode=subprocess.run([ffmpeg,"-v","error","-i",str(args.video),"-f","null","-"],capture_output=True,text=True)
        if decode.returncode: fail("full decode failed: "+decode.stderr[-1000:])
        print("MEDIA_OK duration=%.2fs fps=%.2f size=%dx%d audio=yes"%(duration,rate,width,height))
    print("EPISODE_PREFLIGHT_OK type=%s scenes=%d target=%.2fs title=%s"%("short" if is_short else "main",len(entries),target,episode_name))

if __name__=="__main__": main()
