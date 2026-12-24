#!/usr/bin/env python3
"""Validate the English narration source files without loading the TTS model."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "audio" / "scripts"
EPISODES = (
    "chronos-zero",
    "harmonie-pendules",
    "anatomie-chiffrement",
    "solstice-pierre",
)
FPS = 60
DURATION_FRAMES = 900


def validate_episode(episode: str) -> list[str]:
    path = SCRIPTS / f"{episode}.json"
    errors: list[str] = []
    if not path.is_file():
        return [f"{path.relative_to(ROOT)}: missing narration script"]

    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"{path.relative_to(ROOT)}: invalid JSON ({exc})"]

    if data.get("language") != "en":
        errors.append("language must be 'en'")
    if not isinstance(data.get("title"), str) or not data["title"].strip():
        errors.append("title must be a non-empty string")
    if not isinstance(data.get("voice"), str) or not data["voice"].strip():
        errors.append("voice must be a non-empty Pocket TTS voice name")
    if data.get("sample_rate") != 24000:
        errors.append("sample_rate must match the Pocket TTS 24 kHz output (24000)")

    segments = data.get("segments")
    if not isinstance(segments, list) or not segments:
        errors.append("segments must be a non-empty array")
    else:
        seen_ids: set[str] = set()
        previous_frame = -1
        for index, segment in enumerate(segments):
            label = f"segments[{index}]"
            if not isinstance(segment, dict):
                errors.append(f"{label} must be an object")
                continue
            segment_id = segment.get("id")
            if not isinstance(segment_id, str) or not segment_id.strip():
                errors.append(f"{label}.id must be a non-empty string")
            elif segment_id in seen_ids:
                errors.append(f"duplicate segment id: {segment_id}")
            else:
                seen_ids.add(segment_id)

            text = segment.get("text")
            if not isinstance(text, str) or not text.strip():
                errors.append(f"{label}.text must be a non-empty string")

            frame = segment.get("start_frame")
            if not isinstance(frame, int) or isinstance(frame, bool):
                errors.append(f"{label}.start_frame must be an integer")
            elif not 0 <= frame < DURATION_FRAMES:
                errors.append(f"{label}.start_frame must be within 0..{DURATION_FRAMES - 1}")
            elif frame < previous_frame:
                errors.append("segments must be ordered by ascending start_frame")
            else:
                previous_frame = frame

    return [f"{path.relative_to(ROOT)}: {error}" for error in errors]


def main() -> int:
    errors = [error for episode in EPISODES for error in validate_episode(episode)]
    if errors:
        print("Narration validation failed:", file=sys.stderr)
        for error in errors:
            print(f" - {error}", file=sys.stderr)
        return 1
    print(f"Validated {len(EPISODES)} English narration scripts (60 fps, 15 seconds).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
