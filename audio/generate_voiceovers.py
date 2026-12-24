#!/usr/bin/env python3
"""Generate frame-cued English narration with cached, measured Pocket TTS audio."""
from __future__ import annotations

import argparse
import hashlib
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
# Keep a deliberate silence gap before every following visual cue and the composition end.
SAFETY_MARGIN_SECONDS = 0.75
SUPPORTED_EPISODES = (
    "chronos-zero",
    "harmonie-pendules",
    "anatomie-chiffrement",
    "solstice-pierre",
)


def read_pcm(path: Path) -> bytes:
    """Read and validate a cached/generated mono 24 kHz PCM16 WAV."""
    with wave.open(str(path), "rb") as wav:
        params = wav.getparams()
        if (
            params.nchannels != CHANNELS
            or params.sampwidth != SAMPLE_WIDTH
            or params.framerate != SAMPLE_RATE
            or params.nframes <= 0
            or params.comptype != "NONE"
        ):
            raise ValueError(
                f"Unexpected WAV format for {path.name}: {params}. "
                "Expected mono, 24 kHz, signed PCM16."
            )
        return wav.readframes(params.nframes)


def generate_segment(text: str, voice: str, output_path: Path) -> bytes:
    """Generate one isolated WAV through uvx; never import Pocket TTS here."""
    uvx = shutil.which("uvx")
    if not uvx:
        raise RuntimeError(
            "uvx was not found. Install uv, reopen Git Bash, then retry. "
            "Pocket TTS runs in its own isolated Python 3.14 environment."
        )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    command = [
        uvx, "--python", "3.14", "--with", "tokenizers==0.23.3",
        "pocket-tts", "generate", "--text", text, "--voice", voice,
        "--quantize", "--output-path", str(output_path),
    ]
    print("+ " + subprocess.list2cmdline(command), flush=True)
    subprocess.run(command, check=True)

    if not output_path.is_file() or output_path.stat().st_size == 0:
        raise RuntimeError(f"Pocket TTS did not produce a WAV file: {output_path}")
    return read_pcm(output_path)


