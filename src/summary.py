import os
import json
from groq import Groq
from src.config import GROQ_API_KEY, LLM_MODEL, LLM_TEMPERATURE

# Charger le prompt système depuis le fichier texte
PROMPTS_DIR = os.path.join(os.path.dirname(__file__), "..", "prompts")
SUMMARY_PROMPT_PATH = os.path.join(PROMPTS_DIR, "summary_system.txt")


def _charger_prompt_systeme():
    """Charge le prompt système depuis le fichier dédié."""
    with open(SUMMARY_PROMPT_PATH, "r", encoding="utf-8") as f:
        return f.read()


def generer_compte_rendu(transcription):
    """
    Génère un compte rendu structuré à partir d'une transcription.

    Args:
        transcription: le texte brut issu de la transcription audio.

    Returns:
        Un dictionnaire avec les clés titre, resume, points_cles, decisions, actions.

    Raises:
        RuntimeError: si l'API échoue ou si le JSON retourné est invalide.
    """
    if not transcription or not transcription.strip():
        raise ValueError("La transcription est vide, rien à résumer.")

    client = Groq(api_key=GROQ_API_KEY)
    prompt_systeme = _charger_prompt_systeme()

    try:
        reponse = client.chat.completions.create(
            model=LLM_MODEL,
            messages=[
                {"role": "system", "content": prompt_systeme},
                {"role": "user", "content": transcription},
            ],
            temperature=LLM_TEMPERATURE,
        )
    except Exception as e:
        raise RuntimeError(f"Erreur lors de l'appel au LLM : {e}")

    contenu = reponse.choices[0].message.content

    # Parser le JSON retourné par le modèle
    try:
        compte_rendu = json.loads(contenu)
    except json.JSONDecodeError:
        raise RuntimeError(
            f"Le LLM n'a pas retourné un JSON valide. Réponse brute :\n{contenu}"
        )

    return compte_rendu
