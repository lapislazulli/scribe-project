import os
import sys
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# Modèles centralisés ici — un seul endroit à modifier
STT_MODEL = "whisper-large-v3-turbo"
LLM_MODEL = "llama-3.3-70b-versatile"

# Paramètres du LLM
LLM_TEMPERATURE = 0.2


def check_config():
    """Vérifie que la configuration est valide avant de lancer le programme."""
    if not GROQ_API_KEY:
        print("Erreur : la variable GROQ_API_KEY n'est pas définie.")
        print("Créez un fichier .env à la racine du projet avec votre clé Groq.")
        print("Voir .env.example pour le format attendu.")
        sys.exit(1)
