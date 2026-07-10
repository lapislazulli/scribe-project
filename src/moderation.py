import os
import json
from groq import Groq
from src.config import GROQ_API_KEY, LLM_MODEL

PROMPTS_DIR = os.path.join(os.path.dirname(__file__), "..", "prompts")
MODERATOR_PROMPT_PATH = os.path.join(PROMPTS_DIR, "moderator_system.txt")


def _charger_prompt_moderateur():
    """Charge le prompt du modérateur depuis le fichier dédié."""
    with open(MODERATOR_PROMPT_PATH, "r", encoding="utf-8") as f:
        return f.read()


def verifier_injection(transcription):
    """
    Vérifie si la transcription contient une tentative de prompt injection.

    Args:
        transcription: le texte brut de la transcription.

    Returns:
        Un tuple (est_injection, raison).
        est_injection est True si une injection est détectée.
        raison explique ce qui a été trouvé (vide si pas d'injection).
    """
    client = Groq(api_key=GROQ_API_KEY)
    prompt_moderateur = _charger_prompt_moderateur()

    try:
        reponse = client.chat.completions.create(
            model=LLM_MODEL,
            messages=[
                {"role": "system", "content": prompt_moderateur},
                {"role": "user", "content": transcription},
            ],
            temperature=0.0,
        )
    except Exception as e:
        # En cas d'erreur de l'API, on laisse passer (fail-open)
        # pour ne pas bloquer le workflow principal
        print(f"Avertissement : modération indisponible ({e})")
        return False, ""

    contenu = reponse.choices[0].message.content

    try:
        resultat = json.loads(contenu)
        est_injection = resultat.get("prompt_injection", False)
        raison = resultat.get("raison", "")
        return est_injection, raison
    except json.JSONDecodeError:
        # Si le modèle ne retourne pas du JSON valide, on laisse passer
        return False, ""
