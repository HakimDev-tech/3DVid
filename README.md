# 3DVid — Procedural 3D Video Studio

A deterministic Remotion + React Three Fiber studio for producing procedural 3D videos locally. The project contains four pilot series: luxury product films, physical and kinetic studies, technology documentaries, and contemplative architecture.

## Local toolchain

- Node.js 20+
- pnpm 10+
- uv / uvx (Python package and environment manager)
- Python 3.10–3.14 managed by uv; Pocket TTS runs in isolated Python 3.14
- Chromium/WebGL-capable environment

All audience-facing content is in English: narration, titles, on-screen text, subtitles, and episode scripts. Project instructions may be discussed in other languages.

## Setup — Git Bash (Windows)

Run these commands in Git Bash from the cloned repository:

\`\`\`bash
corepack enable
pnpm install
uv sync
pnpm assets:install
\`\`\`

The project Python environment managed by \`uv sync\` is used only for 3D asset tooling (NumPy, trimesh and Pillow). Pocket TTS is not installed in that project environment: audio generation uses the official CLI through \`uvx --python 3.14\` with \`tokenizers==0.23.3\` pinned in its isolated environment. Do not create or activate a separate virtual environment manually, and do not install audio requirements with pip.

If Git Bash cannot find \`uv\` or \`uvx\`, install uv using the official Astral installation instructions, then reopen Git Bash.

## Produce the videos directly

Run the complete production pipeline. \`render:all:formats\` provisions the pinned CC0 model and local HDRI, validates and generates all four English voice-overs, then renders all eight MP4 deliverables. It does not start Remotion Studio:

\`\`\`bash
pnpm typecheck
pnpm render:all:formats
\`\`\`

For a manual/staged workflow, run \`pnpm assets:install\`, \`pnpm audio:all\`, then \`pnpm render:all\` and \`pnpm render:all:portrait\`. The individual \`render:ep1-*\` commands are low-level render commands and expect their model, HDRI, and narration files to have already been prepared.

The audio scripts use English narration. The landscape MP4 files are written to \`out/\`. To produce both landscape and portrait deliverables, use \`pnpm render:all:formats\`. This command prepares dependencies before rendering:

- \`out/chronos-zero.mp4\`
- \`out/harmonie-pendules.mp4\`
- \`out/anatomie-chiffrement.mp4\`
- \`out/solstice-pierre.mp4\`

Portrait variants are written with the \`-portrait.mp4\` suffix.

To render only one episode:

\`\`\`bash
pnpm audio:chronos && pnpm render:ep1-pub
pnpm audio:pendules && pnpm render:ep1-physique
pnpm audio:cyber && pnpm render:ep1-cyber
pnpm audio:solstice && pnpm render:ep1-archi
\`\`\`

Do not run \`pnpm dev\` for final production. The \`dev\` script is only for optional interactive preview.

## Voice-over

Narration scripts are stored in \`audio/scripts/*.json\`. Each segment has a frame-based start cue at 60 fps. \`audio/validate_scripts.py\` checks the four English source files, cue ordering, identifiers, duration bounds, voice metadata, and 24 kHz sample-rate declaration before generation. \`pnpm audio:all\` runs this validation before invoking the Pocket TTS CLI. Each WAV is checked for mono PCM16 / 24 kHz format, then assembled at the declared frame cues. JSON timing manifests are written alongside WAV files under \`public/audio/generated/\`. Generated audio files are local build assets and are intentionally excluded from Git.

## Rendering pipeline

- Every episode includes a frame-driven English title overlay with responsive safe-area spacing, a restrained lower-frame gradient, and a short entrance/exit animation.
- The shared R3F canvas uses ACES Filmic tone mapping, sRGB output, soft shadow maps, and a deterministic studio reflection rig built from Drei \`Lightformer\` panels. This avoids depending on a remote HDRI/CDN during normal renders. A local HDR/EXR can still be supplied through \`environmentFile\`.
- A restrained post-processing stack applies highlight bloom, vignette, and fine image noise.
- \`src/core/StudioLighting.tsx\` provides calibrated lighting presets for product, museum, cyber, and desert scenes.
- \`src/core/CinematicCamera.tsx\` interpolates camera position from the Remotion frame index; it does not depend on wall-clock time.
- \`src/materials/pbrPresets.ts\` centralizes conservative physical material parameters for metals and architectural stone.
- \`src/core/AssetModel.tsx\` provides a Suspense-aware loader for PBR glTF/GLB assets placed under \`public/\`; repeated instances clone the object hierarchy while sharing cached geometry and materials.
- The Chronos Zero hero shot now loads the CC0 Pocket Watch model from Poly Haven, including its external PBR texture dependencies. A local 1K studio HDRI is installed alongside it and used for image-based lighting.
- \`scripts/fetch_assets.py\` downloads the pinned model and HDRI through the official Poly Haven API, verifies published sizes and MD5 hashes, and writes a local asset manifest. \`scripts/generate_episode_assets.py\` builds and reopens the three original GLBs, validating mesh counts and finite bounds. All generated/downloaded binaries are ignored by Git and recreated by \`pnpm assets:install\`.
- Prefer glTF 2.0 metallic-roughness materials with base-color, normal, metallic-roughness, and occlusion maps. Use KTX2/Basis texture compression and Draco or Meshopt geometry compression for production assets.
- Repeated geometry should use instancing when scene complexity warrants it. Keep shadow-casting lights and shadow-map resolution limited to the lights that materially affect the shot.

Normal renders use the local procedural studio reflection rig and do not fetch the default Drei studio HDRI. To use a photographic HDRI, place an HDR/EXR file under \`public/\` and pass its public URL as the \`environmentFile\` prop to \`StudioCanvas\`. The repository bootstraps one photographic hero model (the pocket watch), one local studio HDRI, and three original episode-specific GLB hero assets generated locally by \`scripts/generate_episode_assets.py\`. Pendulum Harmony now loads a machined bronze/titanium suspension rack; Anatomy of Encryption loads a layered quantum-engine assembly with a circuit substrate, calibrated gimbals and optical key crystal; Stone Solstice loads a stepped travertine observatory with a fluted colonnade, segmented entablature and sundial. The generated GLBs are intentionally git-ignored and recreated by \`pnpm assets:install\`.

### Asset production requirements

1. Model in Blender with real-world scale, applied transforms, clean normals, and sensible topology.
2. Author glTF 2.0 metallic-roughness materials. Keep base color in sRGB; keep normal, roughness/metalness, and occlusion data in linear space.
3. Pack the delivery as \`.glb\` where practical. Compress textures with KTX2/Basis and geometry with Meshopt or Draco before committing large assets.
4. Place runtime assets in \`public/models/\` and reference them with \`AssetModel\`, for example \`src="/models/watch.glb"\`.
5. Validate transmission, clearcoat, and shadow behavior under the actual HDR environment; avoid using metalness as a substitute for a correct material.

All four pilot scenes now have a dedicated hero asset path. The three new episode models are original procedural CAD-like meshes with metallic-roughness PBR materials and embedded deterministic micro-textures, not scanned or sculpted photogrammetry assets. They substantially replace the central hero assemblies, while pendulum motion, network particles, environmental dressing and Chronos exploded details remain procedural. This is a stronger hybrid production foundation, not a guarantee of photorealism: high-frequency surface imperfections, photographic textures, final HDRI art direction and shot-by-shot visual review are still required.

## Composition profiles

Each episode is registered in landscape (1920×1080) and portrait (1080×1920), at 60 fps and 900 frames. The current production scripts render the landscape versions. Output is H.264/MP4.

## Determinism rules

- Derive every animated value from \`useCurrentFrame()\` and \`useVideoConfig()\`.
- Do not use wall-clock time, \`Math.random()\`, or elapsed Three.js clock values for animation.
- Use seeded randomness for procedural variation.
- Keep generated audio, renders, caches, and model files out of Git.

## Architecture

- \`src/core\`: reusable scene, lighting, camera, post-processing, narration, and math systems.
- \`.github/workflows/quality.yml\`: GitHub Actions TypeScript check on pushes and pull requests.
- \`src/materials\`: physically based material presets.
- \`src/series\`: independent art directions, components, and pilot episodes.
- \`audio/scripts\`: English voice-over scripts and frame cues.
- \`audio\`: isolated Pocket TTS generation pipeline.
- \`public/audio/generated\`: local WAV files and timing manifests (not versioned).

## Asset credits and licenses

- Original Pendulum Harmony, Anatomy of Encryption and Stone Solstice meshes: generated by \`scripts/generate_episode_assets.py\`, dedicated to the public domain under CC0 1.0; see \`assets/ASSET_CREDITS.md\`.
- Pocket Watch model: PierreB3D via [Poly Haven](https://polyhaven.com/a/pocket_watch), CC0 1.0.
- Studio Small 03 HDRI: [Poly Haven](https://polyhaven.com), CC0 1.0.
- Poly Haven assets are CC0. The project credits Poly Haven as the source of the downloaded assets.

## Production caveats

These are hybrid procedural/asset-based pilot scenes, not finished photorealistic productions. Inspect the generated MP4s and listen to the narration before publishing. Validate lighting, framing, pronunciation, pacing, clipping, and synchronization on the target machine.
