# Base de données AOMI

Base **PostgreSQL** hébergée sur **Supabase**, utilisée depuis le backend **Python** (SQLAlchemy + psycopg 3). Les comptes (email, mot de passe, confirmation) sont gérés par **Supabase Auth**.

## Modèle

| MCD | MLD |
|---|---|
| ![MCD](../../docs/aomi_mcd.png) | ![MLD](../../docs/aomi_mld.png) |

Ces deux schémas sont la référence du modèle.

## Tables

| Table | Contenu |
|---|---|
| `utilisateur` | Profil du client (nom, email, rôle), relié à son compte Supabase Auth par `auth_user_id`. Aucun mot de passe : Supabase Auth s'en charge |
| `tentative_connexion` | Historique des connexions, pour limiter les essais |
| `categorie` | Catégories de vêtements |
| `produit` | Vêtements : nom, description, image, prix, catégorie |
| `variante` | Un produit dans une taille, avec son stock |
| `favori` | Produits ajoutés en favori |
| `panier_article` | Contenu du panier |
| `commande` | Commandes, leur statut (`en_attente`, `payee`, `expediee`, `livree`, `annulee`) et les points de fidélité utilisés |
| `ligne_commande` | Articles d'une commande, avec le prix payé |
| `avis` | Note (1 à 5) et commentaire, un seul par produit et par personne |
| `message_contact` | Messages du formulaire de contact |
| `carte_fidelite` | Carte de fidélité d'un client et son solde de points (`points_accumules`) |
| `mouvement_points` | Historique des points : gain, utilisation, annulation, ajustement |

La base refuse d'elle-même les prix à 0, les stocks négatifs, les soldes de points négatifs, les emails en double et les tailles hors de la liste `XS`, `S`, `M`, `L`, `XL`, `XXL`, `UNIQUE` (en majuscules).

