# 3DVid — Procedural 3D Video Studio

A deterministic Remotion + React Three Fiber studio for cinematic procedural visuals. The project is organized around four visual series: luxury product films, physical/kinetic studies, technology documentaries, and contemplative architecture.

## Local toolchain

- Node.js 20+
- pnpm 10+
- Python 3.10–3.14 for local narration generation
- Chromium/WebGL-capable environment for rendering
- Pocket TTS (Kyutai) for local text-to-speech

Video rendering runs locally through Remotion. Pocket TTS is a separate local Python process; generated WAV files are consumed as Remotion public assets.

## Setup

```bash
pnpm install
pnpm dev
```

## Pilot renders

```bash
pnpm render:ep1-pub
pnpm render:ep1-physique
pnpm render:ep1-cyber
pnpm render:ep1-archi

# Render all four pilots sequentially
pnpm render:all

# TypeScript validation
pnpm typecheck
```

Outputs are written to `out/`.

## Voice-over and audio

Narration scripts are versioned in `audio/scripts/*.json`. Each episode contains short French voice-over segments with frame-based entry points. Pocket TTS generates the audio locally, then the pipeline assembles a WAV and a timing manifest.

```bash
# Install Pocket TTS in the active Python environment
pnpm audio:install

# Generate all four voice-overs
pnpm audio:all

# Or generate one episode
pnpm audio:chronos
pnpm audio:pendules
pnpm audio:cyber
pnpm audio:solstice
```

Generated files are written under `public/audio/generated/` and ignored by Git. See [audio/README.md](audio/README.md) for voice configuration, timing, and review instructions. `src/core/NarrationAudio.tsx` provides the Remotion audio layer; it is opt-in until the corresponding local WAV exists.

## Composition profiles

Each pilot is registered in landscape (1920×1080) and portrait (1080×1920), at 60 fps and 900 frames. Output is H.264/MP4. Rendering 4K requires adding a 3840×2160 composition or overriding dimensions in the Remotion CLI.

## Determinism rules

- Derive every animated value from `useCurrentFrame()` and `useVideoConfig()`.
- Do not use wall-clock time, `Math.random()`, or elapsed Three.js clock values for animation.
- Use seeded randomness for procedural variation.
- Keep all scene geometry non-anthropomorphic: no people, animals, silhouettes, or creatures.
- Sound is limited to Foley/ASMR and narration; no music.
- Keep generated audio, renders, caches, and model files out of Git.

## Architecture

- `src/core`: reusable scene, lighting, camera, post-processing, narration and math systems.
- `src/materials`: physically based material presets.
- `src/series`: independent art directions, components and pilot episodes.
- `audio/scripts`: editorial voice-over scripts and frame cues.
- `audio`: Pocket TTS generation pipeline.
- `public/audio/generated`: local WAV and timing manifests (not versioned).
- `public/hdri`, `public/models`: optional media assets.

## Production caveats

The pilots are procedural starting points, not a substitute for authored high-resolution assets, calibrated HDRI environments, or a final audio mix. The audio pipeline must be run locally before enabling each narration layer. Review generated pronunciation, pacing, clipping, and synchronization before final export. Validate WebGL rendering on the target GPU before producing final 4K masters.
