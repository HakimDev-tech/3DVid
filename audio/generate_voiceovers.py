#!/usr/bin/env python3
"""Generate French narration WAVs with the official Pocket TTS CLI."""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROJECT_ROOT = ROOT.parent
SCRIPTS_DIR = ROOT / "scripts"
OUTPUT_DIR = PROJECT_ROOT / "public" / "audio" / "generated"
FPS = 60
SILENCE_SECONDS = 0.18

def wav_info(path: Path) -> tuple[int, int, int]:
    with wave.open(str(path), "rb") as wav:
        return wav.getframerate(), wav.getnchannels(), wav.getsampwidth()

def read_pcm(path: Path) -> tuple[wave._wave_params, bytes]:
    with wave.open(str(path), "rb") as wav:
        params = wav.getparams()
        return params, wav.readframes(params.nframes)

def generate_episode(episode_id: str, voice_override: str | None) -> None:
    script_path = SCRIPTS_DIR / f"{episode_id}.json"
    if not script_path.exists():
        raise FileNotFoundError(f"Unknown episode script: {script_path}")
    script = json.loads(script_path.read_text(encoding="utf-8"))
    if not shutil.which("pocket-tts"):
        raise RuntimeError("Pocket TTS CLI not found. Run: pnpm audio:install")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    scratch = OUTPUT_DIR / f".{episode_id}-segments"
    scratch.mkdir(parents=True, exist_ok=True)
    voice = voice_override or script.get("voice", "estelle")
    language = script.get("language", "fr")
    model_language = "french" if language == "fr" else language

    segments = sorted(script["segments"], key=lambda item: item["start_frame"])
    generated: list[tuple[dict, Path, bytes, wave._wave_params]] = []
    for index, segment in enumerate(segments):
        text = segment["text"].strip()
        if not text:
            raise ValueError(f"Empty narration segment: {segment['id']}")
        segment_path = scratch / f"{index:02d}-{segment['id']}.wav"
        command = [
            "pocket-tts", "generate",
            "--text", text,
            "--voice", voice,
            "--language", model_language,
            "--output-path", str(segment_path),
        ]
        print(f"[{episode_id}] Generating {segment['id']}...")
        subprocess.run(command, check=True)
        params, pcm = read_pcm(segment_path)
        generated.append((segment, segment_path, pcm, params))

    first_params = generated[0][3]
    if first_params.nchannels != 1 or first_params.sampwidth != 2:
        raise RuntimeError("Expected mono 16-bit PCM WAV output from Pocket TTS.")
    sample_rate = first_params.framerate
    cursor = 0
    output_pcm = bytearray()
    cue_data = []

    for segment, _, pcm, params in generated:
        if params.framerate != sample_rate or params.nchannels != 1 or params.sampwidth != 2:
            raise RuntimeError("Pocket TTS segment WAV formats do not match.")
        target_start = round(segment["start_frame"] / FPS * sample_rate)
        if target_start < cursor:
            raise ValueError(
                f"Audio overlap at {segment['id']}: starts at frame "
                f"{segment['start_frame']} before previous segment ends."
            )
        output_pcm.extend(b"\x00\x00" * (target_start - cursor))
        start_sample = target_start
        output_pcm.extend(pcm)
        cursor = start_sample + len(pcm) // 2
        cue_data.append({
            "id": segment["id"],
            "text": segment["text"],
            "startFrame": segment["start_frame"],
            "startSeconds": round(start_sample / sample_rate, 3),
            "durationSeconds": round((len(pcm) // 2) / sample_rate, 3),
            "endFrame": round(cursor / sample_rate * FPS),
        })

    output_path = OUTPUT_DIR / f"{episode_id}.wav"
    with wave.open(str(output_path), "wb") as output:
        output.setnchannels(1)
        output.setsampwidth(2)
        output.setframerate(sample_rate)
        output.writeframes(bytes(output_pcm))

    manifest = {
        "episode": episode_id,
        "title": script.get("title", episode_id),
        "provider": "Kyutai Pocket TTS",
        "language": language,
        "voice": voice,
        "fps": FPS,
        "sampleRate": sample_rate,
        "durationSeconds": round(cursor / sample_rate, 3),
        "audio": f"audio/generated/{episode_id}.wav",
        "segments": cue_data,
    }
    (OUTPUT_DIR / f"{episode_id}.manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    shutil.rmtree(scratch, ignore_errors=True)
    print(f"[{episode_id}] Wrote {output_path} ({manifest['durationSeconds']}s)")

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--episode", choices=[
        "chronos-zero", "harmonie-pendules",
        "anatomie-chiffrement", "solstice-pierre",
    ])
    group.add_argument("--all", action="store_true")
    parser.add_argument("--voice", help="Pocket TTS voice name or local conditioning audio path.")
    args = parser.parse_args()
    episodes = [
        "chronos-zero", "harmonie-pendules",
        "anatomie-chiffrement", "solstice-pierre",
    ] if args.all else [args.episode]
    try:
        for episode in episodes:
            generate_episode(episode, args.voice)
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as error:
        print(f"Audio generation failed: {error}", file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
