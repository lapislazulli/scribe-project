import sys
import os
import json
from datetime import datetime

# Ajouter le dossier parent au path pour les imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.config import check_config
from src.transcription import transcrire_audio
from src.summary import generer_compte_rendu
from src.moderation import verifier_injection


def sauvegarder_markdown(compte_rendu, dossier_output="output"):
    """Sauvegarde le compte rendu dans un fichier Markdown daté."""
    os.makedirs(dossier_output, exist_ok=True)

    date_str = datetime.now().strftime("%Y-%m-%d_%H%M%S")
    nom_fichier = f"compte_rendu_{date_str}.md"
    chemin = os.path.join(dossier_output, nom_fichier)

    with open(chemin, "w", encoding="utf-8") as f:
        f.write(f"# {compte_rendu['titre']}\n\n")
        f.write(f"## Résumé\n\n{compte_rendu['resume']}\n\n")

        f.write("## Points clés\n\n")
        for point in compte_rendu["points_cles"]:
            f.write(f"- {point}\n")
        f.write("\n")

        if compte_rendu.get("decisions"):
            f.write("## Décisions\n\n")
            for decision in compte_rendu["decisions"]:
                f.write(f"- {decision}\n")
            f.write("\n")

        if compte_rendu.get("actions"):
            f.write("## Actions\n\n")
            for action in compte_rendu["actions"]:
                f.write(f"- {action}\n")
            f.write("\n")

    return chemin


def afficher_compte_rendu(compte_rendu):
    """Affiche le compte rendu de façon lisible dans le terminal."""
    print(f"\n{'='*60}")
    print(f"  {compte_rendu['titre']}")
    print(f"{'='*60}\n")

    print("Résumé :")
    print(f"  {compte_rendu['resume']}\n")

    print("Points clés :")
    for point in compte_rendu["points_cles"]:
        print(f"  • {point}")
    print()

    if compte_rendu.get("decisions"):
        print("Décisions :")
        for d in compte_rendu["decisions"]:
            print(f"  ✓ {d}")
        print()

    if compte_rendu.get("actions"):
        print("Actions :")
        for a in compte_rendu["actions"]:
            print(f"  → {a}")
        print()


def main():
    if len(sys.argv) < 2:
        print("Usage : python src/main.py <fichier_audio>")
        print("Exemple : python src/main.py audio_samples/reunion.mp3")
        sys.exit(1)

    chemin_audio = sys.argv[1]

    # Vérifier la config avant de commencer
    check_config()

    # Vérifier que le fichier existe tôt pour éviter une attente inutile
    if not os.path.isfile(chemin_audio):
        print(f"Erreur : fichier introuvable → {chemin_audio}")
        sys.exit(1)

    # Étape 1 : Transcription
    print("[1/2] Transcription en cours...")
    try:
        texte = transcrire_audio(chemin_audio)
    except FileNotFoundError as e:
        print(f"Erreur : {e}")
        sys.exit(1)
    except RuntimeError as e:
        print(f"Erreur : {e}")
        sys.exit(1)

    print(f"      Transcription terminée ({len(texte.split())} mots)")

    # Vérification de modération
    print("      Vérification de sécurité...")
    est_injection, raison = verifier_injection(texte)
    if est_injection:
        print(f"\nContenu rejeté par le modérateur : {raison}")
        print("Le fichier audio semble contenir une tentative de détournement.")
        sys.exit(1)

    # Étape 2 : Génération du compte rendu
    print("[2/2] Rédaction du compte rendu...")
    try:
        compte_rendu = generer_compte_rendu(texte)
    except (ValueError, RuntimeError) as e:
        print(f"Erreur : {e}")
        sys.exit(1)

    # Affichage
    afficher_compte_rendu(compte_rendu)

    # Sauvegarde
    chemin_md = sauvegarder_markdown(compte_rendu)
    print(f"Compte rendu sauvegardé dans : {chemin_md}")


if __name__ == "__main__":
    main()
