# fastapi-app – TP6 Déploiement continu sur OpenShift

API FastAPI minimale, déployée automatiquement à chaque `git push` sur `main` :
CI (lint, tests, build Docker, validation Terraform et Kubernetes), puis CD
(image sur Docker Hub → ConfigMap par Terraform → déploiement sur OpenShift).

## Lancer en local

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
# http://localhost:8000/  et  http://localhost:8000/docs
```

## Tests

```bash
pip install pytest httpx
pytest -v
```

## Routes

| Route | Réponse |
|---|---|
| `/` | `{"message": "the server is now active"}` |
| `/health` | `{"ok": true}` |
| `/info` | nom de l'application et environnement (lus dans la ConfigMap) |
| `/docs` | documentation Swagger, titre = `APP_NAME` |

Voir `TP6_GUIDE.md` pour le déroulé du TP.
