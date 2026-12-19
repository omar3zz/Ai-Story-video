#!/usr/bin/env python3
"""Static contract tests for the Egyptian voice audition-to-production handoff."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "cairo_tts_audition.py"
ASSEMBLER = ROOT / "scripts" / "generate_voice.py"
PREFLIGHT = ROOT / "scripts" / "creative_preflight.py"
NOTEBOOK = ROOT / "colab" / "egyptian_voice_lab.ipynb"
EPISODE = ROOT / "episodes" / "episode-001.json"
MAIN_EPISODE = ROOT / "episodes" / "episode-001-main.json"
SCREENPLAY = ROOT / "episodes" / "episode-001-full-screenplay.md"
PRODUCTION_REL = "production/voice/episode-001"


def main():
    script = SCRIPT.read_text(encoding="utf-8")
    assembler = ASSEMBLER.read_text(encoding="utf-8")
    preflight = PREFLIGHT.read_text(encoding="utf-8")
    notebook = json.loads(NOTEBOOK.read_text(encoding="utf-8"))
    notebook_text = "\\n".join(
        "".join(cell.get("source", [])) for cell in notebook.get("cells", [])
    )
    episode = json.loads(EPISODE.read_text(encoding="utf-8"))
    main_episode = json.loads(MAIN_EPISODE.read_text(encoding="utf-8"))
    screenplay = SCREENPLAY.read_text(encoding="utf-8")

    assert f'default="{PRODUCTION_REL}"' in script, "Cairo audition default output must be production voice folder"
    assert 'VOICE_ROOT = ROOT / "production" / "voice" / "episode-001"' in assembler
    assert 'VOICE_ROOT = ROOT / "production" / "voice" / "episode-001"' in preflight
    assert PRODUCTION_REL in notebook_text, "Colab must inspect and export production voice folder"
    assert 'files.download("/content/egyptian-voice-audition.zip")' in notebook_text
    assert '"NEEDS_REVIEW"' in script, "Audition output must never self-approve"
    assert 'review.get("status") != "APPROVED"' in preflight
    assert 'review.get("status") != "APPROVED"' in assembler
    assert len(episode.get("beats", [])) == 8, "Short teaser must keep eight story beats"
    assert episode["format"]["fps"] == 30, "Teaser target frame rate must be 30fps"
    assert "30fps" in episode["qa_gates"]["technical"], "Technical QA gate must match 30fps format"
    assert all(str(beat.get("narration", "")).strip() for beat in episode["beats"])
    assert "النسخة الكاملة" in screenplay and "03:55" in screenplay
    assert "نسخة تشويقية" in screenplay, "Full episode screenplay must remain distinct from 30-second teaser"

    scenes = main_episode["scenes"]
    assert len(scenes) == 7, "Main episode must contain seven screenplay scenes"
    assert sum(scene["duration_seconds"] for scene in scenes) == main_episode["runtime_seconds"] == 235
    assert main_episode["fps"] == 30 and (main_episode["width"], main_episode["height"]) == (1920, 1080)
    assert len({scene["file"] for scene in scenes}) == len(scenes), "Main episode scene files must be unique"
    assert all(scene.get("arabic_caption") and scene.get("english_caption") for scene in scenes)
    assert main_episode["release_gate"]["require_approved_character"]
    assert main_episode["release_gate"]["require_all_scene_footage"]
    assert main_episode["release_gate"]["require_approved_voice"]
    print("VOICE PIPELINE + SHORT + MAIN EPISODE CONTRACT: PASS")


if __name__ == "__main__":
    main()
