#!/usr/bin/env python3
"""Validate English narration content and conservative cue-slot word budgets."""
from __future__ import annotations

import json
import math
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
MAX_WORDS_PER_SECOND = 1.4
SAFETY_MARGIN_SECONDS = 0.75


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
        errors.append("sample_rate must match Pocket TTS 24 kHz output (24000)")

    segments = data.get("segments")
    if not isinstance(segments, list) or not segments:
        errors.append("segments must be a non-empty array")
        return [f"{path.relative_to(ROOT)}: {error}" for error in errors]

    seen_ids: set[str] = set()
    previous_frame = -1
    valid_segments: list[dict] = []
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
            continue
        if not 0 <= frame < DURATION_FRAMES:
            errors.append(f"{label}.start_frame must be within 0..{DURATION_FRAMES - 1}")
            continue
        if frame < previous_frame:
            errors.append("segments must be ordered by ascending start_frame")
        previous_frame = frame
        valid_segments.append(segment)

    for index, segment in enumerate(valid_segments):
        text = segment.get("text")
        frame = segment.get("start_frame")
        if not isinstance(text, str) or not isinstance(frame, int) or isinstance(frame, bool):
            continue
        next_frame = (
            valid_segments[index + 1]["start_frame"]
            if index + 1 < len(valid_segments)
            else DURATION_FRAMES
        )
        slot_seconds = (next_frame - frame) / FPS
        safe_seconds = max(0.0, slot_seconds - SAFETY_MARGIN_SECONDS)
        max_words = math.floor(safe_seconds * MAX_WORDS_PER_SECOND)
        word_count = len(text.split())
        if word_count > max_words:
            errors.append(
                f"{segment.get('id', f'segments[{index}]')}: {word_count} words for "
                f"a {slot_seconds:.2f}s slot; conservative limit is {max_words} "
                f"words ({MAX_WORDS_PER_SECOND:.1f} words/s with "
                f"{SAFETY_MARGIN_SECONDS:.1f}s reserve)"
            )

    return [f"{path.relative_to(ROOT)}: {error}" for error in errors]


def main() -> int:
    errors = [error for episode in EPISODES for error in validate_episode(episode)]
    if errors:
        print("Narration validation failed:", file=sys.stderr)
        for error in errors:
            print(f" - {error}", file=sys.stderr)
        return 1
    print(
        f"Validated {len(EPISODES)} English narration scripts "
        f"({FPS} fps, {DURATION_FRAMES / FPS:.0f} seconds, strict cue budgets (1.4 words/s, 0.75s reserve)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
