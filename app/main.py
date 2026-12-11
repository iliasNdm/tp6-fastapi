from fastapi import FastAPI

from app.config import APP_NAME, ENVIRONMENT

# Le titre vient de APP_NAME : il change quand Terraform modifie la ConfigMap (partie 8.3)
app = FastAPI(title=APP_NAME)


@app.get("/")
def root():
    return {"message": "the server is now active"}


@app.get("/health")
def health():
    return {"ok": True}


@app.get("/info")
def info():
    return {"app_name": APP_NAME, "environment": ENVIRONMENT}


@app.get("/medicine")
def medicine():
    return {"medicines": ["Paracetamol", "Ibuprofen", "Amoxicillin"]}
    
