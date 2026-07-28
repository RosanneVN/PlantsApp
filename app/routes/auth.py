import os
from fastapi import APIRouter, Depends, HTTPException, Request, Response, Cookie, Form, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import Session
from datetime import timedelta

from app.database import get_session
from app.models.models import User
from app.schemas.schemas import Token, UserCreate, UserRead
from app.core.security import create_access_token, ACCESS_TOKEN_EXPIRE_MINUTES
from app.services.auth_service import AuthService
from app.dependencies.auth import get_current_active_user
from app.core.limiter import limiter
from app.config import ENVIRONMENT

router = APIRouter(prefix="/auth", tags=["Autenticación"])

# Si TESTING=1, desactivar rate limiting (para tests)
IS_TESTING = os.getenv("TESTING") == "1"


@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
@limiter.limit("1000/minute" if IS_TESTING else "3/minute")
def register(request: Request, user_data: UserCreate, session: Session = Depends(get_session)):
    svc = AuthService(session)

    if svc.get_user_by_username(user_data.username):
        raise HTTPException(status_code=400, detail="El nombre de usuario ya está en uso")
    if svc.get_user_by_email(user_data.email):
        raise HTTPException(status_code=400, detail="El email ya está registrado")

    return svc.register_user(
        username=user_data.username,
        full_name=user_data.full_name,
        email=user_data.email,
        password=user_data.password,
    )


@router.post("/token", response_model=Token)
@limiter.limit("1000/minute" if IS_TESTING else "5/minute")
def login(
    request: Request,
    response: Response,
    form_data: OAuth2PasswordRequestForm = Depends(),
    remember_me: bool = Form(False),
    session: Session = Depends(get_session),
):
    svc = AuthService(session)
    user = svc.authenticate(form_data.username, form_data.password)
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

    access_token = create_access_token(
        data={"sub": user.username},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    )

    refresh_expire_days = 30 if remember_me else 7
    refresh_token = svc.create_refresh_token(user_id=user.id, expire_days=refresh_expire_days)

    cookie_max_age = refresh_expire_days * 24 * 60 * 60
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=ENVIRONMENT == "production",
        samesite="lax",
        max_age=cookie_max_age,
        path="/auth",
    )

    return Token(access_token=access_token, token_type="bearer")


@router.post("/refresh", response_model=Token)
@limiter.limit("1000/minute" if IS_TESTING else "10/minute")
def refresh(
    request: Request,
    response: Response,
    refresh_token: str | None = Cookie(None),
    session: Session = Depends(get_session),
):
    if not refresh_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="No se encontró el Refresh Token. Inicie sesión de nuevo.",
        )

    svc = AuthService(session)
    user = svc.verify_refresh_token(refresh_token)
    if not user:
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

    svc.revoke_refresh_token(refresh_token)
    new_refresh_token = svc.create_refresh_token(user_id=user.id)

    response.set_cookie(
        key="refresh_token",
        value=new_refresh_token,
        httponly=True,
        secure=ENVIRONMENT == "production",
        samesite="lax",
        max_age=7 * 24 * 60 * 60,
        path="/auth",
    )

    new_access_token = create_access_token(
        data={"sub": user.username},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    )

    return Token(access_token=new_access_token, token_type="bearer")


@router.post("/logout")
def logout(
    request: Request,
    response: Response,
    refresh_token: str | None = Cookie(None),
    session: Session = Depends(get_session),
):
    if refresh_token:
        svc = AuthService(session)
        svc.revoke_refresh_token(refresh_token)
    response.delete_cookie(key="refresh_token", path="/auth")
    return {"message": "Sesión cerrada correctamente"}


@router.get("/me", response_model=UserRead)
def read_current_user(current_user: User = Depends(get_current_active_user)):
    return current_user
