#!/usr/bin/env python3
"""Static contract tests for voice audition and episode release handoffs."""
import copy
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EDGE_SCRIPT = ROOT / "scripts" / "edge_egyptian_audition.py"
ASSEMBLER = ROOT / "scripts" / "generate_voice.py"
PREFLIGHT = ROOT / "scripts" / "creative_preflight.py"
NOTEBOOK = ROOT / "colab" / "egyptian_voice_lab.ipynb"
EPISODE = ROOT / "episodes" / "episode-001.json"
MAIN_EPISODE = ROOT / "episodes" / "episode-001-main.json"
SCREENPLAY = ROOT / "episodes" / "episode-001-full-screenplay.md"
PRODUCTION_REL = "production/voice/episode-001"

def main():
    script = EDGE_SCRIPT.read_text(encoding="utf-8")
    assembler = ASSEMBLER.read_text(encoding="utf-8")
    preflight = PREFLIGHT.read_text(encoding="utf-8")
    notebook = json.loads(NOTEBOOK.read_text(encoding="utf-8"))
    notebook_text = "\\n".join("".join(cell.get("source", [])) for cell in notebook.get("cells", []))
    episode = json.loads(EPISODE.read_text(encoding="utf-8"))
    main_episode = json.loads(MAIN_EPISODE.read_text(encoding="utf-8"))
    screenplay = SCREENPLAY.read_text(encoding="utf-8")

    assert "ar-EG-ShakirNeural" in script
    assert "NEEDS_REVIEW" in script
    assert PRODUCTION_REL in notebook_text
    assert "edge-tts" in notebook_text
    assert "notebook_login" not in notebook_text and "HF_TOKEN" not in notebook_text
    assert "cairo_tts_audition.py" not in notebook_text
    assert "voice_review.json" in script
    assert "commercial_use_cleared" in script
    assert "Commercial-use rights" in assembler
    assert "commercial-use rights" in preflight
    assert "Shakir" in assembler and "Shakir" in preflight
    assert '"APPROVED_FOR_PROJECT_USE"' in preflight and '"APPROVED"' in preflight
    assert '"APPROVED"' in assembler and "commercial_use_cleared" in assembler
    assert len(episode.get("beats", [])) == 8
    assert episode["format"]["fps"] == 30
    assert "30fps" in episode["qa_gates"]["technical"]
    assert all(str(beat.get("narration", "")).strip() for beat in episode["beats"])
    assert "النسخة الكاملة" in screenplay and "03:55" in screenplay
    assert "نسخة تشويقية" in screenplay
    scenes = main_episode["scenes"]
    assert len(scenes) == 7
    assert sum(scene["duration_seconds"] for scene in scenes) == main_episode["runtime_seconds"] == 235
    assert main_episode["fps"] == 30 and (main_episode["width"], main_episode["height"]) == (1920, 1080)
    assert len({scene["file"] for scene in scenes}) == len(scenes)
    assert all(scene.get("arabic_caption") and scene.get("english_caption") for scene in scenes)
    assert main_episode["release_gate"]["require_approved_character"]
    assert main_episode["release_gate"]["require_all_scene_footage"]
    assert main_episode["release_gate"]["require_approved_voice"]
    main_assembler = (ROOT / "scripts" / "assemble_main_voice.py").read_text(encoding="utf-8")
    assert "gap_seconds=max(0.0,slot_duration-duration)" in main_assembler
    assert "Main narration mix duration" in main_assembler
    assert '"-t","0.35"' not in main_assembler
    soundscape = (ROOT / "scripts" / "build_main_soundscape.py").read_text(encoding="utf-8")
    assert "SCENE_TONES" in soundscape and "final-mix.mp3" in soundscape
    assert "seed=index*1729" in soundscape
    assert "--ambience-only" in soundscape
    assert "Final sound design mix is" in soundscape or "FINAL SOUND DESIGN MIX READY" in soundscape
    assert main_episode["audio_file"] == "episode-001-main/final-mix.mp3"
    main_preflight = (ROOT / "scripts" / "main_episode_preflight.py").read_text(encoding="utf-8")
    assert 'episode-001-main' in main_preflight and 'voice_review.json' in main_preflight
    assert "main episode shot manifest is not APPROVED" in main_preflight
    assert 'POLICY=ROOT/"production"/"FREE_ONLY_PROVIDER_POLICY.json"' in main_preflight
    assert "user-delegated criteria-based approval is not enabled" in main_preflight
    assert "delegated approval requires real assets and recorded evidence" in main_preflight
    assert "delegated approval must prohibit paid tools and credits" in main_preflight
    assert "commercial-use rights are not evidenced" in main_preflight
    assert "still image has not passed named human review" in main_preflight
    assert "canonical Explorer asset SHA-256 does not match" in main_preflight
    assert "shot is not bound to the exact approved canonical Explorer asset SHA-256" in main_preflight
    media_validator = (ROOT / "production" / "validate_episode.py").read_text(encoding="utf-8")
    assert "1920,1080,30" in media_validator
    assert "main episode requires seven screenplay scenes" in media_validator
    main_audition = (ROOT / "scripts" / "main_episode_voice_audition.py").read_text(encoding="utf-8")
    voice_spec = json.loads((ROOT / "episodes" / "episode-001-main-voice-script.json").read_text(encoding="utf-8"))
    assert len(voice_spec["scenes"]) == 7
    assert all(scene["lines"] for scene in voice_spec["scenes"])
    assert all(line.get("english_text") for scene in voice_spec["scenes"] for line in scene["lines"])
    assert "NEEDS_REVIEW" in main_audition and "commercial_use_cleared" in main_audition
    tiny_voca_audition = (ROOT / "scripts" / "tiny_voca_main_episode_audition.py").read_text(encoding="utf-8")
    assert '"english_text":line["english_text"]' in tiny_voca_audition
    assert '"start_seconds":round(line_cursor,3)' in tiny_voca_audition
    assert '"sha256":hashlib.sha256(normalized.read_bytes()).hexdigest()' in tiny_voca_audition
    assert '"approved_takes":{}' in tiny_voca_audition
    assert "ar-EG-ShakirNeural" in main_audition
    main_notebook = json.loads((ROOT / "colab" / "main_episode_egyptian_voice_lab.ipynb").read_text(encoding="utf-8"))
    main_notebook_text = "\\n".join("".join(cell.get("source", [])) for cell in main_notebook.get("cells", []))
    assert "main_episode_voice_audition.py" in main_notebook_text
    assert "Hugging Face" in main_notebook_text
    main_voice = (ROOT / "scripts" / "assemble_main_voice.py").read_text(encoding="utf-8")
    assert 'episode-001-main' in main_voice
    assert "commercial_use_cleared" in main_voice and 'review.get("status")!="APPROVED"' in main_voice
    assert "approved_takes=review.get(\"approved_takes\",{})" in main_voice
    assert "exact WAV SHA-256 has not been approved by the reviewer" in main_voice
    assert 'review.get("reviewed_at","")' in main_voice
    assert 'scene["id"]+".wav"' in main_voice
    main_workflow = (ROOT.parent / ".github" / "workflows" / "main-episode.yml").read_text(encoding="utf-8")
    assert "build_main_soundscape.py --ambience-only" in main_workflow
    assert "existing review approvals are preserved" in main_workflow
    assert "approved_takes" in main_workflow or "voice_review.json" in main_workflow
    assert "BeyondTheFrameMain" not in main_workflow or "render:episode1:main" in main_workflow
    assert "render:episode1:main" in main_workflow
    subtitle_builder = (ROOT / "scripts" / "build_episode_subtitles.py").read_text(encoding="utf-8")
    assert 'scene["arabic_caption"]' in subtitle_builder and 'scene["english_caption"]' in subtitle_builder
    assert "def dialogue_cues(" in subtitle_builder and "voice_manifest_used" in subtitle_builder
    assert 'line["english_text"]' in subtitle_builder and "old_hashes!=new_hashes" in subtitle_builder
    assert "math.isfinite(start)" in subtitle_builder and "partially populated" in subtitle_builder
    assert 'f"subtitles.{lang}.srt"' in subtitle_builder
    assert "NEEDS_REVIEW" in subtitle_builder and "sha256" in subtitle_builder
    main_preflight = (ROOT / "scripts" / "main_episode_preflight.py").read_text(encoding="utf-8")
    assert 'subtitle_review.get("status")!="APPROVED"' in main_preflight
    assert "subtitle review does not approve this exact SRT version" in main_preflight
    assert "Remotion subtitle cue JSON SHA-256 does not match its manifest" in main_preflight
    assert "build_episode_subtitles.py" in main_workflow
    main_composition = (ROOT / "src" / "BeyondTheFrameMain.tsx").read_text(encoding="utf-8")
    assert "SubtitleLayer" in main_composition and "episode-001-main-subtitles.json" in main_composition
    assert "No placeholder footage is staged or rendered" in main_workflow
    assert "green workflow means the gate evaluation completed" in main_workflow
    assert "not a render" in main_workflow
    builder = (ROOT / "scripts" / "build_shot_manifests.py").read_text(encoding="utf-8")
    assert "STILL_REVIEWED" in builder and "CLIP_REVIEWED" in builder
    assert "missing_checks_fail_closed" in builder
    assert "max_generation_attempts" in builder
    assert "hero_approved = (" in builder
    assert "canonical_file_valid" in builder
    assert "hashlib.sha256(canonical_path.read_bytes()).hexdigest() == canonical_sha256" in builder
    assert '"APPROVED_FOR_EPISODE_USE" if hero_approved else "CANDIDATE_NOT_APPROVED"' in builder
    assert "def structural_errors(current, expected):" in builder
    assert "preserving all review metadata" in builder
    assert 'ap.add_argument("--reset"' in builder
    assert "manifest.get(\"release_status\") != \"BLOCKED\"" not in builder
    assert 'release == "APPROVED"' in builder
    builder_spec = importlib.util.spec_from_file_location("shot_manifest_builder", ROOT / "scripts" / "build_shot_manifests.py")
    shot_builder = importlib.util.module_from_spec(builder_spec)
    builder_spec.loader.exec_module(shot_builder)
    expected_main = shot_builder.build()["episode-001-main"]
    actual_main = json.loads((ROOT / "production" / "shots" / "episode-001-main.json").read_text(encoding="utf-8"))
    hero_manifest = json.loads((ROOT / "production" / "HERO_ASSET_MANIFEST.json").read_text(encoding="utf-8"))
    assert shot_builder.structural_errors(actual_main, expected_main) == []
    reviewed_main = copy.deepcopy(actual_main)
    for shot in reviewed_main["shots"]:
        shot["production_status"] = "APPROVED"
        shot["still"].update({"status":"APPROVED","decision":"APPROVED","reviewer":"QA reviewer"})
        shot["clip"]["status"] = "APPROVED"
        shot["review"].update({"status":"APPROVED","reviewer":"QA reviewer"})
    assert shot_builder.structural_errors(reviewed_main, expected_main) == []
    assert shot_builder.validate(reviewed_main, hero_manifest) == []
    reviewed_main["release_status"] = "APPROVED"
    assert any("canonical character is unapproved" in error for error in shot_builder.validate(reviewed_main, hero_manifest))
    print("VOICE PIPELINE + SHORT + MAIN EPISODE + STILL-FIRST SHOT CONTRACT: PASS")

if __name__ == "__main__":
    main()
