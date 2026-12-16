RESET ROLE;
-- À exécuter SANS "SET ROLE aomi_dev", en fait seul postgres a le droit de créer une clé étrangère vers auth.users (schéma géré par Supabase)à exécuter une seule fois, après 04_security.sql.
ALTER TABLE public.utilisateur
    ADD CONSTRAINT utilisateur_auth_user_id_fkey
    FOREIGN KEY (auth_user_id) REFERENCES auth.users(id) ON DELETE CASCADE;