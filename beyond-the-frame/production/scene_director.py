#!/usr/bin/env python3
"""Rule-based BTF scene director: proposes techniques; never approves or renders assets."""
from __future__ import annotations
import argparse, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIBRARY = ROOT / "production" / "SCENE_TECHNIQUE_LIBRARY.json"
MAIN = ROOT / "production" / "shots" / "episode-001-main.json"
SHORT = ROOT / "production" / "shots" / "episode-001-short.json"
EPISODE = ROOT / "episodes" / "episode-001-main.json"
PROMPTS = ROOT / "production" / "prompts.json"
OUT = ROOT / "production" / "SCENE_DIRECTOR_PLAN.generated.json"

def read(path):
    return json.loads(path.read_text(encoding="utf-8"))

def norm(value):
    return re.sub(r"\s+", " ", str(value or "")).lower()

def select(scene, techniques):
    source = norm(" ".join(str(scene.get(k, "")) for k in ("title","source_direction","prompt","shot","camera","visual_direction","narration","purpose")))
    chosen = []
    for name, spec in techniques.items():
        hits = [term for term in spec.get("when", []) if norm(term) in source]
        if hits:
            chosen.append({"technique": name, "matched_cues": hits[:5], "blender_methods": spec["blender"], "fallback": spec["fallback"], "cost_profile": spec["cost"]})
    # Baseline look development applies to every shot.
    for name in ("pbr_materials","color_grade"):
        if not any(x["technique"] == name for x in chosen):
            spec = techniques[name]
            chosen.append({"technique":name,"matched_cues":["global cinematic baseline"],"blender_methods":spec["blender"],"fallback":spec["fallback"],"cost_profile":spec["cost"]})
    return chosen

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="validate inputs and director coverage without writing assets")
    ap.add_argument("--write", action="store_true", help="write a proposed plan only; does not render or approve")
    args = ap.parse_args()
    lib, main_manifest, short_manifest, episode = map(read, (LIBRARY, MAIN, SHORT, EPISODE))
    if lib.get("policy","").find("never imply") < 0:
        raise SystemExit("Director library policy missing fail-closed wording")
    techniques = lib["techniques"]
    outputs = []
    for label, manifest in (("main",main_manifest),("teaser",short_manifest)):
        shots = manifest.get("shots", [])
        if not shots:
            raise SystemExit(f"{label}: no shots found")
        for shot in shots:
            plan = select(shot, techniques)
            if not plan:
                raise SystemExit(f"{label}/{shot.get('id')}: no technique selected")
            outputs.append({"sequence":label,"shot_id":shot.get("id"),"duration_seconds":shot.get("duration_seconds"),"creative_intent":shot.get("source_direction",""),"selected_techniques":plan,"camera_direction":"derive from source shot direction; preserve motivated movement","sound_direction":"derive from screenplay beat; do not synthesize missing audio claims","approval_state":"NOT_EVALUATED","render_state":"NOT_RENDERED"})
    warnings = []
    if len(main_manifest.get("shots",[])) != len(episode.get("scenes",[])):
        raise SystemExit("main shot manifest does not match episode scene count")
    if PROMPTS.is_file():
        prompt_data = read(PROMPTS)
        if norm(prompt_data.get("episode_title")) != norm(episode.get("title_en")):
            warnings.append({"severity":"story_continuity","issue":"production/prompts.json episode_title differs from episode-001-main.json title_en","observed_prompt_title":prompt_data.get("episode_title"),"observed_episode_title":episode.get("title_en"),"action":"director must not rewrite story automatically; reconcile the prompt pack with the approved screenplay before generation"})
    report = {"schema_version":"1.0.0","engine":"BTF Rule-Based Scene Director","note":"This is a proposed shot plan, not proof of rendered effects, visual review, rights clearance or approval.","character_id":main_manifest.get("character_id"),"scene_count":{"main":len(main_manifest["shots"]),"teaser":len(short_manifest["shots"])},"source_consistency_warnings":warnings,"global_invariants":lib["global_invariants"],"shots":outputs}
    if args.write:
        OUT.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        print(f"DIRECTOR_PLAN_WRITTEN path={OUT.relative_to(ROOT)} shots={len(outputs)} warnings={len(warnings)}")
    else:
        print(f"DIRECTOR_CHECK_OK main={len(main_manifest['shots'])} teaser={len(short_manifest['shots'])} mapped={len(outputs)} warnings={len(warnings)}")
        for warning in warnings:
            print("WARNING:",warning["issue"])
    return 0

if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, json.JSONDecodeError, KeyError, TypeError) as exc:
        print(f"DIRECTOR_ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
