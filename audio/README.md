# Pipeline audio — Pocket TTS

La génération audio est locale. Remotion consomme ensuite les WAV produits ; aucun service TTS distant propriétaire n'est requis.

## Architecture et isolation Python

Le pipeline reprend le modèle utilisé dans YoutubeExperimentalContent :
- Pocket TTS est lancé via sa CLI officielle, pas importé dans le processus Python du projet.
- `uvx --python 3.14` crée/réutilise un environnement isolé, indépendant du `.venv` de 3DVid.
- `tokenizers==0.23.3` est explicitement imposé à cet environnement isolé pour éviter la régression d'API.
- Le script d'orchestration n'utilise que la bibliothèque standard Python (`wave`, `json`, `subprocess`) ; il ne charge ni Torch ni Pocket TTS dans l'environnement du projet.

## Pré-requis

- Python 3.14 disponible via uv
- uv / uvx dans le PATH
- Node.js 20+ et pnpm

## Installation

Depuis la racine :

```bash
pnpm install
uv sync
```

`uv sync` installe uniquement les outils de génération des assets 3D. Il n'installe pas Pocket TTS dans le `.venv` du projet. La première génération audio télécharge Pocket TTS et son modèle dans le cache uv isolé.

## Génération

```bash
pnpm audio:all
# ou un épisode
pnpm audio:chronos
pnpm audio:pendules
pnpm audio:cyber
pnpm audio:solstice
```

Chaque segment est généré séparément avec la voix anglaise `alba`, puis assemblé selon les `start_frame` à 60 fps. Les fichiers audio doivent être mono, PCM16, 24 kHz. Le script vérifie le format, les chevauchements et la limite de 15 secondes avant de remplacer les sorties.

Fichiers produits :
- `public/audio/generated/<episode>.wav`
- `public/audio/generated/<episode>.manifest.json`

Les WAV sont des artefacts locaux ignorés par Git. Les manifestes conservent le texte, les timecodes et la durée réellement mesurée.

## Environnement virtuel

Aucune activation manuelle de `.venv` n'est nécessaire. Les commandes audio utilisent `uv run --no-project --python 3.14` pour exécuter l'orchestrateur hors de l'environnement du projet, puis `uvx` pour isoler Pocket TTS.

Si un ancien environnement est activé dans Git Bash, quitte-le avec :

```bash
deactivate
```

Cela désactive seulement l'environnement du terminal courant ; cela ne supprime aucun fichier.

## Personnaliser la voix

Vous pouvez fournir une voix/conditionnement compatible avec Pocket TTS via `--voice`. Pour le clonage vocal, utilisez uniquement un enregistrement dont vous détenez les droits et le consentement explicite de la personne.

```bash
uvx --python 3.14 --with tokenizers==0.23.3 pocket-tts generate --text "Your narration." --voice alba --output-path public/audio/generated/test.wav
```

## Direction éditoriale et QA

Les segments sont des unités de retake. Les `start_frame` sont des points d'entrée, pas des durées imposées : la durée réelle est mesurée après génération et reportée dans le manifeste. Une narration qui chevauche le segment suivant ou dépasse 15 secondes est rejetée ; aucun time-stretch automatique n'est appliqué.

Écoutez chaque WAV, vérifiez la prononciation, le rythme, les respirations et la synchronisation dans le rendu Remotion avant publication.
