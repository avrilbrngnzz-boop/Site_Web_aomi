import os
from dotenv import load_dotenv
from supabase import Client, ClientOptions, create_client

load_dotenv()
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    raise RuntimeError("SUPABASE_URL ou SUPABASE_KEY introuvable : vérifiez le fichier .env à la racine du projet")


def _nouveau_client() -> Client:
    """Un client neuf à chaque appel : aucune session n'est gardée ni partagée entre deux personnes."""
    return create_client(
        SUPABASE_URL,
        SUPABASE_KEY,
        options=ClientOptions(auto_refresh_token=False, persist_session=False),
    )


def inscription(email, mot_de_passe, nom):
    """Crée le compte Supabase Auth. La ligne utilisateur est créée par le trigger trg_creer_utilisateur."""
    return _nouveau_client().auth.sign_up({
        "email": email,
        "password": mot_de_passe,
        "options": {"data": {"nom": nom}},
    })


def connexion(email, mot_de_passe):
    """Renvoie la session. session.access_token est le jeton qui identifie la personne : c'est lui qu'il faut garder."""
    return _nouveau_client().auth.sign_in_with_password({"email": email, "password": mot_de_passe}).session


def utilisateur_connecte(jeton):
    """Renvoie l'utilisateur à qui appartient le jeton. Lève AuthError si le jeton est invalide ou expiré."""
    reponse = _nouveau_client().auth.get_user(jeton)
    return reponse.user if reponse else None


def deconnexion(jeton):
    """Ferme uniquement la session liée à ce jeton (les autres appareils restent connectés)."""
    _nouveau_client().auth.admin.sign_out(jeton, scope="local")