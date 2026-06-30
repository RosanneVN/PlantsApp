import os
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from app.core.limiter import limiter
from app.routes import plants, weather, auth
from app.database import engine, migrate_database
from sqlmodel import SQLModel

from app.config import ALLOWED_ORIGINS

app = FastAPI(title="Plants App API")

# --- RATE LIMITER ---
# Limita requests por IP para proteger contra fuerza bruta.
# Cada endpoint puede definir su propio límite con @limiter.limit("N/minute")
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# --- MIDDLEWARE DE CORS ---
# Permite que el frontend se comunique con el backend sin problemas de origen cruzado.
# Si ALLOWED_ORIGINS incluye '*', allow_credentials debe manejarse con cuidado (o no usarse junto con '*').
is_wildcard = "*" in ALLOWED_ORIGINS

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=not is_wildcard,  # Seguridad: FastAPI fallará en CORS si es '*' y allow_credentials=True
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
app.include_router(auth.router)
app.include_router(plants.router)
app.include_router(weather.router)

@app.get("/")
def read_root():
    return {
        "message": "Bienvenido al Asistente de Cuidado de Plantas",
        "docs": "/docs" # Sugerimos ir a la documentación automática
    }
