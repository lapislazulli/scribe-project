import os
from groq import Groq
from src.config import GROQ_API_KEY, STT_MODEL


def transcrire_audio(chemin_fichier):
    """
    Transcrit un fichier audio en texte via le modèle STT de Groq.

    Args:
        chemin_fichier: chemin vers le fichier audio (mp3, wav, m4a, etc.)

    Returns:
        Le texte de la transcription.

    Raises:
        FileNotFoundError: si le fichier audio n'existe pas.
        RuntimeError: si l'API renvoie une erreur.
    """
    if not os.path.isfile(chemin_fichier):
        raise FileNotFoundError(f"Fichier introuvable : {chemin_fichier}")

    client = Groq(api_key=GROQ_API_KEY)

    try:
        with open(chemin_fichier, "rb") as audio_file:
            transcription = client.audio.transcriptions.create(
                model=STT_MODEL,
                file=audio_file,
                language="fr",
            )
    except Exception as e:
        raise RuntimeError(f"Erreur lors de la transcription : {e}")

    return transcription.text
