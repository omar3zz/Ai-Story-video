#!/usr/bin/env python3
"""Build bilingual dialogue SRTs when timed voice takes exist; otherwise scene-summary captions."""
from __future__ import annotations
import hashlib, json, math
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
EPISODE=ROOT/"episodes"/"episode-001-main.json"
VOICE_MANIFEST=ROOT/"production"/"voice"/"episode-001-main"/"audition_manifest.json"
VOICE_SPEC=ROOT/"episodes"/"episode-001-main-voice-script.json"
OUT=ROOT/"public"/"episode-001-main"
REVIEW_DIR=ROOT/"production"/"subtitles"/"episode-001-main"
REMOTION_JSON=ROOT/"episodes"/"episode-001-main-subtitles.json"

def stamp(seconds: float) -> str:
    millis=round(seconds*1000)
    hours,millis=divmod(millis,3_600_000)
    minutes,millis=divmod(millis,60_000)
    secs,millis=divmod(millis,1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"

def dialogue_cues(episode_scenes, voice_manifest):
    """Return timed dialogue cues, or None only when timing has not been supplied.

    A partially populated or malformed timing manifest is an error, never a
    reason to silently fall back to generic scene-summary captions.
    """
    manifest_scenes=voice_manifest.get("scenes",[])
    scene_ids=[scene.get("id") for scene in manifest_scenes]
    if len(scene_ids)!=len(set(scene_ids)):
        raise SystemExit("Voice manifest contains duplicate scene IDs")
    voice_scenes={scene["id"]:scene for scene in manifest_scenes}
    voice_spec=json.loads(VOICE_SPEC.read_text(encoding="utf-8"))
    spec_scenes={scene["id"]:scene for scene in voice_spec["scenes"]}
    expected_ids=[scene["id"] for scene in episode_scenes]
    if set(voice_scenes)!=set(expected_ids) or set(spec_scenes)!=set(expected_ids):
        return None

    # An entirely untimed audition is expected; mixed timed/untimed data is not.
    all_lines=[line for scene in manifest_scenes for line in scene.get("lines",[])]
    has_any_timing=any("start_seconds" in line or "end_seconds" in line for line in all_lines)
    has_all_timing=all("start_seconds" in line and "end_seconds" in line for line in all_lines)
    if not has_any_timing:
        return None
    if not has_all_timing:
        raise SystemExit("Voice manifest has partial line timings; refusing summary-caption fallback")

    cues=[]; scene_offset=0.0
    for scene in episode_scenes:
        voice_scene=voice_scenes[scene["id"]]
        lines=voice_scene.get("lines",[])
        expected=spec_scenes[scene["id"]]["lines"]
        if len(lines)!=len(expected):
            raise SystemExit(f"{scene['id']}: voice manifest line count does not match the approved script")
        previous_end=0.0
        for index,(line,script_line) in enumerate(zip(lines,expected),1):
            for key in ("text","english_text"):
                if str(line.get(key,"")).strip()!=str(script_line.get(key,"")).strip():
                    raise SystemExit(f"{scene['id']} line {index}: {key} differs from the approved voice script")
            if not str(line.get("text","")).strip() or not str(line.get("english_text","")).strip():
                raise SystemExit(f"{scene['id']} line {index}: missing Arabic or English subtitle text")
            try:
                start=float(line["start_seconds"]); end=float(line["end_seconds"])
            except (TypeError,ValueError):
                raise SystemExit(f"{scene['id']} line {index}: timing must be numeric")
            if not math.isfinite(start) or not math.isfinite(end):
                raise SystemExit(f"{scene['id']} line {index}: timing must be finite")
            if start<0 or end<=start or end>float(scene["duration_seconds"])+0.25:
                raise SystemExit(f"{scene['id']} line {index}: invalid dialogue subtitle timing {start:.3f}-{end:.3f}s")
            if start<previous_end-0.02:
                raise SystemExit(f"{scene['id']} line {index}: subtitle timing overlaps or is out of order")
            cues.append({
                "start_seconds":round(scene_offset+start,3),
                "end_seconds":round(scene_offset+end,3),
                "arabic_text":str(line["text"]).strip(),
                "english_text":str(line["english_text"]).strip(),
                "scene_id":scene["id"],"role":line.get("role","")
            })
            previous_end=end
        scene_offset+=float(scene["duration_seconds"])
    return cues

def summary_cues(scenes):
    cues=[]; cursor=0.0
    for scene in scenes:
        duration=float(scene["duration_seconds"])
        cue_duration=min(8.0,duration)
        start=cursor+(duration-cue_duration)/2
        cues.append({
            "start_seconds":round(start,3),"end_seconds":round(start+cue_duration,3),
            "arabic_text":str(scene["arabic_caption"]).strip(),
            "english_text":str(scene["english_caption"]).strip(),
            "scene_id":scene["id"],"role":"scene_summary"
        })
        cursor+=duration
    return cues

def srt_track(cues,key):
    output=[]
    for index,cue in enumerate(cues,1):
        text=str(cue[key]).strip()
        if not text: raise ValueError(f"Subtitle cue {index} has empty {key}")
        output.extend([str(index),f"{stamp(cue['start_seconds'])} --> {stamp(cue['end_seconds'])}",text,""])
    return "\n".join(output)+"\n"

def main():
    episode=json.loads(EPISODE.read_text(encoding="utf-8"))
    scenes=episode["scenes"]
    if len(scenes)!=7: raise SystemExit("Expected seven main-episode scenes")
    expected=float(episode["runtime_seconds"])
    OUT.mkdir(parents=True,exist_ok=True)
    REVIEW_DIR.mkdir(parents=True,exist_ok=True)
    voice_manifest=json.loads(VOICE_MANIFEST.read_text(encoding="utf-8")) if VOICE_MANIFEST.is_file() else {}
    cues=dialogue_cues(scenes,voice_manifest)
    source="dialogue" if cues else "scene_summary"
    if cues is None: cues=summary_cues(scenes)
    if any(cue["start_seconds"]<0 or cue["end_seconds"]>expected+0.25 or cue["end_seconds"]<=cue["start_seconds"] for cue in cues):
        raise SystemExit("Subtitle cue falls outside the 235-second episode timeline")
    tracks={}
    for lang,key in (("ar","arabic_text"),("en","english_text")):
        content=srt_track(cues,key)
        path=OUT/f"subtitles.{lang}.srt"
        path.write_text(content,encoding="utf-8")
        tracks[lang]={
            "path":str(path.relative_to(ROOT)),
            "sha256":hashlib.sha256(path.read_bytes()).hexdigest(),
            "cues":len(cues),"source":source
        }
    remotion_payload={
        "episode_id":episode["episode_id"],"source":source,
        "fps":episode["fps"],"cues":cues
    }
    REMOTION_JSON.write_text(json.dumps(remotion_payload,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    remotion_sha256=hashlib.sha256(REMOTION_JSON.read_bytes()).hexdigest()
    review_path=REVIEW_DIR/"review.json"
    notes=("Review every spoken line, Arabic RTL rendering, English wording, line breaks and timing against the audition WAVs."
           if source=="dialogue" else
           "Dialogue timing is not available yet. These are temporary scene-summary captions, not verbatim dialogue subtitles. Replace them after timed voice takes are generated.")
    if review_path.exists():
        review=json.loads(review_path.read_text(encoding="utf-8"))
        old_hashes={lang:review.get("tracks",{}).get(lang,{}).get("sha256") for lang in ("ar","en")}
        new_hashes={lang:tracks[lang]["sha256"] for lang in ("ar","en")}
        if old_hashes!=new_hashes:
            review.update({"status":"NEEDS_REVIEW","reviewer":"","reviewed_at":"","tracks":{},"notes":notes})
        else:
            review["notes"]=notes
    else:
        review={"status":"NEEDS_REVIEW","reviewer":"","reviewed_at":"","tracks":{},"notes":notes}
    review_path.write_text(json.dumps(review,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    manifest={
        "episode_id":episode["episode_id"],"runtime_seconds":expected,
        "status":"GENERATED_NEEDS_HUMAN_REVIEW","source":source,
        "voice_manifest_used":str(VOICE_MANIFEST.relative_to(ROOT)) if source=="dialogue" else None,
        "tracks":tracks,
        "remotion_json":{"path":str(REMOTION_JSON.relative_to(ROOT)),"sha256":remotion_sha256,"cues":len(cues)}
    }
    (REVIEW_DIR/"subtitle_manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f"SUBTITLES_GENERATED: {source} tracks; human review remains pending.")
    for lang,item in tracks.items(): print(f"{lang}: {item['path']} cues={item['cues']} sha256={item['sha256']}")
if __name__=="__main__": main()
