import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.routes import plants, weather
from app.database import engine, migrate_database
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

# --- MIDDLEWARE DE CORS ---
# Permite que el frontend se comunique con el backend sin problemas de origen cruzado
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- ARCHIVOS ESTÁTICOS ---
# Esto sirve las fotos de las plantas subidas en el servidor
os.makedirs("app/uploads", exist_ok=True)
app.mount("/app/uploads", StaticFiles(directory="app/uploads"), name="uploads")

# --- CONEXIÓN A LA BASE DE DATOS ---
# Esto crea las tablas automáticamente al iniciar la app si no existen
@app.on_event("startup")
def on_startup():
    migrate_database()  # Agregar columnas faltantes primero
    SQLModel.metadata.create_all(engine)  # Crear tablas nuevas después

# --- REGISTRO DE RUTAS (Los Pasillos) ---
# Aquí conectamos los archivos externos al flujo principal
app.include_router(plants.router)
app.include_router(weather.router)

@app.get("/")
def read_root():
    return {
        "message": "Bienvenido al Asistente de Cuidado de Plantas",
        "docs": "/docs" # Sugerimos ir a la documentación automática
    }
