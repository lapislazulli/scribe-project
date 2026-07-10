# Scribe

Outil en ligne de commande qui transforme un enregistrement audio en compte rendu structuré.

## Fonctionnement

1. L'utilisateur fournit un fichier audio (mp3, wav, m4a...)
2. Un modèle Speech-to-Text (Groq) transcrit l'audio en texte brut
3. Un LLM reformule le texte en compte rendu : titre, résumé, points clés, décisions, actions

## Installation

```bash
# Cloner le dépôt
git clone <url-du-depot>
cd scribe

# Créer un environnement virtuel
python3 -m venv venv
source venv/bin/activate

# Installer les dépendances
pip install -r requirements.txt

# Configurer la clé API
cp .env.example .env
# Éditer .env et ajouter votre clé Groq
```

## Utilisation

```bash
python src/main.py audio_samples/sample.mp4
```

Exemple de sortie :

```
[1/2] Transcription en cours...
      Transcription terminée (142 mots)
[2/2] Rédaction du compte rendu...

============================================================
  Réunion planning sprint 12
============================================================

Résumé :
  L'équipe a discuté des priorités du sprint 12...

Points clés :
  • Le déploiement est prévu pour vendredi
  • Le bug #234 est critique et doit être traité en priorité

Décisions :
  ✓ On reporte la feature notifications à sprint 13

Actions :
  → Marc doit corriger le bug #234 avant mercredi

Compte rendu sauvegardé dans : output/compte_rendu_2026-01-15_143022.md
```

Le compte rendu est affiché dans le terminal et sauvegardé dans un fichier Markdown daté dans le dossier `output/`.

## Formats audio supportés

L'API Groq accepte : mp3, mp4, m4a, wav, webm, mpeg, mpga, ogg, flac. Taille max : 25 Mo.
Un fichier d'exemple est fourni dans `audio_samples/sample.mp4`.

## Modération

Scribe intègre un agent de modération qui vérifie la transcription avant de la passer au LLM. Si le texte contient une tentative de prompt injection (instructions visant à détourner le modèle), le traitement est interrompu et un message d'erreur est affiché. Ça évite qu'un audio malveillant puisse manipuler la sortie du compte rendu.

## Choix des modèles (Q2)

- **STT** : `whisper-large-v3-turbo` — bon compromis entre qualité de transcription et rapidité. Groq propose aussi whisper-large-v3 (plus lent, légèrement meilleur sur certaines langues) mais la version turbo suffit largement pour du français parlé courant. Gratuit sur Groq.
- **LLM** : `llama-3.3-70b-versatile` — modèle généraliste performant, bonne compréhension du français, capable de suivre des consignes de formatage strictes. Gratuit dans les limites de l'API Groq.

## Réponses aux questions de réflexion

### Q1 : Pourquoi le .gitignore doit exister avant d'écrire du code manipulant des secrets ?

Parce que si on crée le fichier .env avec la clé API avant d'avoir un .gitignore qui l'exclut, un simple `git add .` suffit à tracker le fichier. Même si on le supprime ensuite, la clé reste dans l'historique Git pour toujours (il faudrait réécrire l'historique avec filter-branch ou BFG, ce qui est pénible et risqué sur un dépôt partagé). Le .gitignore en amont empêche tout accident.

### Q3 : Que renvoie l'API STT en plus du texte ?

L'API renvoie la langue détectée, et si on passe `response_format=verbose_json`, on obtient aussi les segments avec timestamps (début/fin de chaque phrase). Ça pourrait servir pour une future feature de navigation temporelle dans l'audio ou de sous-titrage.

### Q4 : Quelle température pour le compte rendu ?

On utilise une température de 0.2. L'objectif est de reformuler fidèlement, pas d'être créatif. Une température basse réduit l'aléatoire et évite que le LLM invente des décisions ou des actions qui n'existent pas dans l'audio. On ne met pas 0 pour garder un minimum de fluidité dans la rédaction.

### Q5 : Prompt système et tokens en cache

Le prompt système est identique à chaque requête. Groq (et les providers LLM en général) peuvent mettre en cache le préfixe commun des requêtes (prefix caching). Ça veut dire que les tokens du prompt système ne sont pas recalculés à chaque appel, ce qui réduit la latence et potentiellement le coût. C'est pour ça qu'on le garde stable et qu'on le met au début du message.
