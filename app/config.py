import os

# Cargar variables de entorno desde el archivo .env si existe en la raíz
if os.path.exists(".env"):
    with open(".env", "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, val = line.split("=", 1)
                os.environ[key.strip()] = val.strip()

# Entorno por defecto: development
ENVIRONMENT = os.getenv("ENVIRONMENT", "development").lower()

# Clave secreta para JWT
SECRET_KEY = os.getenv("SECRET_KEY")

if not SECRET_KEY:
    if ENVIRONMENT == "production":
        raise RuntimeError("CRITICAL ERROR: SECRET_KEY must be set in production environment!")
    else:
        # En desarrollo, usamos una clave por defecto e informamos al desarrollador
        SECRET_KEY = "desarrollo-clave-secreta-insegura"
        print("⚠️ Warning: SECRET_KEY is not set. Using fallback development key.")

# Algoritmo de firma de tokens JWT
ALGORITHM = "HS256"

# Tiempo de vida de los Access Tokens en minutos
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))

# Lista de orígenes permitidos en CORS
# En desarrollo se puede usar "*" pero en producción es altamente recomendable especificar orígenes concretos.
ALLOWED_ORIGINS_RAW = os.getenv("ALLOWED_ORIGINS", "*")
ALLOWED_ORIGINS = [origin.strip() for origin in ALLOWED_ORIGINS_RAW.split(",") if origin.strip()]
