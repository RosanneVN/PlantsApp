import os
from fastapi import FastAPI
from app.routes import plants
from app.database import engine
from sqlmodel import SQLModel

# Cargar variables de entorno desde el archivo .env si existe
if os.path.exists(".env"):
    with open(".env", "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, val = line.split("=", 1)
                os.environ[key.strip()] = val.strip()

app = FastAPI(title="Plants App API")

# --- CONEXIÓN A LA BASE DE DATOS ---
# Esto crea las tablas automáticamente al iniciar la app si no existen
@app.on_event("startup")
def on_startup():
    SQLModel.metadata.create_all(engine)

# --- REGISTRO DE RUTAS (Los Pasillos) ---
# Aquí conectamos los archivos externos al flujo principal
app.include_router(plants.router)

@app.get("/")
def read_root():
    return {
        "message": "Bienvenido al Asistente de Cuidado de Plantas",
        "docs": "/docs" # Sugerimos ir a la documentación automática
    }
