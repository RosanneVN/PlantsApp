from datetime import datetime, timedelta, timezone
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlmodel import Session, select

from app.database import get_session
from app.models.models import User, RefreshToken
from app.schemas.schemas import TokenData
from app.core.security import decode_access_token, generate_random_token

# Duración del Refresh Token en días (por ejemplo, 7 días)
REFRESH_TOKEN_EXPIRE_DAYS = 7

# ---------------------------------------------------------------------------
# Funciones de Refresh Token en DB
# ---------------------------------------------------------------------------

def create_db_refresh_token(session: Session, user_id: int, expire_days: int | None = None) -> str:
    """
    Genera un token de refresco único, lo guarda en la base de datos
    asociado al usuario con fecha de expiración y lo retorna.

    - `expire_days`: si se pasa, se usa ese valor en lugar de REFRESH_TOKEN_EXPIRE_DAYS (7).
    """
    days = expire_days if expire_days is not None else REFRESH_TOKEN_EXPIRE_DAYS
    token_str = generate_random_token()
    expires_at = datetime.now(timezone.utc) + timedelta(days=days)
    
    # Creamos el registro en la BD
    db_token = RefreshToken(
        token=token_str,
        user_id=user_id,
        expires_at=expires_at,
        revoked=False
    )
    session.add(db_token)
    session.commit()
    session.refresh(db_token)
    return token_str


def verify_db_refresh_token(session: Session, token_str: str) -> User | None:
    """
    Valida el refresh token provisto.
    Comprueba si existe, no ha sido revocado y no ha expirado.
    Retorna el usuario asociado si es válido, de lo contrario None.
    """
    # Buscamos el token en la BD
    statement = select(RefreshToken).where(RefreshToken.token == token_str)
    db_token = session.exec(statement).first()
    
    if not db_token:
        return None
        
    if db_token.revoked:
        return None
        
    # Comprobar expiración. Para evitar problemas de zonas horarias locales vs UTC:
    # Si expires_at no tiene tzinfo, asumimos que se guardó en UTC y lo comparamos con datetime.utcnow()
    # o mejor datetime.now(timezone.utc) si está configurado con tzinfo.
    now = datetime.now(timezone.utc)
    expires_at = db_token.expires_at.replace(tzinfo=timezone.utc) if db_token.expires_at.tzinfo is None else db_token.expires_at
    
    if now > expires_at:
        return None
        
    # Si es válido, retornamos el usuario
    user = session.get(User, db_token.user_id)
    return user


def revoke_db_refresh_token(session: Session, token_str: str) -> bool:
    """
    Revoca un refresh token específico (Logout).
    Retorna True si fue revocado con éxito, o False si no existía.
    """
    statement = select(RefreshToken).where(RefreshToken.token == token_str)
    db_token = session.exec(statement).first()
    
    if not db_token:
        return False
        
    db_token.revoked = True
    session.add(db_token)
    session.commit()
    return True


# ---------------------------------------------------------------------------
# Esquema OAuth2
# ---------------------------------------------------------------------------
# Le indica a FastAPI dónde está el endpoint de login para obtener el token.
# Swagger UI mostrará automáticamente el botón "Authorize".
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token")


# ---------------------------------------------------------------------------
# Funciones de acceso a la BD
# ---------------------------------------------------------------------------

def get_user_by_username(session: Session, username: str) -> User | None:
    """
    Busca un usuario en la BD por su username.
    Retorna el objeto User o None si no existe.
    """
    statement = select(User).where(User.username == username)
    return session.exec(statement).first()


def get_user_by_email(session: Session, email: str) -> User | None:
    """
    Busca un usuario en la BD por su email.
    Se usa al registrar para evitar duplicados.
    """
    statement = select(User).where(User.email == email)
    return session.exec(statement).first()


def authenticate_user(session: Session, username: str, password: str) -> User | None:
    """
    Valida las credenciales del usuario contra la BD.

    1. Busca el usuario por username.
    2. Verifica que la contraseña coincida con el hash almacenado.
    3. Retorna el usuario si todo es correcto, o None si algo falla.
    
    Siempre se devuelve None (nunca se indica si el error fue el usuario
    o la contraseña) para no dar pistas a posibles atacantes.
    """
    from app.core.security import verify_password  # import local para evitar ciclos
    user = get_user_by_username(session, username)
    if not user:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user


# ---------------------------------------------------------------------------
# Dependencies de FastAPI (se usan con Depends())
# ---------------------------------------------------------------------------

async def get_current_user(
    token: str = Depends(oauth2_scheme),
    session: Session = Depends(get_session),
) -> User:
    """
    Dependency que extrae y valida el usuario a partir del JWT.

    FastAPI la ejecuta automáticamente cuando un endpoint la declara con Depends().
    Si el token es inválido o el usuario no existe, lanza 401.
    """
    payload = decode_access_token(token)         # lanza 401 si el token es inválido
    username: str | None = payload.get("sub")    # "sub" es el campo estándar del JWT

    if username is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido: falta el campo 'sub'",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token_data = TokenData(username=username)
    user = get_user_by_username(session, token_data.username)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario no encontrado",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


async def get_current_active_user(
    current_user: User = Depends(get_current_user),
) -> User:
    """
    Dependency que además verifica que el usuario no esté deshabilitado.
    Úsala en endpoints que requieren un usuario activo.
    """
    if current_user.disabled:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Usuario deshabilitado",
        )
    return current_user
