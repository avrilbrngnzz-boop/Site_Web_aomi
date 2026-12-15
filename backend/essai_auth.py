"""Essai manuel de l'authentification Supabase.

À lancer depuis backend/ :
    python essai_auth.py inscription prenom@exemple.fr --nom Prénom
    python essai_auth.py connexion prenom@exemple.fr
Le mot de passe est demandé au clavier et ne s'affiche pas.
"""
import argparse
from getpass import getpass

from sqlalchemy import text
from supabase import AuthError

from api.auth import connexion, deconnexion, inscription, utilisateur_connecte
from api.db import engine


def profil_aomi(auth_user_id):
    """Cherche la ligne utilisateur reliée au compte Supabase Auth."""
    with engine.connect() as conn:
        return conn.execute(
            text("SELECT id_utilisateur, nom FROM utilisateur WHERE auth_user_id = CAST(:id AS uuid)"),
            {"id": str(auth_user_id)},
        ).first()


def main():
    parser = argparse.ArgumentParser(description="Essai de l'authentification Supabase")
    parser.add_argument("action", choices=["inscription", "connexion"])
    parser.add_argument("email")
    parser.add_argument("--nom", help="obligatoire pour l'inscription")
    args = parser.parse_args()
    if args.action == "inscription" and not args.nom:
        parser.error("--nom est obligatoire pour l'inscription")
    mot_de_passe = getpass("Mot de passe : ")

    try:
        if args.action == "inscription":
            inscription(args.email, mot_de_passe, args.nom)
            print("Inscription envoyée : clique sur le lien reçu par email.")
        else:
            session = connexion(args.email, mot_de_passe)
            utilisateur = utilisateur_connecte(session.access_token)
            print("Connexion réussie :", utilisateur.email)
            profil = profil_aomi(utilisateur.id)
            print("Profil AOMI      :", f"n°{profil.id_utilisateur}, {profil.nom}" if profil else "AUCUN (trigger absent ?)")
            deconnexion(session.access_token)
            print("Déconnexion réussie.")
    except AuthError as erreur:
        print("Échec :", erreur.message)


if __name__ == "__main__":
    main()