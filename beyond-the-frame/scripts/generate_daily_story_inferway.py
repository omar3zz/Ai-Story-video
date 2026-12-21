#!/usr/bin/env python3
"""Generate a 30-second Beyond the Frame story using Inferway, with a safe local fallback.

No credential is stored in this file. The workflow supplies INFERWAY_API_KEY via
GitHub Actions secrets. If the key is absent, the API is unavailable, or the free
quota is exhausted, the existing approved story JSON is retained for the render.
"""
from __future__ import annotations
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EPISODE_PATH = ROOT / "episodes" / "episode-001.json"
STATE_PATH = ROOT / "episodes" / "daily-story-state.json"
REPORT_PATH = ROOT / "out" / "story-generation-report.json"
API_URL = "https://api.inferway.ai/v1/chat/completions"
MODEL = "qwen/qwen4-35b-a3b-uncensored"


def extract_json(text: str) -> dict:
    text = text.strip()
    text = re.sub(r"^\x60{3}(?:json)?\s*|\s*\x60{3}$", "", text, flags=re.I)
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end <= start:
        raise ValueError("Model response did not contain a JSON object")
    return json.loads(text[start:end + 1])


def validate_episode(data: dict) -> None:
    required = {"series", "episode", "title", "format", "creative_status", "beats", "continuity_bible", "qa_gates"}
    missing = required - data.keys()
    if missing:
        raise ValueError(f"Missing required episode fields: {sorted(missing)}")
    if data["format"].get("target_duration_seconds") != 30:
        raise ValueError("Generated story must target exactly 30 seconds")
    if data["format"].get("aspect_ratio") != "9:16":
        raise ValueError("Generated story must be vertical 9:16")
    beats = data["beats"]
    if len(beats) != 8:
        raise ValueError("Generated story must contain exactly 8 beats")
    cursor = 0.0
    for i, beat in enumerate(beats, 1):
        for key in ("id", "time", "purpose", "narration", "shot", "camera", "sound", "narration_en"):
            if key not in beat:
                raise ValueError(f"Beat {i} missing {key}")
        start, end = beat["time"]
        if abs(float(start) - cursor) > 0.01 or float(end) <= float(start):
            raise ValueError(f"Beat {i} timing is not contiguous")
        if not beat["narration"].strip() or not beat["narration_en"].strip():
            raise ValueError(f"Beat {i} has empty narration")
        cursor = float(end)
    if abs(cursor - 30.0) > 0.01:
        raise ValueError(f"Beat timeline ends at {cursor}, not 30 seconds")
    data["creative_status"] = "STORY_DRAFT_NOT_APPROVED"
    data["story_approval"] = {
        "approved": False,
        "reviewer": "Automated story preflight",
        "note": "AI-generated draft. Story, voice, visual continuity and release gates remain independent."
    }


