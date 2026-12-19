#!/usr/bin/env python3
"""Build and validate fail-closed, still-first shot manifests for both episode formats."""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PRODUCTION = ROOT / "production"
CHARACTER_ID = "BTF-EXPLORER-2069"
SHORT = ROOT / "episodes" / "episode-001.json"
SHORT_INTAKE = PRODUCTION / "incoming" / "meta-ai" / "episode-001" / "manifest.json"
MAIN = ROOT / "episodes" / "episode-001-main.json"
HERO = PRODUCTION / "HERO_ASSET_MANIFEST.json"
OUT = {
    "episode-001-short": PRODUCTION / "shots" / "episode-001-short.json",
    "episode-001-main": PRODUCTION / "shots" / "episode-001-main.json",
}

def read(path):
    return json.loads(path.read_text(encoding="utf-8"))

def build():
    short, intake, main, hero = map(read, (SHORT, SHORT_INTAKE, MAIN, HERO))
    version = hero.get("identity_version", "UNVERSIONED")
    definitions = {
        "episode-001-short": ({"width":1080,"height":1920,"fps":30,"aspect_ratio":"9:16"}, 30, [
            (f"shot-{i:02d}", "teaser", beat.get("shot",""), intake.get("shots", [])[i-1].get("prompt", beat.get("shot","")) if i <= len(intake.get("shots", [])) else beat.get("shot",""), beat["time"][1]-beat["time"][0])
            for i, beat in enumerate(short.get("beats", []), 1)
        ]),
        "episode-001-main": ({"width":1920,"height":1080,"fps":30,"aspect_ratio":"16:9"}, main["runtime_seconds"], [
            (scene["id"], "main_episode", scene["visual_direction"], scene["visual_direction"], scene["duration_seconds"])
            for scene in main.get("scenes", [])
        ]),
    }
    built = {}
    for episode_id, (fmt, duration, entries) in definitions.items():
        shots=[]
        for shot_id, kind, direction, prompt, seconds in entries:
            shots.append({
                "id":shot_id,"kind":kind,"duration_seconds":seconds,"source_direction":direction,
                "character_id":CHARACTER_ID,"character_asset_version":version,
                "character_asset_status":"CANDIDATE_NOT_APPROVED","reference_asset_sha256":None,
                "prompt":prompt,
                "generation":{"provider":None,"model":None,"workflow_version":None,"seed":None,"generated_at":None,"attempts":0,"max_attempts":2},
                "still":{"path":f"production/stills/{episode_id}/{shot_id}.png","sha256":None,"status":"PLANNED","reviewer":None,"reviewed_at":None,"decision":"PENDING","checks":{"identity":"UNCHECKED","wardrobe":"UNCHECKED","props":"UNCHECKED","composition":"UNCHECKED","anatomy":"UNCHECKED"}},
                "clip":{"path":f"production/footage/{episode_id}/{shot_id}.mp4","sha256":None,"status":"PLANNED","duration_seconds":None,"width":None,"height":None,"fps":None},
                "review":{"status":"PENDING","reviewer":None,"reviewed_at":None,"notes":""},
                "production_status":"PLANNED"
            })
        built[episode_id]={"schema_version":"1.0.0","episode_id":episode_id,"format":fmt,"character_id":CHARACTER_ID,"source_status":"PREPRODUCTION","release_status":"BLOCKED","state_machine":["PLANNED","STILL_GENERATED","STILL_REVIEWED","CLIP_GENERATED","CLIP_REVIEWED","APPROVED"],"policy":{"require_canonical_character_approval":True,"require_still_human_review":True,"require_clip_human_review":True,"require_media_probe":True,"require_sha256":True,"missing_checks_fail_closed":True,"max_generation_attempts":2},"duration_seconds":duration,"shots":shots}
    return built

def validate(manifest, hero):
    errors=[]
    if manifest.get("character_id") != CHARACTER_ID: errors.append("wrong character_id")
    if manifest.get("release_status") != "BLOCKED": errors.append("new manifests must start BLOCKED")
    ids=set()
    for shot in manifest.get("shots",[]):
        sid=shot.get("id")
        if sid in ids: errors.append(f"{sid}: duplicate shot id")
        ids.add(sid)
        if shot.get("character_id") != CHARACTER_ID: errors.append(f"{sid}: character identity mismatch")
        if shot.get("production_status") == "APPROVED": errors.append(f"{sid}: generator must not pre-approve a shot")
        if shot.get("still",{}).get("status") == "APPROVED" and (not shot["still"].get("reviewer") or shot["still"].get("decision") != "APPROVED"):
            errors.append(f"{sid}: still approval lacks named human decision")
        if shot.get("clip",{}).get("status") == "APPROVED" and (not shot.get("review",{}).get("reviewer") or shot["review"].get("status") != "APPROVED"):
            errors.append(f"{sid}: clip approval lacks named human decision")
        if shot.get("generation",{}).get("attempts",0) > shot.get("generation",{}).get("max_attempts",2):
            errors.append(f"{sid}: generation retry limit exceeded")
    if hero.get("asset_status") != "APPROVED_FOR_EPISODE_USE" and manifest.get("release_status") != "BLOCKED":
        errors.append("unapproved character must block release")
    return errors

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--write",action="store_true")
    ap.add_argument("--check",action="store_true")
    args=ap.parse_args()
    built=build()
    hero=read(HERO)
    failures=[]
    for episode_id,path in OUT.items():
        expected=built[episode_id]
        if args.write:
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_text(json.dumps(expected,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        if not path.is_file():
            failures.append(f"{path.relative_to(ROOT)} is missing; run with --write")
            continue
        current=read(path)
        failures.extend(f"{episode_id}: {e}" for e in validate(current,hero))
        if args.check and current != expected:
            failures.append(f"{episode_id}: checked-in manifest differs from source; regenerate with --write")
        if current.get("release_status") != "BLOCKED":
            failures.append(f"{episode_id}: release must remain BLOCKED until all gates pass")
        print(f"{episode_id}: {len(current.get('shots',[]))} shots; {current.get('release_status')}")
    if failures:
        print("SHOT MANIFEST CHECK: FAIL")
        print("\n".join("- "+e for e in failures),file=sys.stderr)
        return 1
    print("SHOT MANIFEST CHECK: PASS (preproduction only; no footage is implied)")
    return 0

if __name__=="__main__":
    raise SystemExit(main())
