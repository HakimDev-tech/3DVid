#!/usr/bin/env python3
"""Generate frame-cued French narration with the local Kyutai Pocket TTS API."""
from __future__ import annotations

import argparse
import json
import shutil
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

def generate_episode(
    model: TTSModel,
    voice_state: dict,
    episode_id: str,
) -> None:
    script_path = SCRIPTS_DIR / f"{episode_id}.json"
    if not script_path.exists():
        raise FileNotFoundError(f"Unknown episode script: {script_path}")
    script = json.loads(script_path.read_text(encoding="utf-8"))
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
    wavfile.write(output_path, sample_rate, complete_audio)

    manifest = {
        "episode": episode_id,
        "title": script.get("title", episode_id),
        "provider": "Kyutai Pocket TTS",
        "language": script.get("language", "fr"),
        "voice": script.get("voice", "estelle"),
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
        help="Pocket TTS built-in voice name or local audio conditioning file.",
    )
    args = parser.parse_args()
    episodes = list(SUPPORTED_EPISODES) if args.all else [args.episode]

    try:
        # Load the model and voice state once for the complete batch.
        print("Loading Pocket TTS French model on the local machine...")
        model = TTSModel.load_model(language="french")
        first_script = json.loads(
            (SCRIPTS_DIR / f"{episodes[0]}.json").read_text(encoding="utf-8")
        )
        voice = args.voice or first_script.get("voice", "estelle")
        voice_state = model.get_state_for_audio_prompt(voice)
        for episode_id in episodes:
            generate_episode(model, voice_state, episode_id)
    except Exception as error:
        print(f"Audio generation failed: {error}", file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
