from sqlmodel import create_engine, Session

# 1. Definimos dónde estará el archivo de la base de datos
sqlite_url = "sqlite:///plants_app.db"

# 2. Creamos el motor (Engine)
# check_same_thread=False es necesario solo para SQLite en FastAPI
engine = create_engine(sqlite_url, connect_args={"check_same_thread": False})


def get_session():
    with Session(engine) as session:
        yield session
