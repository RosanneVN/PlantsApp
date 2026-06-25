from sqlmodel import create_engine, Session
from sqlalchemy import inspect

# 1. Definimos dónde estará el archivo de la base de datos
sqlite_url = "sqlite:///plants_app.db"

# 2. Creamos el motor (Engine)
# check_same_thread=False es necesario solo para SQLite en FastAPI
engine = create_engine(sqlite_url, connect_args={"check_same_thread": False})


def migrate_database():
    """
    Agrega columnas faltantes a tablas existentes.
    Esto permite que el modelo evolucione sin perder datos.
    """
    inspector = inspect(engine)
    
    # Columnas que deben existir en la tabla 'photo'
    required_photo_columns = {
        'city': 'TEXT',
        'temperature': 'REAL',
        'humidity': 'REAL',
        'uv_index': 'REAL',
        'precipitation': 'REAL',
        'precipitation_sum': 'REAL',
        'sunshine_duration': 'REAL',
    }
    
    # Verificar si la tabla 'photo' existe
    if 'photo' not in inspector.get_table_names():
        return  # La tabla aún no existe, create_all la creará
    
    # Obtener columnas existentes
    existing_columns = {col['name'] for col in inspector.get_columns('photo')}
    
    # Agregar columnas faltantes
    with engine.connect() as conn:
        for col_name, col_type in required_photo_columns.items():
            if col_name not in existing_columns:
                try:
                    conn.execute(
                        __import__('sqlalchemy').text(
                            f'ALTER TABLE photo ADD COLUMN {col_name} {col_type}'
                        )
                    )
                    print(f"  ✅ Added column: photo.{col_name}")
                except Exception as e:
                    print(f"  ⚠️  Could not add column {col_name}: {e}")
        conn.commit()


def get_session():
    with Session(engine) as session:
        yield session
