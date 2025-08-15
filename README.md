# SmartphonePrice (Render Fix)
Projet fullstack prêt pour Render : FastAPI (backend) + frontend statique.

## Lancement local
```bash
python -m venv venv
# Windows: venv\Scripts\activate
source venv/bin/activate
pip install -r requirements.txt
uvicorn app:app --reload --host 0.0.0.0 --port 8000
```
Ouvre http://127.0.0.1:8000/

## Déploiement Render (sans Docker)
- Build command:
```
pip install -r requirements.txt
```
- Start command:
```
uvicorn app:app --host 0.0.0.0 --port $PORT
```
Le frontend est servi par FastAPI à la racine.
