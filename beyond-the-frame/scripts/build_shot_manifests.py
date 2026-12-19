#!/usr/bin/env python3
"""Build and validate fail-closed, still-first shot manifests for both episode formats."""
from __future__ import annotations
import argparse, hashlib, json, sys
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
    canonical = hero.get("canonical_artifact") or {}
    canonical_sha256 = canonical.get("sha256")
    canonical_path = ROOT / canonical.get("path","")
    canonical_file_valid = (
        bool(canonical.get("path")) and bool(canonical_sha256) and canonical_path.is_file()
        and hashlib.sha256(canonical_path.read_bytes()).hexdigest() == canonical_sha256
    )
    hero_approved = (
        hero.get("asset_status") == "APPROVED_FOR_EPISODE_USE"
        and hero.get("visual_approval", {}).get("approved") is True
        and canonical_file_valid
    )
    character_status = "APPROVED_FOR_EPISODE_USE" if hero_approved else "CANDIDATE_NOT_APPROVED"
    reference_sha256 = canonical_sha256 if hero_approved else None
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
                "character_asset_status":character_status,"reference_asset_sha256":reference_sha256,
                "prompt":prompt,
                "generation":{"provider":None,"model":None,"workflow_version":None,"seed":None,"generated_at":None,"attempts":0,"max_attempts":2},
                "still":{"path":f"production/stills/{episode_id}/{shot_id}.png","sha256":None,"status":"PLANNED","reviewer":None,"reviewed_at":None,"decision":"PENDING","checks":{"identity":"UNCHECKED","wardrobe":"UNCHECKED","props":"UNCHECKED","composition":"UNCHECKED","anatomy":"UNCHECKED"}},
                "clip":{"path":f"production/footage/{episode_id}/{shot_id}.mp4","sha256":None,"status":"PLANNED","duration_seconds":None,"width":None,"height":None,"fps":None},
                "review":{"status":"PENDING","reviewer":None,"reviewed_at":None,"notes":""},
                "production_status":"PLANNED"
            })
        built[episode_id]={"schema_version":"1.0.0","episode_id":episode_id,"format":fmt,"character_id":CHARACTER_ID,"source_status":"PREPRODUCTION","release_status":"BLOCKED","state_machine":["PLANNED","STILL_GENERATED","STILL_REVIEWED","CLIP_GENERATED","CLIP_REVIEWED","APPROVED"],"policy":{"require_canonical_character_approval":True,"require_still_human_review":True,"require_clip_human_review":True,"require_media_probe":True,"require_sha256":True,"missing_checks_fail_closed":True,"max_generation_attempts":2},"duration_seconds":duration,"shots":shots}
    return built

def structural_errors(current, expected):
    """Compare source-controlled shot structure without rejecting human review metadata."""
    errors=[]
    for field in ("episode_id","format","character_id","duration_seconds"):
        if current.get(field) != expected.get(field):
            errors.append(f"{field} differs from the screenplay source")
    current_shots={s.get("id"):s for s in current.get("shots",[])}
    expected_shots={s.get("id"):s for s in expected.get("shots",[])}
    if set(current_shots) != set(expected_shots):
        errors.append("shot IDs do not exactly match the screenplay source")
    for sid, template in expected_shots.items():
        shot=current_shots.get(sid)
        if not shot: continue
        for field in ("kind","duration_seconds","source_direction","character_id","character_asset_version","character_asset_status","reference_asset_sha256","prompt"):
            if shot.get(field) != template.get(field):
                errors.append(f"{sid}: source-controlled field {field} differs from screenplay/template")
        for section in ("still","clip"):
            if shot.get(section,{}).get("path") != template.get(section,{}).get("path"):
                errors.append(f"{sid}: {section} asset path differs from the production template")
        if shot.get("generation",{}).get("max_attempts") != template.get("generation",{}).get("max_attempts"):
            errors.append(f"{sid}: generation retry policy differs from template")
    return errors

def validate(manifest, hero):
    errors=[]
    if manifest.get("character_id") != CHARACTER_ID: errors.append("wrong character_id")
    release=manifest.get("release_status")
    if release not in ("BLOCKED","APPROVED"): errors.append("release_status must be BLOCKED or APPROVED")
    ids=set()
    for shot in manifest.get("shots",[]):
        sid=shot.get("id")
        if sid in ids: errors.append(f"{sid}: duplicate shot id")
        ids.add(sid)
        if shot.get("character_id") != CHARACTER_ID: errors.append(f"{sid}: character identity mismatch")
        if shot.get("still",{}).get("status") == "APPROVED" and (not shot["still"].get("reviewer") or shot["still"].get("decision") != "APPROVED"):
            errors.append(f"{sid}: still approval lacks named human decision")
        if shot.get("clip",{}).get("status") == "APPROVED" and (not shot.get("review",{}).get("reviewer") or shot["review"].get("status") != "APPROVED"):
            errors.append(f"{sid}: clip approval lacks named human decision")
        if shot.get("generation",{}).get("attempts",0) > shot.get("generation",{}).get("max_attempts",2):
            errors.append(f"{sid}: generation retry limit exceeded")
    if release == "APPROVED":
        if hero.get("asset_status") != "APPROVED_FOR_EPISODE_USE" or hero.get("visual_approval",{}).get("approved") is not True:
            errors.append("release cannot be APPROVED while the canonical character is unapproved")
        for shot in manifest.get("shots",[]):
            sid=shot.get("id","unknown")
            if shot.get("production_status") != "APPROVED":
                errors.append(f"{sid}: release cannot be APPROVED while the shot is not APPROVED")
            if shot.get("still",{}).get("status") != "APPROVED" or shot.get("still",{}).get("decision") != "APPROVED" or not shot.get("still",{}).get("reviewer"):
                errors.append(f"{sid}: release requires a named approved still review")
            if shot.get("clip",{}).get("status") != "APPROVED" or shot.get("review",{}).get("status") != "APPROVED" or not shot.get("review",{}).get("reviewer"):
                errors.append(f"{sid}: release requires a named approved clip review")
    return errors

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--write",action="store_true",help="create missing manifests without overwriting existing reviews")
    ap.add_argument("--check",action="store_true",help="validate structure while preserving human review metadata")
    ap.add_argument("--reset",action="store_true",help="destructively reset existing manifests to PLANNED; requires --write")
    args=ap.parse_args()
    if args.reset and not args.write:
        ap.error("--reset requires --write")
    built=build()
    hero=read(HERO)
    failures=[]
    for episode_id,path in OUT.items():
        expected=built[episode_id]
        if args.write and (not path.exists() or args.reset):
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_text(json.dumps(expected,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        elif args.write and path.exists() and not args.reset:
            print(f"{path.relative_to(ROOT)} already exists; preserving all review metadata (use --reset only for a deliberate destructive reset)")
        if not path.is_file():
            failures.append(f"{path.relative_to(ROOT)} is missing; run with --write")
            continue
        current=read(path)
        failures.extend(f"{episode_id}: {e}" for e in validate(current,hero))
        failures.extend(f"{episode_id}: {e}" for e in structural_errors(current,expected))
        print(f"{episode_id}: {len(current.get('shots',[]))} shots; {current.get('release_status')}")
    if failures:
        print("SHOT MANIFEST CHECK: FAIL")
        print("\n".join("- "+e for e in failures),file=sys.stderr)
        return 1
    print("SHOT MANIFEST CHECK: PASS (preproduction only; no footage is implied)")
    return 0

if __name__=="__main__":
    raise SystemExit(main())