La ligne `utilisateur` se crée toute seule : à chaque inscription dans Supabase Auth, le trigger `trg_creer_utilisateur` l'ajoute avec le nom donné à l'inscription (à défaut, la partie de l'email avant le `@`). Ne jamais créer de ligne `utilisateur` à la main.

Le solde d'une carte se met à jour tout seul : chaque ligne ajoutée dans `mouvement_points` modifie `points_accumules` (trigger `trg_maj_solde_points`). Ne jamais modifier le solde à la main, ni modifier ou supprimer un mouvement : pour corriger, ajouter un mouvement `ajustement`.

## Rôles

| Rôle | Accès |
|---|---|
| `postgres` | Administrateur du projet Supabase. Sert uniquement à installer la base. |
| `aomi_dev` | L'équipe : tous les droits sur les tables d'AOMI.|
| `aomi_user` | Les clients du site. Droits à définir « À faire ». |

Les comptes personnels ne sont pas dans les fichiers du projet : ils sont créés directement dans Supabase.

## Fichiers

Dans `backend/base_de_donnee/`, à exécuter dans cet ordre :

| Fichier | Rôle |
|---|---|
| `00_roles.sql` | Crée les rôles `aomi_dev` et `aomi_user` |
| `01_schema.sql` | Crée les tables et le trigger des points de fidélité |
| `02_indexes.sql` | Crée les index |
| `03_views.sql` | Vues pour le site — **à finaliser avec `aomi_user`** |
| `04_security.sql` | Active le RLS et ferme l'API publique de Supabase |
| `05_auth_supabase.sql` | Relie `utilisateur` aux comptes Supabase Auth (`auth.users`) |
| `06_inscription_utilisateur.sql` | Crée automatiquement la ligne `utilisateur` à chaque inscription |

Les fichiers 01 à 04 commencent par `SET ROLE aomi_dev;` (avec le point-virgule) pour que les objets créés appartiennent à `aomi_dev`. Le fichier 05 commence au contraire par `RESET ROLE;` : seul `postgres` peut créer un lien vers le schéma `auth` de Supabase. Le fichier 06 crée sa fonction en tant que `aomi_dev`, puis repasse en `postgres` pour poser le trigger sur `auth.users`.

## Installation

### 1. Créer le projet Supabase

À la création du projet : désactiver **Enable Data API** et **Automatically expose new tables**, activer **Enable automatic RLS**. Garder le mot de passe de la base dans un gestionnaire de mots de passe, jamais dans un `.env`.

### 2. Exécuter les scripts

Dans **SQL Editor**, pour chaque fichier dans l'ordre : nouvelle requête, coller le contenu, **Run**, attendre « Success » avant de passer au suivant.

### 3. Vérifier

```sql
SELECT 'tables' AS element, count(*) AS nb, 13 AS attendu
FROM pg_tables WHERE schemaname = 'public' AND tableowner = 'aomi_dev'
UNION ALL
SELECT 'index', count(*), 10
FROM pg_indexes WHERE schemaname = 'public' AND indexname LIKE 'idx_%'
UNION ALL
SELECT 'tables avec RLS', count(*), 13
FROM pg_tables WHERE schemaname = 'public' AND rowsecurity
UNION ALL
SELECT 'lien auth.users', count(*), 1
FROM pg_constraint WHERE conname = 'utilisateur_auth_user_id_fkey'
UNION ALL
SELECT 'trigger inscription', count(*), 1
FROM pg_trigger WHERE tgname = 'trg_creer_utilisateur';
```

Chaque ligne doit avoir `nb` égal à `attendu`.

## Comptes développeur

La personne qui administre la base crée chaque compte dans SQL Editor, puis supprime la requête (Supabase garde l'historique) :

```sql
CREATE ROLE <prenom> LOGIN PASSWORD '<mot de passe temporaire>' IN ROLE aomi_dev;
```

Chacune remplace ensuite le mot de passe temporaire par le sien. L'adresse se trouve dans Supabase → **Connect** → **Direct** → méthode **Session pooler** : remplacer `postgres.` par `<prenom>.` et retirer `:[YOUR-PASSWORD]`.

**WSL (Ubuntu)**

```bash
sudo apt install -y postgresql-client
psql "postgresql://<prenom>.<ref>@<hote>:5432/postgres?sslmode=require"
```

**Windows (PowerShell)** — installer les *Command Line Tools* de PostgreSQL, puis :

```powershell
& "C:\Program Files\PostgreSQL\18\bin\psql.exe" "postgresql://<prenom>.<ref>@<hote>:5432/postgres?sslmode=require"
```

Une fois connectée : `\password`, puis `\q`.


## Connexion depuis Python

### Configuration

Copier le modèle puis renseigner ses propres valeurs :

```bash
cp .env.example .env              # WSL
Copy-Item .env.example .env       # Windows
```

```
URL_BASE=postgresql://<prenom>.<ref>:<mot de passe>@<hote>:5432/postgres
SUPABASE_URL=https://<ref>.supabase.co
SUPABASE_KEY=<clé publishable>
```

Si le mot de passe contient `@ : / # ?`, il faut l'encoder (`@` devient `%40`).

`SUPABASE_KEY` est la clé **publishable** (`sb_publishable_...`), dans Supabase → **Project Settings** → **API Keys**. Jamais la clé secrète (`sb_secret_...`) ni `service_role` : elles ignorent toutes les règles de sécurité.

### Test

**WSL**

```bash
cd ~/Site_Web_aomi
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cd backend && python connexion_test.py
```

**Windows**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
cd backend; python connexion_test.py
```

Résultat attendu :

```
Connectée en tant que : <prenom>
Tables AOMI           : 13
Connexion OK
```

La connexion est gérée par `backend/api/db.py` : il lit `URL_BASE` dans le `.env`, crée le moteur SQLAlchemy et fournit `get_db()`, qui ouvre une session et la ferme après usage.

### Authentification

`backend/api/auth.py` gère l'inscription, la connexion et la déconnexion avec Supabase Auth. Il ne garde **aucune session** : chaque appel crée un client neuf, pour que deux personnes connectées en même temps ne se mélangent jamais.

| Fonction | Rôle |
|---|---|
| `inscription(email, mot_de_passe, nom)` | Crée le compte ; la ligne `utilisateur` est créée par le trigger |
| `connexion(email, mot_de_passe)` | Renvoie la session : `session.access_token` est le jeton qui identifie la personne, c'est lui qu'il faut garder |
| `utilisateur_connecte(jeton)` | Renvoie l'utilisateur à qui appartient le jeton |
| `deconnexion(jeton)` | Ferme la session de ce jeton, sur cet appareil uniquement |

Un jeton reste valable jusqu'à son expiration (1 h par défaut), même après la déconnexion : il faut donc aussi l'oublier côté navigateur.

Pour essayer, depuis `backend/` :

```bash
python essai_auth.py inscription prenom@exemple.fr --nom Prénom
python essai_auth.py connexion prenom@exemple.fr
```

Le mot de passe est demandé au clavier et ne s'affiche pas. Après l'inscription, il faut cliquer sur le lien reçu par email avant de pouvoir se connecter.

Résultat attendu à la connexion :

```
Connexion réussie : prenom@exemple.fr
Profil AOMI      : n°<id>, <nom>
Déconnexion réussie.
```

## Problèmes fréquents

| Erreur | Cause |
|---|---|
| `syntax error at or near "CREATE"` | Point-virgule manquant sur la ligne précédente |
| `permission denied for schema auth` | `05_auth_supabase.sql` exécuté en tant que `aomi_dev` : vérifier qu'il commence par `RESET ROLE;` |
| Colonne absente dans Supabase après une modification de `01_schema.sql` | `CREATE TABLE IF NOT EXISTS` ne modifie jamais une table qui existe déjà : lancer aussi un `ALTER TABLE` dans SQL Editor |
| `password authentication failed` | Mot de passe ou nom `<prenom>.<ref>` incorrect |
| `Tenant or user not found` | Référence du projet incorrecte |
| `Connection timed out` | Connexion directe utilisée au lieu du Session pooler |
| `URL_BASE introuvable` ou `SUPABASE_URL ou SUPABASE_KEY introuvable` | `.env` absent ou incomplet : il doit être à la racine du projet |
| `No module named 'api'` | Les scripts doivent être lancés depuis `backend/` |
| `Échec : Email not confirmed` | Cliquer d'abord sur le lien reçu par email |
| `Échec : Invalid login credentials` | Email ou mot de passe incorrect |
| `Échec : Database error saving new user` | Le trigger n'a pas pu créer la ligne `utilisateur` (par exemple : email déjà présent dans `utilisateur`) |
| `Profil AOMI : AUCUN` | `06_inscription_utilisateur.sql` n'a pas été exécuté : le lancer, il rattrape aussi les comptes déjà inscrits |
| `Activate.ps1` bloqué (Windows) | Utiliser `.venv\Scripts\activate.bat` dans cmd |
| Projet Supabase injoignable | Projet mis en pause (offre gratuite) : **Restore** dans le tableau de bord |

## À faire

- [ ] Vues client (`03_views.sql`) et droits de `aomi_user`
- [ ] Fonctions d'écriture pour `aomi_user` (panier, commande, avis)
- [ ] `seed.sql` avec des données de test