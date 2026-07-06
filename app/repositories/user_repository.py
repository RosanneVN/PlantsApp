from sqlmodel import Session, select
from app.models.models import User

 
class UserRepository:
    """Solo contiene consultas a la base de datos sobre User.
    
    NO tiene lógica de negocio, NO valida contraseñas, NO decide nada.
    Solo ejecuta queries y devuelve datos.
    """

    def __init__(self, session: Session):
        self.session = session

    def get_by_username(self, username: str) -> User | None:
        statement = select(User).where(User.username == username)
        return self.session.exec(statement).first()

    def get_by_email(self, email: str) -> User | None:
        statement = select(User).where(User.email == email)
        return self.session.exec(statement).first()

    def get_by_id(self, user_id: int) -> User | None:
        return self.session.get(User, user_id)

    def create(self, username: str, full_name: str, email: str, hashed_password: str) -> User:
        user = User(
            username=username,
            full_name=full_name,
            email=email,
            hashed_password=hashed_password,
        )
        self.session.add(user)
        self.session.commit()
        self.session.refresh(user)
        return user
