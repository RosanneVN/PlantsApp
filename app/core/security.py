import os
from datetime import datetime, timedelta, timezone

from jose import jwt, JWTError
from fastapi import HTTPException, status
import bcrypt

import secrets
from app.config import SECRET_KEY, ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES

def generate_random_token() -> str:
    """Genera un token aleatorio seguro de 64 bytes para usar como refresh token."""
    return secrets.token_urlsafe(64)


# ---------------------------------------------------------------------------
# Contraseñas  (bcrypt)
# ---------------------------------------------------------------------------

def hash_password(password: str) -> str:
    """Hashea una contraseña en texto plano con bcrypt (incluye salt automático)."""
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode("utf-8"), salt)
    return hashed.decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Compara una contraseña en texto plano contra su hash bcrypt."""
    return bcrypt.checkpw(
        plain_password.encode("utf-8"),
        hashed_password.encode("utf-8"),
    )


# ---------------------------------------------------------------------------
# JSON Web Tokens (JWT)
# ---------------------------------------------------------------------------

def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    """
    Crea un JWT firmado con HS256.

    - `data`: dict con el payload. Normalmente {"sub": username}.
    - `expires_delta`: tiempo de vida del token. Si no se pasa, usa el valor por defecto.
    """
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (
        expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def decode_access_token(token: str) -> dict:
    """
    Decodifica y valida un JWT.

    - Verifica la firma con SECRET_KEY.
    - Verifica que no haya expirado.
    - Lanza HTTPException 401 si el token es inválido o expiró.
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido o expirado",
            headers={"WWW-Authenticate": "Bearer"},
        )
