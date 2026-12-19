#!/usr/bin/env python3
"""Static contract tests for the Egyptian voice audition-to-production handoff."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "cairo_tts_audition.py"
ASSEMBLER = ROOT / "scripts" / "generate_voice.py"
PREFLIGHT = ROOT / "scripts" / "creative_preflight.py"
NOTEBOOK = ROOT / "colab" / "egyptian_voice_lab.ipynb"
PRODUCTION_REL = "production/voice/episode-001"


def main():
    script = SCRIPT.read_text(encoding="utf-8")
    assembler = ASSEMBLER.read_text(encoding="utf-8")
    preflight = PREFLIGHT.read_text(encoding="utf-8")
    notebook = json.loads(NOTEBOOK.read_text(encoding="utf-8"))
    notebook_text = "\n".join(
        "".join(cell.get("source", [])) for cell in notebook.get("cells", [])
    )

    assert f'default="{PRODUCTION_REL}"' in script, "Cairo audition default output must be production voice folder"
    assert 'VOICE_ROOT = ROOT / "production" / "voice" / "episode-001"' in assembler
    assert 'VOICE_ROOT = ROOT / "production" / "voice" / "episode-001"' in preflight
    assert PRODUCTION_REL in notebook_text, "Colab must inspect and export production voice folder"
    assert 'files.download("/content/egyptian-voice-audition.zip")' in notebook_text
    assert '"NEEDS_REVIEW"' in script, "Audition output must never self-approve"
    assert 'review.get("status") != "APPROVED"' in preflight
    assert 'review.get("status") != "APPROVED"' in assembler
    print("VOICE PIPELINE CONTRACT: PASS")


if __name__ == "__main__":
    main()
