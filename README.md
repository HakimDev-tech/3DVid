# 3DVid — Procedural 3D Video Studio

A deterministic Remotion + React Three Fiber studio for cinematic procedural visuals. The project is organized around four visual series: luxury product films, physical/kinetic studies, technology documentaries, and contemplative architecture.

## Requirements

- Node.js 20+
- npm
- A Chromium/WebGL-capable environment for rendering

## Setup

```bash
npm install
npm run dev
```

## Pilot renders

```bash
npm run render:ep1-pub
npm run render:ep1-physique
npm run render:ep1-cyber
npm run render:ep1-archi
npm run typecheck
```

## Rendering profiles

Each pilot is registered in landscape (1920×1080) and portrait (1080×1920), at 60 fps and 900 frames. Output is H.264/MP4 with PNG frame intermediates and CRF 16. Rendering 4K requires adding a 3840×2160 composition or overriding dimensions in the Remotion CLI.

## Determinism rules

- Derive every animated value from `useCurrentFrame()` and `useVideoConfig()`.
- Do not use wall-clock time, `Math.random()`, or elapsed Three.js clock values for animation.
- Use seeded randomness for procedural variation.
- Keep all scene geometry non-anthropomorphic: no people, animals, silhouettes, or creatures.
- Sound is limited to Foley/ASMR and narration; no music.

## Architecture

- `src/core`: reusable scene, lighting, camera, post-processing and math systems.
- `src/materials`: physically based material presets.
- `src/series`: independent art directions, components and pilot episodes.
- `public/audio`, `public/hdri`, `public/models`: optional media assets.

## Quality notes

The pilots are procedural starting points, not a substitute for authored high-resolution assets, calibrated HDRI environments, or a final audio mix. Validate WebGL rendering on the target CI/GPU before producing final 4K masters.
