import os

# Valeurs fournies par la ConfigMap "fastapi-config" (créée par Terraform),
# chargée dans le pod via envFrom. Valeurs par défaut pour le poste local et la CI.
APP_NAME = os.getenv("APP_NAME", "fastapi-starter")
ENVIRONMENT = os.getenv("ENVIRONMENT", "local")