def cached_segment(episode_id: str, segment_id: str, text: str, voice: str) -> bytes:
    """Cache by synthesis inputs so retries never regenerate unchanged speech."""
    cache_key = hashlib.sha256(
        f"pocket-tts-cli|{voice}|{SAMPLE_RATE}|{text}".encode("utf-8")
    ).hexdigest()[:16]
    raw_path = WORK_DIR / episode_id / f"{segment_id}-{cache_key}.wav"
    if raw_path.is_file():
        try:
            pcm = read_pcm(raw_path)
            print(f"[{episode_id}] Reusing cached segment '{segment_id}'.")
            return pcm
        except (OSError, wave.Error, EOFError, ValueError):
            raw_path.unlink(missing_ok=True)

    print(f"[{episode_id}] Generating segment '{segment_id}' with voice '{voice}'...")
    return generate_segment(text, voice, raw_path)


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

    # Synthesize/cache every cue first. Then report all timing failures in one pass.
    prepared: list[dict] = []
    for index, segment in enumerate(segments):
        segment_id = segment["id"]
        text = segment["text"].strip()
        if not text:
            raise ValueError(f"Empty narration segment: {segment_id}")

        start_frame = segment["start_frame"]
        if (
            not isinstance(start_frame, int)
            or isinstance(start_frame, bool)
            or not 0 <= start_frame < DURATION_FRAMES
        ):
            raise ValueError(f"Invalid start_frame for {segment_id}: {start_frame}")

        next_start_frame = (
            segments[index + 1]["start_frame"]
            if index + 1 < len(segments)
            else DURATION_FRAMES
        )
        if not isinstance(next_start_frame, int) or next_start_frame <= start_frame:
            raise ValueError(
                f"{episode_id}: cue '{segment_id}' has an invalid or non-increasing next cue frame."
            )

        pcm = cached_segment(episode_id, segment_id, text, voice)
        duration_samples = len(pcm) // (CHANNELS * SAMPLE_WIDTH)
        if duration_samples <= 0:
            raise RuntimeError(f"Empty generated speech for segment: {segment_id}")

        start_samples = round(start_frame / FPS * SAMPLE_RATE)
        next_samples = round(next_start_frame / FPS * SAMPLE_RATE)
        duration_seconds = duration_samples / SAMPLE_RATE
        available_seconds = (next_samples - start_samples) / SAMPLE_RATE
        end_frame = math.ceil((start_samples + duration_samples) / SAMPLE_RATE * FPS)

        prepared.append({
            "id": segment_id,
            "text": text,
            "startFrame": start_frame,
            "startSamples": start_samples,
            "nextStartFrame": next_start_frame,
            "nextStartSamples": next_samples,
            "pcm": pcm,
            "durationSamples": duration_samples,
            "durationSeconds": duration_seconds,
            "endFrame": end_frame,
            "availableSeconds": available_seconds,
        })

    errors: list[str] = []
    for cue in prepared:
        print(
            f"[{episode_id}] {cue['id']}: {cue['durationSeconds']:.2f}s speech; "
            f"ends at frame {cue['endFrame']}; next cue at frame {cue['nextStartFrame']}."
        )
        if cue["startSamples"] < 0 or cue["nextStartSamples"] > round(
            DURATION_FRAMES / FPS * SAMPLE_RATE
        ):
            errors.append(f"{cue['id']}: cue frame is outside the 15-second composition")
        safe_end_samples = cue["nextStartSamples"] - round(
            SAFETY_MARGIN_SECONDS * SAMPLE_RATE
        )
        actual_end_samples = cue["startSamples"] + cue["durationSamples"]
        if actual_end_samples > safe_end_samples:
            remaining = max(0, cue["availableSeconds"] - cue["durationSeconds"])
            errors.append(
                f"{cue['id']} is {cue['durationSeconds']:.2f}s in a "
                f"{cue['availableSeconds']:.2f}s slot, leaving {remaining:.2f}s "
                f"silence; at least {SAFETY_MARGIN_SECONDS:.2f}s is required "
                f"(frames {cue['startFrame']}-{cue['nextStartFrame']}; "
                f"speech ends at frame {cue['endFrame']})."
            )

    if errors:
        details = "\n - ".join(errors)
        raise ValueError(
            f"{episode_id}: measured narration does not fit its visual cues:\n - {details}\n"
            "Shorten the indicated narration cue(s); audio is never time-stretched or truncated."
        )

    audio_parts: list[bytes] = []
    cue_data: list[dict] = []
    cursor_samples = 0
    for cue in prepared:
        if cue["startSamples"] < cursor_samples:
            raise ValueError(
                f"{episode_id}: unexpected overlap before '{cue['id']}' after preflight."
            )
        silence_samples = cue["startSamples"] - cursor_samples
        if silence_samples:
            audio_parts.append(bytes(silence_samples * CHANNELS * SAMPLE_WIDTH))
        audio_parts.append(cue["pcm"])
        cursor_samples = cue["startSamples"] + cue["durationSamples"]
        cue_data.append({
            "id": cue["id"],
            "text": cue["text"],
            "startFrame": cue["startFrame"],
            "startSeconds": round(cue["startSamples"] / SAMPLE_RATE, 3),
            "durationSeconds": round(cue["durationSeconds"], 3),
            "durationFrames": math.ceil(cue["durationSeconds"] * FPS),
            "endFrame": cue["endFrame"],
            "availableUntilFrame": cue["nextStartFrame"],
        })

    total_samples = cursor_samples
    max_samples = round(DURATION_FRAMES / FPS * SAMPLE_RATE)
    if total_samples > max_samples:
        raise ValueError(
            f"{episode_id}: narration is {total_samples / SAMPLE_RATE:.2f}s; "
            "the composition limit is 15.00s. Shorten the final cue; do not time-stretch."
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

    print(
        "Pocket TTS will run through uvx in an isolated Python 3.14 environment "
        "(tokenizers==0.23.3)."
    )
    failures: list[str] = []
    for episode_id in episodes:
        try:
            generate_episode(episode_id, args.voice)
        except (
            OSError, ValueError, RuntimeError, subprocess.CalledProcessError, wave.Error
        ) as error:
            message = f"{episode_id}: {error}"
            failures.append(message)
            print(f"Audio generation failed: {message}", file=sys.stderr)

    if failures:
        print("\nAudio preflight failed for one or more episodes:", file=sys.stderr)
        for failure in failures:
            print(f" - {failure}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
