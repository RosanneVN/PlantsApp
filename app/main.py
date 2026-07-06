import os
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from app.core.limiter import limiter
from app.middleware.cors import setup_cors
from app.routes import plants, weather, auth
from app.database import engine, migrate_database
from sqlmodel import SQLModel

app = FastAPI(title="Plants App API")

# Rate limiter
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# CORS
setup_cors(app)

# Static files (uploads)
os.makedirs("app/uploads", exist_ok=True)
app.mount("/app/uploads", StaticFiles(directory="app/uploads"), name="uploads")

# Database startup
@app.on_event("startup")
def on_startup():
    migrate_database()
    SQLModel.metadata.create_all(engine)

# Routes
app.include_router(auth.router)
app.include_router(plants.router)
app.include_router(weather.router)


@app.get("/")
def read_root():
    return {
        "message": "Bienvenido al Asistente de Cuidado de Plantas",
        "docs": "/docs",
    }
