# Pipeline audio — Pocket TTS

La génération audio est locale. Remotion consomme ensuite les WAV produits ; aucun service TTS distant propriétaire n'est requis.

## Pré-requis

- Python 3.10 à 3.14
- Node.js 20+
- pnpm
- FFmpeg n'est pas requis par le script de concaténation WAV (il utilise la bibliothèque standard Python).

## Installation

Depuis la racine :

```bash
pnpm install
pnpm audio:install
```

Sur Linux, Pocket TTS fonctionne sur CPU et PyTorch CPU suffit. Si votre environnement Python sélectionne une distribution PyTorch GPU, installez d'abord la variante CPU adaptée à votre plateforme en suivant la documentation officielle Kyutai.

## Génération

```bash
pnpm audio:all
# ou un épisode
pnpm audio:chronos
```

Le script appelle la CLI officielle `pocket-tts generate` pour chaque segment, avec le modèle français et la voix intégrée `estelle`. Il assemble ensuite les segments selon les `start_frame` à 60 fps, puis écrit :

- `public/audio/generated/<episode>.wav`
- `public/audio/generated/<episode>.manifest.json`

Les WAV générés sont des artefacts locaux et ne sont pas destinés à être versionnés. Les scripts éditoriaux JSON restent versionnés.

## Personnaliser la voix

La voix par défaut est `estelle`. Vous pouvez fournir une voix/conditionnement compatible avec Pocket TTS via `--voice`. Pour le clonage vocal, utilisez uniquement un enregistrement dont vous détenez les droits et le consentement explicite de la personne.

```bash
python audio/generate_voiceovers.py --episode chronos-zero --voice /chemin/vers/voix-reference.wav
```

## Direction éditoriale

Les textes sont divisés en segments courts pour permettre les retakes et le calage au montage. Les timecodes `start_frame` sont des points d'entrée, pas des durées imposées : la durée réelle est mesurée après génération et reportée dans le manifeste. Révisez systématiquement prononciation, rythme, noms propres et respiration avant le master final.
