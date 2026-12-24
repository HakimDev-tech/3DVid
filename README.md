# 3DVid — Procedural 3D Video Studio

A deterministic Remotion + React Three Fiber studio for producing procedural 3D videos locally. The project contains four pilot series: luxury product films, physical and kinetic studies, technology documentaries, and contemplative architecture.

## Local toolchain

- Node.js 20+
- pnpm 10+
- Python 3.10–3.14
- Chromium/WebGL-capable environment
- Kyutai Pocket TTS for local English narration

Video rendering runs locally through the Remotion CLI. Remotion Studio is not required for production. Pocket TTS generates local WAV files that are included in the final MP4 renders.

## Setup — Git Bash (Windows)

Run these commands in Git Bash from the cloned repository:

```bash
corepack enable
pnpm install
python -m venv .venv
source .venv/Scripts/activate
python -m pip install --upgrade pip
python -m pip install -r audio/requirements.txt
```

If Git Bash cannot find Python, install Python and ensure the Python runtime is available in PATH, then reopen Git Bash.

## Produce the videos directly

Generate the narration files first, then render the MP4s. These commands do not start Remotion Studio:

```bash
pnpm typecheck
pnpm audio:all
pnpm render:all
```

The four landscape MP4 files are written to `out/`:

- `out/chronos-zero.mp4`
- `out/harmonie-pendules.mp4`
- `out/anatomie-chiffrement.mp4`
- `out/solstice-pierre.mp4`

To render only one episode:

```bash
pnpm audio:chronos && pnpm render:ep1-pub
pnpm audio:pendules && pnpm render:ep1-physique
pnpm audio:cyber && pnpm render:ep1-cyber
pnpm audio:solstice && pnpm render:ep1-archi
```

Do not run `pnpm dev` for final production. The `dev` script is only for optional interactive preview.

## Voice-over

Narration scripts are stored in `audio/scripts/*.json`. Each segment has a frame-based start cue at 60 fps. Pocket TTS generates WAV files and JSON timing manifests under `public/audio/generated/`. The four episode compositions include their corresponding narration WAV as an audio layer. Generate the WAV files before rendering; generated audio files are local build assets and are intentionally excluded from Git.

## Composition profiles

Each pilot is registered in landscape (1920×1080) and portrait (1080×1920), at 60 fps and 900 frames. The current production scripts render the landscape versions. Output is H.264/MP4.

## Determinism rules

- Derive every animated value from `useCurrentFrame()` and `useVideoConfig()`.
- Do not use wall-clock time, `Math.random()`, or elapsed Three.js clock values for animation.
- Use seeded randomness for procedural variation.
- Keep generated audio, renders, caches, and model files out of Git.

## Architecture

- `src/core`: reusable scene, lighting, camera, post-processing, narration, and math systems.
- `src/materials`: physically based material presets.
- `src/series`: independent art directions, components, and pilot episodes.
- `audio/scripts`: English voice-over scripts and frame cues.
- `audio`: Pocket TTS generation pipeline.
- `public/audio/generated`: local WAV files and timing manifests (not versioned).

## Production caveats

These are procedural pilot scenes, not finished photorealistic productions. Inspect the generated MP4s and listen to the narration before publishing. Validate lighting, framing, pronunciation, pacing, clipping, and synchronization on the target machine.
