# Dossier médical pour animaux — Instructions d'installation et d'exécution

Ce dépôt contient une application full‑stack minimale (backend Django + frontend React) pour la gestion de dossiers médicaux d'animaux.

Ce README explique comment installer et lancer les parties backend et frontend en développement sur Linux (bash).

## Prérequis

- Git
- Python 3.10+
- Node.js 16+ et npm

## Structure importante du dépôt

- `backend/` — projet Django
- `backend/db.sqlite3` — base SQLite 
- `frontend/` — application React

---

## Backend — installation et exécution

1. Ouvrez un terminal et placez‑vous dans le dossier `backend`:

```bash
cd backend
```

2. Créer et activer un venv local

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
```

3. Installer les dépendances Python

```bash
pip install -r ../requirements.txt
```

4. Lancer le serveur de développement Django (port 8000 par défaut)

```bash
python manage.py runserver
```

Le backend sera accessible sur `http://127.0.0.1:8000/`.

---

## Frontend — installation et exécution

1. Ouvrez un terminal et placez‑vous dans le dossier `frontend`:

```bash
cd frontend
```

2. Installer les dépendances Node.js

```bash
npm install
```

3. Lancer le serveur de développement React

```bash
npm start
```

Le front sera accessible sur `http://localhost:3000/`.
