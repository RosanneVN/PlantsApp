from datetime import datetime, timedelta, timezone
from sqlmodel import Session, select
from app.models.models import RefreshToken


class RefreshTokenRepository:
    def __init__(self, session: Session):
        self.session = session

    def get_by_token(self, token_str: str) -> RefreshToken | None:
        statement = select(RefreshToken).where(RefreshToken.token == token_str)
        return self.session.exec(statement).first()

    def create(self, user_id: int, expire_days: int) -> RefreshToken:
        from app.core.security import generate_random_token

        token_str = generate_random_token()
        expires_at = datetime.now(timezone.utc) + timedelta(days=expire_days)
        db_token = RefreshToken(
            token=token_str,
            user_id=user_id,
            expires_at=expires_at,
            revoked=False,
        )
        self.session.add(db_token)
        self.session.commit()
        self.session.refresh(db_token)
        return db_token

    def revoke(self, token_str: str) -> bool:
        token = self.get_by_token(token_str)
        if not token:
            return False
        token.revoked = True
        self.session.add(token)
        self.session.commit()
        return True
