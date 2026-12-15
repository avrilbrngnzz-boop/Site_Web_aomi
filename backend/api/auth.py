import os
from dotenv import load_dotenv
from supabase import create_client

load_dotenv()
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    raise RuntimeError("SUPABASE_URL ou SUPABASE_KEY introuvable : vérifiez le fichier .env à la racine du projet")

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

def inscription(email, mot_de_passe):
    return supabase.auth.sign_up({"email": email, "password": mot_de_passe})

def connexion(email, mot_de_passe):
    return supabase.auth.sign_in_with_password({"email": email, "password": mot_de_passe})

def deconnexion():
    supabase.auth.sign_out()

def utilisateur_connecte():
    return supabase.auth.get_user()