# Plants App API

API REST para asistente de cuidado de plantas. Permite registrar plantas, subir fotos y obtener un análisis de salud y recomendaciones de cuidado generado por IA, combinando datos meteorológicos del clima local.

## Tecnologías

- **FastAPI** — framework web
- **SQLModel / SQLAlchemy** — ORM y base de datos (SQLite)
- **OpenRouter (MiMo v2.5)** — análisis de imágenes de plantas con IA
- **Upstash Redis** — caché de datos meteorológicos
- **SlowAPI** — rate limiting para proteger endpoints sensibles
- **Pydantic** — validación de datos

## Ejecución

### Docker

La API está dockerizada y podés ejecutarla directamente con la imagen publicada:

### 1. Pull the Docker image

```bash
docker pull rosannevn/plants-api:latest
```

Si preferís correrla con Docker, este es el flujo recomendado para usar la imagen disponible.

### 1. Crear entorno virtual

```bash
python -m venv .venv
```

### 2. Activar el entorno virtual

```bash
# Windows (cmd)
.venv\Scripts\activate.bat

# Windows (PowerShell)
.venv\Scripts\Activate.ps1

# Linux / macOS
source .venv/bin/activate
```

### 3. Instalar dependencias

```bash
pip install fastapi uvicorn sqlmodel sqlalchemy pydantic pillow python-multipart httpx openai requests slowapi redis
```

### 4. Configurar variables de entorno

Crea un archivo `.env` en la raíz del proyecto con:

```env
OPENROUTER_API_KEY=tu-api-key-de-openrouter
OPENROUTER_MODEL=xiaomi/mimo-v2.5

REDIS_HOST=tu-host-redis
REDIS_PORT=6379
REDIS_USERNAME=default
REDIS_PASSWORD=tu-password-redis

SECRET_KEY=tu-clave-secreta
```

### 5. Ejecutar el servidor

```bash
uvicorn app.main:app --reload
```

La API estará disponible en `http://127.0.0.1:8000`. La documentación interactiva en `http://127.0.0.1:8000/docs`.

## Endpoints principales

### Autenticación (`/auth`)
| Método | Ruta | Descripción |
|--------|------|-------------|
| POST | `/auth/register` | Registrar usuario |
| POST | `/auth/token` | Iniciar sesión (login) |
| POST | `/auth/refresh` | Renovar access token |
| POST | `/auth/logout` | Cerrar sesión |
| GET | `/auth/me` | Obtener usuario actual |

### Plantas (`/plants`)
| Método | Ruta | Descripción |
|--------|------|-------------|
| POST | `/plants/` | Crear planta con foto (análisis IA) |
| GET | `/plants/` | Listar todas las plantas |
| GET | `/plants/{id}` | Obtener planta por ID |
| DELETE | `/plants/{id}` | Eliminar planta |
| POST | `/plants/{id}/photo` | Subir foto adicional |
| GET | `/plants/{id}/history` | Historial de fotos con evolución |

### Clima (`/weather`)
| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/weather/countries` | Listar países disponibles |
| GET | `/weather/countries/{country}/cities` | Ciudades por país |

## Seguridad

- **Rate limiting**: Login limitado a 5 req/min por IP, registro a 3 req/min por IP.
- **JWT + Refresh Tokens**: Access tokens de corta duración, refresh tokens en cookies httponly con rotación automática.
- **Producción**: Si `ENVIRONMENT=production` y no hay `SECRET_KEY` definida, la app no arranca.
- **Contraseñas**: Hasheadas con bcrypt, nunca almacenadas en texto plano.

## Estructura del proyecto

```
app/
├── main.py                 # Configura FastAPI
├── config.py               # Variables de entorno y configuración
├── database.py             # Conexión a la BD y migraciones
├── cache.py                # Conexión Redis con fallback a BD
├── middleware/              # CORS
├── dependencies/            # get_db, get_current_user, limiter
├── routes/
│   ├── auth.py
│   ├── plants.py
│   └── weather.py
├── services/
│   ├── auth_service.py
│   ├── plant_service.py
│   ├── ai_service.py
│   ├── weather_service.py
│   └── storage_service.py
├── repositories/
│   ├── user_repository.py
│   ├── plant_repository.py
│   ├── photo_repository.py
│   └── refresh_token_repository.py
├── models/                  # Modelos de BD (SQLModel)
├── schemas/                 # Pydantic DTOs
└── core/                    # JWT, seguridad, rate limiter
```

### Capturas de pantalla
![alt text](image-1.png)
![alt text](<Captura de pantalla 2026-07-09 131749.png>)
![alt text](<Captura de pantalla 2026-07-09 131826.png>)
![alt text](<Captura de pantalla 2026-07-09 131846.png>)