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
        ValueError: si le format du fichier n'est pas supporté.
        RuntimeError: si l'API renvoie une erreur.
    """
    if not os.path.isfile(chemin_fichier):
        raise FileNotFoundError(f"Fichier introuvable : {chemin_fichier}")

    # Vérifier le format du fichier
    extensions_valides = (".mp3", ".mp4", ".m4a", ".wav", ".webm", ".mpeg", ".mpga", ".ogg", ".flac")
    if not chemin_fichier.lower().endswith(extensions_valides):
        raise ValueError(
            f"Format non supporté. Extensions acceptées : {', '.join(extensions_valides)}"
        )

    # Vérifier la taille (25 Mo max pour l'API Groq)
    taille_mo = os.path.getsize(chemin_fichier) / (1024 * 1024)
    if taille_mo > 25:
        raise ValueError(f"Fichier trop volumineux ({taille_mo:.1f} Mo). Maximum : 25 Mo.")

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
