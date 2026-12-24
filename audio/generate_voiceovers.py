#!/usr/bin/env python3
"""Generate frame-cued English narration with the isolated Pocket TTS CLI."""
from __future__ import annotations

import argparse
import json
import math
import shutil
import subprocess
import sys
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = ROOT.parent
SCRIPTS_DIR = ROOT / "scripts"
WORK_DIR = ROOT / ".cache" / "voiceovers"
OUTPUT_DIR = PROJECT_ROOT / "public" / "audio" / "generated"
FPS = 60
SAMPLE_RATE = 24_000
CHANNELS = 1
SAMPLE_WIDTH = 2
DURATION_FRAMES = 900
SUPPORTED_EPISODES = (
    "chronos-zero",
    "harmonie-pendules",
    "anatomie-chiffrement",
    "solstice-pierre",
)


def generate_segment(text: str, voice: str, output_path: Path) -> bytes:
    """Generate one isolated WAV through uvx; never import Pocket TTS in this process."""
    uvx = shutil.which("uvx")
    if not uvx:
        raise RuntimeError(
            "uvx was not found. Install uv, reopen Git Bash, then retry. "
            "Pocket TTS is launched in its own isolated Python 3.14 environment."
        )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.unlink(missing_ok=True)
    command = [
        uvx, "--python", "3.14", "--with", "tokenizers==0.23.3",
        "pocket-tts", "generate", "--text", text, "--voice", voice,
        "--quantize", "--output-path", str(output_path),
    ]
    print("+ " + subprocess.list2cmdline(command), flush=True)
    subprocess.run(command, check=True)

    if not output_path.is_file() or output_path.stat().st_size == 0:
        raise RuntimeError(f"Pocket TTS did not produce a WAV file: {output_path}")

    with wave.open(str(output_path), "rb") as wav:
        params = wav.getparams()
        if (
            params.nchannels != CHANNELS
            or params.sampwidth != SAMPLE_WIDTH
            or params.framerate != SAMPLE_RATE
            or params.nframes <= 0
            or params.comptype != "NONE"
        ):
            raise ValueError(
                f"Unexpected WAV format for {output_path.name}: {params}. "
                "Expected mono, 24 kHz, signed PCM16."
            )
        return wav.readframes(params.nframes)


def generate_episode(episode_id: str, voice_override: str | None = None) -> None:
    script_path = SCRIPTS_DIR / f"{episode_id}.json"
    if not script_path.is_file():
        raise FileNotFoundError(f"Unknown episode script: {script_path}")

    script = json.loads(script_path.read_text(encoding="utf-8"))
    if script.get("language") != "en":
        raise ValueError(f"Narration must be English: {script_path}")
    if script.get("sample_rate", SAMPLE_RATE) != SAMPLE_RATE:
        raise ValueError(f"sample_rate must be {SAMPLE_RATE}: {script_path}")

    voice = voice_override or script.get("voice", "alba")
    segments = sorted(script.get("segments", []), key=lambda item: item["start_frame"])
    if not segments:
        raise ValueError(f"No narration segments in {script_path}")

    audio_parts: list[bytes] = []
    cue_data: list[dict] = []
    cursor_samples = 0

    for segment in segments:
        segment_id = segment["id"]
        text = segment["text"].strip()
        if not text:
            raise ValueError(f"Empty narration segment: {segment_id}")

        start_frame = segment["start_frame"]
        if not isinstance(start_frame, int) or not 0 <= start_frame < DURATION_FRAMES:
            raise ValueError(f"Invalid start_frame for {segment_id}: {start_frame}")

        target_start = round(start_frame / FPS * SAMPLE_RATE)
        if target_start < cursor_samples:
            raise ValueError(
                f"Audio overlap at {segment_id}: cue starts at frame {start_frame}, "
                f"but the previous narration ends at frame "
                f"{math.ceil(cursor_samples / SAMPLE_RATE * FPS)}."
            )

        silence_samples = target_start - cursor_samples
        if silence_samples:
            audio_parts.append(bytes(silence_samples * CHANNELS * SAMPLE_WIDTH))

        print(f"[{episode_id}] Generating segment '{segment_id}' with voice '{voice}'...")
        raw_path = WORK_DIR / episode_id / f"{segment_id}.wav"
        pcm = generate_segment(text, voice, raw_path)
        duration_samples = len(pcm) // (CHANNELS * SAMPLE_WIDTH)
        if duration_samples <= 0:
            raise RuntimeError(f"Empty generated speech for segment: {segment_id}")

        audio_parts.append(pcm)
        cursor_samples = target_start + duration_samples
        end_frame = math.ceil(cursor_samples / SAMPLE_RATE * FPS)
        cue_data.append({
            "id": segment_id,
            "text": text,
            "startFrame": start_frame,
            "startSeconds": round(target_start / SAMPLE_RATE, 3),
            "durationSeconds": round(duration_samples / SAMPLE_RATE, 3),
            "durationFrames": math.ceil(duration_samples / SAMPLE_RATE * FPS),
            "endFrame": end_frame,
        })

    total_samples = cursor_samples
    if total_samples > DURATION_FRAMES / FPS * SAMPLE_RATE:
        raise ValueError(
            f"{episode_id}: narration is {total_samples / SAMPLE_RATE:.2f}s; "
            "the composition limit is 15.00s. Revise the script; do not time-stretch."
        )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output_path = OUTPUT_DIR / f"{episode_id}.wav"
    manifest_path = OUTPUT_DIR / f"{episode_id}.manifest.json"
    temp_audio = output_path.with_name(output_path.stem + ".tmp.wav")
    temp_manifest = manifest_path.with_name(manifest_path.stem + ".tmp.json")

    try:
        with wave.open(str(temp_audio), "wb") as wav:
            wav.setnchannels(CHANNELS)
            wav.setsampwidth(SAMPLE_WIDTH)
            wav.setframerate(SAMPLE_RATE)
            wav.writeframes(b"".join(audio_parts))

        manifest = {
            "episode": episode_id,
            "title": script.get("title", episode_id),
            "provider": "Kyutai Pocket TTS CLI",
            "language": "en",
            "voice": voice,
            "fps": FPS,
            "sampleRate": SAMPLE_RATE,
            "channels": CHANNELS,
            "sampleFormat": "pcm_s16le",
            "durationSeconds": round(total_samples / SAMPLE_RATE, 3),
            "durationFrames": math.ceil(total_samples / SAMPLE_RATE * FPS),
            "audio": f"audio/generated/{episode_id}.wav",
            "segments": cue_data,
        }
        temp_manifest.write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        temp_audio.replace(output_path)
        temp_manifest.replace(manifest_path)
    finally:
        temp_audio.unlink(missing_ok=True)
        temp_manifest.unlink(missing_ok=True)

    print(
        f"[{episode_id}] Wrote {output_path} "
        f"({total_samples / SAMPLE_RATE:.2f}s, {math.ceil(total_samples / SAMPLE_RATE * FPS)} frames)"
    )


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
        print(
            "Pocket TTS will run through uvx in an isolated Python 3.14 environment "
            "(tokenizers==0.23.3)."
        )
        for episode_id in episodes:
            generate_episode(episode_id, args.voice)
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as error:
        print(f"Audio generation failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
