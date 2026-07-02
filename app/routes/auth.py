from fastapi import APIRouter, Depends, HTTPException, Request, Response, Cookie, Form, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import Session
from datetime import timedelta

from app.database import get_session
from app.models.models import User
from app.schemas.schemas import Token, UserCreate, UserRead
from app.core.security import hash_password, create_access_token, ACCESS_TOKEN_EXPIRE_MINUTES
from app.services.auth_service import (
    authenticate_user,
    get_current_active_user,
    get_user_by_email,
    get_user_by_username,
    create_db_refresh_token,
    verify_db_refresh_token,
    revoke_db_refresh_token,
)
from app.core.limiter import limiter
from app.config import ENVIRONMENT

router = APIRouter(prefix="/auth", tags=["Autenticación"])


# ---------------------------------------------------------------------------
# POST /auth/register
# ---------------------------------------------------------------------------
@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
@limiter.limit("3/minute")  # máx 3 registros por minuto por IP
def register(request: Request, user_data: UserCreate, session: Session = Depends(get_session)):
    """
    Registra un usuario nuevo en la base de datos.

    - Verifica que el username y el email no estén ya en uso.
    - Hashea la contraseña antes de guardarla (nunca se almacena en texto plano).
    - Devuelve los datos públicos del usuario creado (sin contraseña).
    """
    # Verificar duplicados
    if get_user_by_username(session, user_data.username):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El nombre de usuario ya está en uso",
        )
    if get_user_by_email(session, user_data.email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El email ya está registrado",
        )

    # Crear el usuario hasheando la contraseña
    new_user = User(
        username=user_data.username,
        full_name=user_data.full_name,
        email=user_data.email,
        hashed_password=hash_password(user_data.password),
    )
    session.add(new_user)
    session.commit()
    session.refresh(new_user)
    return new_user


# ---------------------------------------------------------------------------
# POST /auth/token  (login)
# ---------------------------------------------------------------------------
@router.post("/token", response_model=Token)
@limiter.limit("5/minute")  # máx 5 intentos de login por minuto por IP (anti brute-force)
def login(
    request: Request,
    response: Response,
    form_data: OAuth2PasswordRequestForm = Depends(),
    remember_me: bool = Form(False),
    session: Session = Depends(get_session),
):
    """
    Endpoint de login estándar OAuth2.

    El cliente envía `username` y `password` como form-data.
    Si las credenciales son correctas, devuelve un JWT Bearer token y
    establece un Refresh Token en una cookie segura HttpOnly.

    Este endpoint es el que usa Swagger UI cuando presionas "Authorize".
    """
    user = authenticate_user(session, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario o contraseña incorrectos",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if user.disabled:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Usuario deshabilitado",
        )

    # 1. Crear el JWT Access Token (duración corta)
    access_token = create_access_token(
        data={"sub": user.username},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    )

    # 2. Generar el Refresh Token y guardarlo en la DB
    # Si "Recordarme" está activo, el token en DB dura 30 días; si no, 7 días
    refresh_expire_days = 30 if remember_me else 7
    refresh_token = create_db_refresh_token(session, user_id=user.id, expire_days=refresh_expire_days)

    # 3. Guardar el Refresh Token en la Cookie segura HttpOnly
    cookie_max_age = refresh_expire_days * 24 * 60 * 60
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=ENVIRONMENT == "production",  # Solo requiere HTTPS en producción
        samesite="lax",
        max_age=cookie_max_age,
        path="/auth",                         # La cookie solo se envía a rutas /auth
    )

    return Token(access_token=access_token, token_type="bearer")


# ---------------------------------------------------------------------------
# POST /auth/refresh  (renovación de access token usando HttpOnly cookie)
# ---------------------------------------------------------------------------
@router.post("/refresh", response_model=Token)
@limiter.limit("10/minute")  # limitar la tasa de refrescos de token
def refresh(
    request: Request,
    response: Response,
    refresh_token: str | None = Cookie(None),
    session: Session = Depends(get_session),
):
    """
    Endpoint para renovar el Access Token de forma silenciosa.

    Lee el Refresh Token de la cookie HttpOnly. Si es válido:
    1. Genera un nuevo Access Token.
    2. Rota el Refresh Token (genera uno nuevo y borra el viejo) para máxima seguridad.
    """
    if not refresh_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="No se encontró el Refresh Token. Inicie sesión de nuevo.",
        )

    # Verificar el token actual en la base de datos
    user = verify_db_refresh_token(session, refresh_token)
    if not user:
        # Si el token es inválido o expiró, borramos la cookie corrupta/vieja
        response.delete_cookie(key="refresh_token", path="/auth")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Sesión expirada o inválida. Inicie sesión de nuevo.",
        )

    if user.disabled:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Usuario deshabilitado",
        )

    # 1. Revocar el Refresh Token antiguo (rotación)
    revoke_db_refresh_token(session, refresh_token)

    # 2. Generar un nuevo Refresh Token y guardarlo en la DB
    new_refresh_token = create_db_refresh_token(session, user_id=user.id)

    # 3. Actualizar la cookie con el nuevo token
    response.set_cookie(
        key="refresh_token",
        value=new_refresh_token,
        httponly=True,
        secure=ENVIRONMENT == "production",
        samesite="lax",
        max_age=7 * 24 * 60 * 60,
        path="/auth",
    )

    # 4. Generar nuevo Access Token
    new_access_token = create_access_token(
        data={"sub": user.username},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    )

    return Token(access_token=new_access_token, token_type="bearer")


# ---------------------------------------------------------------------------
# POST /auth/logout  (cierre de sesión)
# ---------------------------------------------------------------------------
@router.post("/logout")
def logout(
    request: Request,
    response: Response,
    refresh_token: str | None = Cookie(None),
    session: Session = Depends(get_session),
):
    """
    Cierra la sesión del usuario.

    1. Revoca el Refresh Token en la base de datos (ya no se podrá volver a usar).
    2. Borra la cookie del navegador del cliente.
    """
    if refresh_token:
        # Invalidamos el token en la BD
        revoke_db_refresh_token(session, refresh_token)

    # Limpiamos la cookie en el cliente
    response.delete_cookie(key="refresh_token", path="/auth")
    return {"message": "Sesión cerrada correctamente"}


# ---------------------------------------------------------------------------
# GET /auth/me  (ruta protegida de prueba)
# ---------------------------------------------------------------------------
@router.get("/me", response_model=UserRead)
def read_current_user(current_user: User = Depends(get_current_active_user)):
    """
    Devuelve los datos del usuario autenticado actualmente.

    Requiere un JWT válido en el header: Authorization: Bearer <token>
    Úsala para verificar que la autenticación funciona correctamente.
    """
    return current_user

