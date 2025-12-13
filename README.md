# Dossier médical pour animaux

Application full‑stack (Django + React) pour gérer les dossiers médicaux des animaux : création de dossiers, consultations, prescriptions, export PDF et gestion des rôles (admin, vétérinaire, assistant).

## Prérequis

- Git
- Python 3.10+ (testé en 3.12)
- Node.js 20+ et npm (react-router-dom v7 l’exige)
- Accès internet pour installer les dépendances

## Structure du dépôt

- `backend/` : projet Django (API, PDF, rôles)
- `frontend/` : application React (pages dossier, consultation, admin)
- `requirements.txt` : dépendances Python (inclut reportlab pour PDF)
- `.gitlab-ci.yml` : CI

---

## Installation rapide

```bash
git clone <repo>
cd dossier-medical-pour-animaux
```

### Backend (Django)

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r ../requirements.txt

python manage.py migrate

python manage.py createsuperuser

python manage.py runserver  
```

Tests backend :

```bash
cd backend
python manage.py test
```

### Frontend (React)

```bash
cd frontend
npm install   
npm start    
```

Tests frontend :

```bash
cd frontend
CI=true npm test -- --runInBand --watch=false
```

---

## Notes supplémentaires

- PDF : l’export s’appuie sur `reportlab` (inclus dans `requirements.txt`).
- CI : le pipeline GitLab exécute les tests backend et frontend (Node 20). Assurez‑vous que `package-lock.json` reste synchronisé après `npm install`.
