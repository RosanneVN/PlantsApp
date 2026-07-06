from datetime import datetime, timezone
from sqlmodel import Session

from app.models.models import User
from app.repositories.user_repository import UserRepository
from app.repositories.refresh_token_repository import RefreshTokenRepository

REFRESH_TOKEN_EXPIRE_DAYS = 7


class AuthService:
    """Lógica de negocio de autenticación.

    Se enfoca en decision-making: ¿Coincide la contraseña?
    ¿El token expiró? ¿El usuario existe?

    Las queries concretas se delegan a los repositorios.
    """

    def __init__(self, session: Session):
        self.user_repo = UserRepository(session)
        self.refresh_repo = RefreshTokenRepository(session)

    def authenticate(self, username: str, password: str) -> User | None:
        user = self.user_repo.get_by_username(username)
        if not user:
            return None

        from app.core.security import verify_password

        if not verify_password(password, user.hashed_password):
            return None
        return user

    def create_refresh_token(self, user_id: int, expire_days: int | None = None) -> str:
        days = expire_days or REFRESH_TOKEN_EXPIRE_DAYS
        db_token = self.refresh_repo.create(user_id, days)
        return db_token.token

    def verify_refresh_token(self, token_str: str) -> User | None:
        db_token = self.refresh_repo.get_by_token(token_str)
        if not db_token or db_token.revoked:
            return None
        now = datetime.now(timezone.utc)
        expires_at = (
            db_token.expires_at.replace(tzinfo=timezone.utc)
            if db_token.expires_at.tzinfo is None
            else db_token.expires_at
        )
        if now > expires_at:
            return None
        return self.user_repo.get_by_id(db_token.user_id)

    def revoke_refresh_token(self, token_str: str) -> bool:
        return self.refresh_repo.revoke(token_str)

    def get_user_by_username(self, username: str) -> User | None:
        return self.user_repo.get_by_username(username)

    def get_user_by_email(self, email: str) -> User | None:
        return self.user_repo.get_by_email(email)

    def register_user(
        self, username: str, full_name: str, email: str, password: str
    ) -> User:
        from app.core.security import hash_password

        hashed = hash_password(password)
        return self.user_repo.create(
            username=username,
            full_name=full_name,
            email=email,
            hashed_password=hashed,
        )