def main() -> int:
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    base_episode = json.loads(EPISODE_PATH.read_text(encoding="utf-8"))
    original = json.loads(STATE_PATH.read_text(encoding="utf-8")) if STATE_PATH.exists() else base_episode
    api_key = os.environ.get("INFERWAY_API_KEY", "").strip()
    if not api_key:
        report = {"provider": "existing-story-fallback", "model": None, "status": "FALLBACK_NO_API_KEY", "reason": "INFERWAY_API_KEY secret is not configured"}
        EPISODE_PATH.write_text(json.dumps(original, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        REPORT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(report))
        return 0

    system = """You are the Egyptian-Arabic showrunner for Beyond the Frame, a serialized cinematic mystery / mystic science-fiction YouTube series.
Return ONLY one valid JSON object. No Markdown, no commentary.
Create the next self-contained 30-second episode beat for the ongoing series. Continue the existing continuity; do not resolve the season mystery prematurely.
Keep the same hero identity BTF-EXPLORER-2069 (The Explorer), same brass compass, charcoal/umber travel jacket, dark utility trousers, backpack, boots and left-wrist watch. Do not redesign him.
The narration must be natural conversational Egyptian Arabic, concise enough to speak in 30 seconds. English narration must be an accurate translation, not literal awkward phrasing.
Exactly 8 beats with contiguous times [0,3],[3,7],[7,11],[11,15],[15,20],[20,24],[24,28],[28,30].
Each beat must move the story forward. Strong hook in beat 1, escalation, a meaningful reveal, and a cliffhanger/question in beat 8. Avoid generic outro and filler.
Output fields: series, series_en, episode (integer), title, format (aspect_ratio 9:16,width 1080,height 1920,fps 30,target_duration_seconds 30), genre, language, creative_status, logline, dramatic_question, story_value, continuity_bible (traveler, compass, palette, visual_rules), beats (each id,time,purpose,narration,shot,camera,sound,narration_en), edit_rules, qa_gates.
Do not claim visual assets or voice are approved. creative_status must be STORY_DRAFT_NOT_APPROVED."""
    user = {
        "instruction": "Create the next episode after the current one. Keep story continuity and do not repeat the existing plot.",
        "current_episode": original,
        "next_episode_number": int(original.get("episode", 1)) + 1
    }
    payload = json.dumps({
        "model": MODEL,
        "stream": False,
        "temperature": 0.25,
        "response_format": {"type": "json_object"},
        "max_tokens": 5000,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": json.dumps(user, ensure_ascii=False)}
        ]
    }).encode("utf-8")
    req = urllib.request.Request(API_URL, data=payload, headers={
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "Accept": "application/json"
    }, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=180) as response:
            body = json.loads(response.read().decode("utf-8"))
        if body.get("error"):
            raise RuntimeError(body["error"].get("message", "Inferway returned an API error"))
        message = body["choices"][0]["message"]
        content = message.get("content") or ""
        if isinstance(content, list):
            content = "".join(part.get("text", "") for part in content if isinstance(part, dict))
        if not isinstance(content, str) or not content.strip():
            raise ValueError("Inferway returned empty/non-text content")
        expected_number = int(original.get("episode", 1)) + 1
        try:
            episode = extract_json(content)
            validate_episode(episode)
            if int(episode.get("episode", 0)) != expected_number:
                raise ValueError(f"Model returned episode {episode.get('episode')}; expected {expected_number}")
        except Exception as first_error:
            # One free retry repairs malformed JSON/schema; never switch to a paid provider.
            repair_system = """You are a strict JSON repair and story-continuity editor. Return ONLY one valid JSON object, with no Markdown or commentary. Repair the supplied draft so it is syntactically valid JSON and satisfies the exact schema and timing requirements. Preserve the story's creative intent, Egyptian Arabic narration, and continuity. Required fields: series, series_en, episode, title, format, creative_status, logline, dramatic_question, story_value, continuity_bible, beats, edit_rules, qa_gates. Set episode to the requested integer, format target_duration_seconds=30 and aspect_ratio=9:16, exactly 8 beats with times [0,3],[3,7],[7,11],[11,15],[15,20],[20,24],[24,28],[28,30]. Every beat needs id,time,purpose,narration,shot,camera,sound,narration_en. Do not add trailing commas or unescaped quotation marks."""
            repair_user = {
                "expected_episode_number": expected_number,
                "current_continuity": original,
                "invalid_draft_to_repair": content,
                "first_validation_error": f"{type(first_error).__name__}: {str(first_error)[:300]}"
            }
            repair_payload = json.dumps({
                "model": MODEL,
                "stream": False,
                "temperature": 0.0,
                "response_format": {"type": "json_object"},
                "max_tokens": 6000,
                "messages": [
                    {"role": "system", "content": repair_system},
                    {"role": "user", "content": json.dumps(repair_user, ensure_ascii=False)}
                ]
            }).encode("utf-8")
            repair_req = urllib.request.Request(API_URL, data=repair_payload, headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "Accept": "application/json"
            }, method="POST")
            with urllib.request.urlopen(repair_req, timeout=180) as repair_response:
                repair_body = json.loads(repair_response.read().decode("utf-8"))
            if repair_body.get("error"):
                raise RuntimeError(repair_body["error"].get("message", "Inferway JSON-repair retry failed"))
            repair_message = repair_body["choices"][0]["message"]
            repair_content = repair_message.get("content") or ""
            if isinstance(repair_content, list):
                repair_content = "".join(part.get("text", "") for part in repair_content if isinstance(part, dict))
            if not isinstance(repair_content, str) or not repair_content.strip():
                raise ValueError("Inferway JSON-repair retry returned empty content")
            episode = extract_json(repair_content)
            validate_episode(episode)
            if int(episode.get("episode", 0)) != expected_number:
                raise ValueError(f"Repair returned episode {episode.get('episode')}; expected {expected_number}")
            body["usage"] = {
                "initial": body.get("usage", {}),
                "repair_retry": repair_body.get("usage", {})
            }
        # Keep the series identity and the stable production bible from the canonical episode.
        episode["series"] = original["series"]
        episode["series_en"] = original.get("series_en", "Beyond the Frame")
        episode["continuity_bible"] = original["continuity_bible"]
        serialized = json.dumps(episode, ensure_ascii=False, indent=2) + "\n"
        EPISODE_PATH.write_text(serialized, encoding="utf-8")
        STATE_PATH.write_text(serialized, encoding="utf-8")
        usage = body.get("usage", {})
        report = {
            "provider": "Inferway",
            "model": MODEL,
            "status": "GENERATED_DRAFT",
            "episode": episode["episode"],
            "usage": usage,
            "approval": "NOT_APPROVED_AUTOMATICALLY",
            "quota_policy": "Respect provider 429 and Retry-After; no paid fallback."
        }
    except Exception as exc:
        report = {
            "provider": "existing-story-fallback",
            "model": MODEL,
            "status": "FALLBACK_EXISTING_STORY",
            "reason": f"{type(exc).__name__}: {str(exc)[:500]}",
            "approval": "EXISTING_STORY_ONLY"
        }
        EPISODE_PATH.write_text(json.dumps(original, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"Inferway unavailable; retaining last valid story: {exc}", file=sys.stderr)
    REPORT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
