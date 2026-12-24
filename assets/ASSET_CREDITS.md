# 3DVid original episode assets

The following GLB assets are generated locally by `scripts/generate_episode_assets.py`:

- `pendulum_precision_rack.glb` — machined bronze/titanium suspension frame for Pendulum Harmony.
- `encryption_quantum_engine.glb` — layered circuit chassis, calibrated gimbals, antennae and central optical key crystal for Anatomy of Encryption.
- `stone_solstice_observatory.glb` — stepped travertine/limestone observatory, fluted colonnade, entablature and sundial for Stone Solstice.

These meshes and their procedural source are original 3DVid project work and are dedicated to the public domain under CC0 1.0. The assets are not downloaded from Poly Haven or another third-party model marketplace.

Generated binary files live in `public/models/`, which is intentionally git-ignored; run `pnpm assets:install` after `uv sync` to recreate them. The Poly Haven pocket-watch model and studio HDRI are separate third-party CC0 assets recorded in the generated asset manifest.
