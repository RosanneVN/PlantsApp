"""
Conftest.py - Configuración compartida para TODOS los tests.
"""
import os

# IMPORTANTE: Esto DEBE ir ANTES de cualquier import de app
# para que auth.py lea TESTING=1 al momento de importarse
os.environ["TESTING"] = "1"

import pytest
from fastapi.testclient import TestClient
from sqlmodel import SQLModel, Session, create_engine
from sqlmodel.pool import StaticPool

from app.main import app
from app.models.models import User
from app.database import get_session
from app.dependencies.auth import get_current_active_user


# Base de datos de prueba (en memoria)
test_engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)


def get_test_session():
    with Session(test_engine) as session:
        yield session


# Usuario falso para auth
fake_user = User(
    id=1,
    username="testuser",
    full_name="Test User",
    email="test@example.com",
    hashed_password="fakehash",
    disabled=False,
)


async def fake_get_current_active_user():
    return fake_user


# Aplicar overrides al app
app.dependency_overrides[get_session] = get_test_session
app.dependency_overrides[get_current_active_user] = fake_get_current_active_user


# Fixtures compartidos
@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture(autouse=True)
def setup_database():
    SQLModel.metadata.create_all(test_engine)
    yield
    SQLModel.metadata.drop_all(test_engine)
