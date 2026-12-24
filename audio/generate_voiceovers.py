#!/usr/bin/env python3
"""Generate frame-cued English narration with the local Kyutai Pocket TTS API."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from pocket_tts import TTSModel

ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = ROOT.parent
SCRIPTS_DIR = ROOT / "scripts"
OUTPUT_DIR = PROJECT_ROOT / "public" / "audio" / "generated"
FPS = 60
SUPPORTED_EPISODES = (
    "chronos-zero",
    "harmonie-pendules",
    "anatomie-chiffrement",
    "solstice-pierre",
)


def generate_episode(model: TTSModel, episode_id: str, voice_override: str | None = None) -> None:
    script_path = SCRIPTS_DIR / f"{episode_id}.json"
    if not script_path.exists():
        raise FileNotFoundError(f"Unknown episode script: {script_path}")
    script = json.loads(script_path.read_text(encoding="utf-8"))
    if script.get("language") != "en":
        raise ValueError(f"Narration must be English: {script_path}")
    if script.get("sample_rate", model.sample_rate) != model.sample_rate:
        raise ValueError(
            f"Script sample_rate ({script.get('sample_rate')}) does not match "
            f"Pocket TTS ({model.sample_rate} Hz): {script_path}"
        )
    voice = voice_override or script.get("voice", "alba")
    voice_state = model.get_state_for_audio_prompt(voice)
    segments = sorted(script["segments"], key=lambda item: item["start_frame"])
    if not segments:
        raise ValueError(f"No narration segments in {script_path}")

    audio_parts: list[np.ndarray] = []
    cue_data = []
    cursor_samples = 0
    sample_rate = model.sample_rate

    for segment in segments:
        text = segment["text"].strip()
        if not text:
            raise ValueError(f"Empty narration segment: {segment['id']}")
        if not 0 <= segment["start_frame"] < FPS * 15:
            raise ValueError(f"Narration cue outside the 15-second composition: {segment['id']}")
        target_start = round(segment["start_frame"] / FPS * sample_rate)
        if target_start < cursor_samples:
            raise ValueError(
                f"Audio overlap at {segment['id']}: start frame "
                f"{segment['start_frame']} precedes the previous segment end."
            )

        silence_samples = target_start - cursor_samples
        if silence_samples:
            audio_parts.append(np.zeros(silence_samples, dtype=np.float32))

        print(f"[{episode_id}] Generating {segment['id']}...")
        generated = model.generate_audio(voice_state, text)
        pcm = generated.detach().cpu().numpy().astype(np.float32, copy=False).reshape(-1)
        audio_parts.append(pcm)

        duration_samples = len(pcm)
        cursor_samples = target_start + duration_samples
        cue_data.append({
            "id": segment["id"],
            "text": text,
            "startFrame": segment["start_frame"],
            "startSeconds": round(target_start / sample_rate, 3),
            "durationSeconds": round(duration_samples / sample_rate, 3),
            "endFrame": round(cursor_samples / sample_rate * FPS),
        })

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output_path = OUTPUT_DIR / f"{episode_id}.wav"
    complete_audio = np.concatenate(audio_parts) if audio_parts else np.zeros(0, dtype=np.float32)
    if len(complete_audio) > 15 * sample_rate:
        raise ValueError(
            f"Generated narration exceeds the 15-second composition: "
            f"{len(complete_audio) / sample_rate:.2f}s"
        )
    wavfile.write(output_path, sample_rate, complete_audio)

    manifest = {
        "episode": episode_id,
        "title": script.get("title", episode_id),
        "provider": "Kyutai Pocket TTS",
        "language": script.get("language", "en"),
        "voice": voice,
        "fps": FPS,
        "sampleRate": sample_rate,
        "durationSeconds": round(len(complete_audio) / sample_rate, 3),
        "audio": f"audio/generated/{episode_id}.wav",
        "segments": cue_data,
    }
    (OUTPUT_DIR / f"{episode_id}.manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"[{episode_id}] Wrote {output_path} ({manifest['durationSeconds']}s)")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--episode", choices=SUPPORTED_EPISODES)
    group.add_argument("--all", action="store_true")
    parser.add_argument(
        "--voice",
        help="Pocket TTS built-in English voice name or local audio conditioning file.",
    )
    args = parser.parse_args()
    episodes = list(SUPPORTED_EPISODES) if args.all else [args.episode]

    try:
        print("Loading Pocket TTS English model on the local machine...")
        model = TTSModel.load_model(language="english")
        for episode_id in episodes:
            generate_episode(model, episode_id, args.voice)
    except Exception as error:
        print(f"Audio generation failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
