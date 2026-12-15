-- 1. La fonction appartient à aomi_dev, comme les tables.
SET ROLE aomi_dev;

CREATE OR REPLACE FUNCTION public.creer_utilisateur() RETURNS trigger
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = ''
AS $$
BEGIN
    INSERT INTO public.utilisateur (nom, email, auth_user_id)
    VALUES (
        left(coalesce(nullif(trim(NEW.raw_user_meta_data ->> 'nom'), ''), split_part(NEW.email, '@', 1)), 50),
        NEW.email,
        NEW.id
    );
    RETURN NEW;
END;
$$;

REVOKE ALL ON FUNCTION public.creer_utilisateur() FROM PUBLIC, anon, authenticated;

-- 2. Le trigger sur auth.users doit être créé par postgres.
RESET ROLE;

CREATE OR REPLACE TRIGGER trg_creer_utilisateur
AFTER INSERT ON auth.users
FOR EACH ROW EXECUTE FUNCTION public.creer_utilisateur();

-- 3. Rattrapage : crée la ligne utilisateur des comptes déjà inscrits (sans effet s'il n'y en a pas).
INSERT INTO public.utilisateur (nom, email, auth_user_id)
SELECT left(coalesce(nullif(trim(u.raw_user_meta_data ->> 'nom'), ''), split_part(u.email, '@', 1)), 50), u.email, u.id
FROM auth.users u
WHERE NOT EXISTS (SELECT 1 FROM public.utilisateur p WHERE p.auth_user_id = u.id);