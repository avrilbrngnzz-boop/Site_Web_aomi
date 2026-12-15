"""Essai manuel de l'authentification Supabase.
"""
import argparse
from getpass import getpass

from supabase import AuthError

from api.auth import connexion, deconnexion, inscription


def main():
    parser = argparse.ArgumentParser(description="Essai de l'authentification Supabase")
    parser.add_argument("action", choices=["inscription", "connexion"])
    parser.add_argument("email")
    args = parser.parse_args()
    mot_de_passe = getpass("Mot de passe : ")

    try:
        if args.action == "inscription":
            inscription(args.email, mot_de_passe)
            print("Inscription envoyée : clique sur le lien reçu par email.")
        else:
            reponse = connexion(args.email, mot_de_passe)
            print("Connexion réussie :", reponse.user.email)
            deconnexion()
            print("Déconnexion réussie.")
    except AuthError as erreur:
        print("Échec :", erreur.message)


if __name__ == "__main__":
    main()