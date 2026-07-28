"""
Tests para los endpoints de autenticación.
"""
from app.main import app
from app.dependencies.auth import get_current_active_user


def test_register_success(client):
    response = client.post(
        "/auth/register",
        json={
            "username": "nuevousuario",
            "full_name": "Juan Pérez",
            "email": "juan@test.com",
            "password": "secreto123",
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["username"] == "nuevousuario"
    assert "password" not in data
    assert "hashed_password" not in data


def test_register_duplicate_username(client):
    client.post(
        "/auth/register",
        json={
            "username": "testuser",
            "full_name": "Test",
            "email": "test@test.com",
            "password": "password123",
        },
    )
    response = client.post(
        "/auth/register",
        json={
            "username": "testuser",
            "full_name": "Otro",
            "email": "otro@test.com",
            "password": "password123",
        },
    )
    assert response.status_code == 400
    assert "ya está en uso" in response.json()["detail"]


def test_register_duplicate_email(client):
    client.post(
        "/auth/register",
        json={
            "username": "user1",
            "full_name": "Test",
            "email": "mismo@test.com",
            "password": "password123",
        },
    )
    response = client.post(
        "/auth/register",
        json={
            "username": "user2",
            "full_name": "Otro",
            "email": "mismo@test.com",
            "password": "password123",
        },
    )
    assert response.status_code == 400
    assert "ya está registrado" in response.json()["detail"]


def test_login_success(client):
    client.post(
        "/auth/register",
        json={
            "username": "loginuser",
            "full_name": "Login User",
            "email": "login@test.com",
            "password": "mipassword123",
        },
    )
    response = client.post(
        "/auth/token",
        data={
            "username": "loginuser",
            "password": "mipassword123",
        },
    )
    assert response.status_code == 200
    assert "access_token" in response.json()
    assert "refresh_token" in response.cookies


def test_login_wrong_password(client):
    client.post(
        "/auth/register",
        json={
            "username": "wrongpass",
            "full_name": "Test",
            "email": "wrong@test.com",
            "password": "correcta123",
        },
    )
    response = client.post(
        "/auth/token",
        data={
            "username": "wrongpass",
            "password": "incorrecta",
        },
    )
    assert response.status_code == 401


def test_login_nonexistent_user(client):
    response = client.post(
        "/auth/token",
        data={
            "username": "noexisto",
            "password": "cualquiera",
        },
    )
    assert response.status_code == 401


def test_get_me_with_auth(client):
    response = client.get("/auth/me")
    assert response.status_code == 200
    assert response.json()["username"] == "testuser"


def test_get_me_without_auth():
    from fastapi.testclient import TestClient
    from app.main import app as clean_app

    # Crear client SIN el override de auth
    clean_app.dependency_overrides.pop(get_current_active_user, None)
    no_auth_client = TestClient(clean_app)

    response = no_auth_client.get("/auth/me")
    assert response.status_code == 401

    # Restaurar override
    from app.test.conftest import fake_get_current_active_user
    clean_app.dependency_overrides[get_current_active_user] = fake_get_current_active_user


def test_logout(client):
    response = client.post("/auth/logout")
    assert response.status_code == 200
    assert response.json()["message"] == "Sesión cerrada correctamente"
