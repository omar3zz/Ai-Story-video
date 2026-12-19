#!/usr/bin/env python3
"""Regression tests for dialogue subtitle timing and safe fallback behavior."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_episode_subtitles as subtitles


class SubtitleTimingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.episode = json.loads((ROOT / "episodes/episode-001-main.json").read_text(encoding="utf-8"))
        cls.spec = json.loads((ROOT / "episodes/episode-001-main-voice-script.json").read_text(encoding="utf-8"))
        subtitles.VOICE_SPEC = ROOT / "episodes/episode-001-main-voice-script.json"

    def manifest(self):
        scenes = []
        for scene in self.spec["scenes"]:
            lines = []
            cursor = 0.2
            for source in scene["lines"]:
                duration = min(2.0, max(0.6, len(source["text"]) / 18))
                lines.append({**source, "start_seconds": cursor, "end_seconds": cursor + duration})
                cursor += duration + 0.1
            scenes.append({"id": scene["id"], "lines": lines})
        return {"scenes": scenes}

    def test_valid_timed_manifest_builds_all_dialogue_cues(self):
        cues = subtitles.dialogue_cues(self.episode["scenes"], self.manifest())
        self.assertEqual(sum(len(s["lines"]) for s in self.spec["scenes"]), len(cues))
        self.assertEqual(cues[0]["scene_id"], "scene-01")
        self.assertEqual(cues[-1]["scene_id"], "scene-07")

    def test_completely_untimed_audition_uses_summary_fallback(self):
        manifest = self.manifest()
        for scene in manifest["scenes"]:
            for line in scene["lines"]:
                line.pop("start_seconds")
                line.pop("end_seconds")
        self.assertIsNone(subtitles.dialogue_cues(self.episode["scenes"], manifest))

    def test_partial_timing_is_rejected_not_silently_downgraded(self):
        manifest = self.manifest()
        manifest["scenes"][0]["lines"][0].pop("end_seconds")
        with self.assertRaises(SystemExit):
            subtitles.dialogue_cues(self.episode["scenes"], manifest)

    def test_nan_timing_is_rejected(self):
        manifest = self.manifest()
        manifest["scenes"][0]["lines"][0]["start_seconds"] = float("nan")
        with self.assertRaises(SystemExit):
            subtitles.dialogue_cues(self.episode["scenes"], manifest)

    def test_overlapping_lines_are_rejected(self):
        manifest = self.manifest()
        manifest["scenes"][0]["lines"][1]["start_seconds"] = 0.3
        with self.assertRaises(SystemExit):
            subtitles.dialogue_cues(self.episode["scenes"], manifest)

    def test_stale_script_text_is_rejected(self):
        manifest = self.manifest()
        manifest["scenes"][0]["lines"][0]["text"] = "نص قديم"
        with self.assertRaises(SystemExit):
            subtitles.dialogue_cues(self.episode["scenes"], manifest)

    def test_duplicate_scene_ids_are_rejected(self):
        manifest = self.manifest()
        manifest["scenes"].append(manifest["scenes"][0])
        with self.assertRaises(SystemExit):
            subtitles.dialogue_cues(self.episode["scenes"], manifest)


if __name__ == "__main__":
    unittest.main(verbosity=2)
