"""
Tests para los endpoints de plantas.
"""
from unittest.mock import patch
from sqlmodel import Session
from app.main import app
from app.models.models import Plant, Photo
from app.test.conftest import test_engine


# =====================================================================
# GET /plants
# =====================================================================

@patch("app.services.plant_service.redis")
def test_get_plants_empty(mock_redis, client):
    mock_redis.get.return_value = None
    response = client.get("/plants")
    assert response.status_code == 404


@patch("app.services.plant_service.redis")
def test_get_plants_with_data(mock_redis, client):
    with Session(test_engine) as session:
        plant = Plant(name="Rosa", species="Rosa gallica")
        session.add(plant)
        session.commit()

    mock_redis.get.return_value = None
    response = client.get("/plants")
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["name"] == "Rosa"


# =====================================================================
# GET /plants/{id}
# =====================================================================

@patch("app.services.plant_service.redis")
def test_get_plant_by_id_found(mock_redis, client):
    with Session(test_engine) as session:
        plant = Plant(name="Cactus", species="Cactaceae")
        session.add(plant)
        session.commit()
        session.refresh(plant)
        plant_id = plant.id

    mock_redis.get.return_value = None
    response = client.get(f"/plants/{plant_id}")
    assert response.status_code == 200
    assert response.json()["name"] == "Cactus"


@patch("app.services.plant_service.redis")
def test_get_plant_by_id_not_found(mock_redis, client):
    mock_redis.get.return_value = None
    response = client.get("/plants/9999")
    assert response.status_code == 404


# =====================================================================
# DELETE /plants/{id}
# =====================================================================

@patch("app.cache.redis")
@patch("app.services.plant_service.redis")
def test_delete_plant_found(mock_service_redis, mock_cache_redis, client):
    with Session(test_engine) as session:
        plant = Plant(name="Margarita", species="Bellis perennis")
        session.add(plant)
        session.commit()
        session.refresh(plant)
        plant_id = plant.id

    mock_service_redis.get.return_value = None
    mock_cache_redis.scan_iter.return_value = []

    response = client.delete(f"/plants/{plant_id}")
    assert response.status_code == 204


@patch("app.cache.redis")
@patch("app.services.plant_service.redis")
def test_delete_plant_not_found(mock_service_redis, mock_cache_redis, client):
    mock_service_redis.get.return_value = None
    mock_cache_redis.scan_iter.return_value = []
    response = client.delete("/plants/9999")
    assert response.status_code == 404


# =====================================================================
# GET /plants/{id}/history
# =====================================================================

@patch("app.services.plant_service.redis")
def test_get_plant_history_not_found(mock_redis, client):
    mock_redis.get.return_value = None
    response = client.get("/plants/9999/history")
    assert response.status_code == 404


@patch("app.services.plant_service.redis")
def test_get_plant_history_with_photos(mock_redis, client):
    with Session(test_engine) as session:
        plant = Plant(name="Lavanda", species="Lavandula")
        session.add(plant)
        session.commit()
        session.refresh(plant)
        plant_id = plant.id

    with Session(test_engine) as session:
        photo1 = Photo(
            plant_id=plant_id,
            image_path="app/uploads/foto1.jpg",
            health_status="HEALTHY",
            health_percentage=95,
            possible_issue="Ninguno",
            care_recommendation={
                "watering": "2 veces por semana",
                "light": "Sol directo",
                "ph": "6.0-7.0",
                "temperature": "18-24°C",
                "fertilizer": "Mensual",
            },
            ai_response="Planta saludable",
        )
        photo2 = Photo(
            plant_id=plant_id,
            image_path="app/uploads/foto2.jpg",
            health_status="WARNING",
            health_percentage=70,
            possible_issue="Falta de agua",
            care_recommendation={
                "watering": "Diario",
                "light": "Sol parcial",
                "ph": "6.0-7.0",
                "temperature": "18-24°C",
                "fertilizer": "Quincenal",
            },
            ai_response="Necesita más riego",
        )
        session.add(photo1)
        session.add(photo2)
        session.commit()

    mock_redis.get.return_value = None
    response = client.get(f"/plants/{plant_id}/history")
    assert response.status_code == 200
    assert len(response.json()) == 2


# =====================================================================
# POST /plants
# =====================================================================

def _create_fake_file(filename="planta.jpg", content=b"fake image content"):
    from io import BytesIO

    class FakeFile:
        def __init__(self, filename, content):
            self.filename = filename
            self.file = BytesIO(content)

        def read(self, size=-1):
            return self.file.read(size)

    return FakeFile(filename, content)


@patch("app.cache.redis")
@patch("app.services.plant_service.invalidate_cache")
@patch("app.services.plant_service.redis")
@patch("app.services.ai_service.analyze_plant")
@patch("app.services.plant_service.save_uploaded_image")
def test_create_plant_success(mock_save, mock_analyze, mock_redis, mock_invalidate, mock_cache, client):
    mock_save.return_value = "app/uploads/fake.jpg"
    mock_analyze.return_value = {
        "common_name": "Rosa",
        "scientific_name": "Rosa gallica",
        "health_status": "HEALTHY",
        "health_percentage": 85,
        "possible_issue": "Ninguno",
        "care_recommendation": {
            "watering": "2 veces por semana",
            "light": "Sol directo",
            "ph": "6.0-6.5",
            "temperature": "18-24°C",
            "fertilizer": "Mensual",
        },
        "ai_response": "Planta saludable",
    }
    mock_redis.get.return_value = None
    mock_redis.setex.return_value = True
    mock_cache.scan_iter.return_value = []
    mock_invalidate.return_value = None

    fake_file = _create_fake_file("planta.jpg", b"contenido")
    response = client.post(
        "/plants/",
        files={"file": ("planta.jpg", fake_file, "image/jpeg")},
        data={"name": "Mi Rosa", "species": "Rosa gallica", "city": "Madrid"},
    )
    assert response.status_code == 201
    assert response.json()["name"] == "Mi Rosa"


@patch("app.cache.redis")
@patch("app.services.plant_service.invalidate_cache")
@patch("app.services.plant_service.redis")
@patch("app.services.ai_service.analyze_plant")
@patch("app.services.plant_service.save_uploaded_image")
def test_create_plant_duplicate_name(mock_save, mock_analyze, mock_redis, mock_invalidate, mock_cache, client):
    with Session(test_engine) as session:
        plant = Plant(name="Rosa", species="Otra especie")
        session.add(plant)
        session.commit()

    mock_save.return_value = "app/uploads/fake.jpg"
    mock_analyze.return_value = {"common_name": "Rosa"}
    mock_redis.get.return_value = None
    mock_cache.scan_iter.return_value = []

    fake_file = _create_fake_file("otra.jpg")
    response = client.post(
        "/plants/",
        files={"file": ("otra.jpg", fake_file, "image/jpeg")},
        data={"name": "Rosa", "species": "Rosa moschata"},
    )
    assert response.status_code == 409


def test_create_plant_no_file(client):
    response = client.post("/plants/", data={"name": "Sin Foto"})
    assert response.status_code == 422


@patch("app.cache.redis")
@patch("app.services.plant_service.invalidate_cache")
@patch("app.services.plant_service.redis")
@patch("app.services.ai_service.analyze_plant")
@patch("app.services.plant_service.save_uploaded_image")
def test_create_plant_empty_name(mock_save, mock_analyze, mock_redis, mock_invalidate, mock_cache, client):
    mock_save.return_value = "app/uploads/fake.jpg"
    mock_analyze.return_value = {
        "common_name": "Margarita",
        "scientific_name": "Bellis perennis",
        "health_status": "HEALTHY",
        "health_percentage": 88,
        "possible_issue": "Ninguno",
        "care_recommendation": {
            "watering": "2 veces por semana",
            "light": "Sol parcial",
            "ph": "6.0-7.0",
            "temperature": "15-22°C",
            "fertilizer": "Mensual",
        },
        "ai_response": "Planta identificada",
    }
    mock_redis.get.return_value = None
    mock_redis.setex.return_value = True
    mock_cache.scan_iter.return_value = []
    mock_invalidate.return_value = None

    fake_file = _create_fake_file("sin_nombre.jpg")
    response = client.post(
        "/plants/",
        files={"file": ("sin_nombre.jpg", fake_file, "image/jpeg")},
        data={"name": "", "species": ""},
    )
    assert response.status_code == 201
    assert response.json()["name"] == "Margarita"


# =====================================================================
# POST /plants/{id}/photo
# =====================================================================

@patch("app.cache.redis")
@patch("app.services.plant_service.invalidate_cache")
@patch("app.services.plant_service.redis")
@patch("app.services.ai_service.analyze_plant")
@patch("app.services.plant_service.save_uploaded_image")
def test_add_photo_to_plant_success(mock_save, mock_analyze, mock_redis, mock_invalidate, mock_cache, client):
    with Session(test_engine) as session:
        plant = Plant(name="Girasol", species="Helianthus")
        session.add(plant)
        session.commit()
        session.refresh(plant)
        plant_id = plant.id

    mock_save.return_value = "app/uploads/nueva-foto.jpg"
    mock_analyze.return_value = {
        "common_name": "Girasol",
        "scientific_name": "Helianthus annuus",
        "health_status": "HEALTHY",
        "health_percentage": 90,
        "possible_issue": "Ninguno",
        "care_recommendation": {
            "watering": "3 veces por semana",
            "light": "Sol directo",
            "ph": "6.0-7.0",
            "temperature": "20-25°C",
            "fertilizer": "Quincenal",
        },
        "ai_response": "Planta saludable",
    }
    mock_redis.get.return_value = None
    mock_cache.scan_iter.return_value = []
    mock_invalidate.return_value = None

    fake_file = _create_fake_file("girasol.jpg")
    response = client.post(
        f"/plants/{plant_id}/photo",
        files={"file": ("girasol.jpg", fake_file, "image/jpeg")},
        data={"city": "Bogota"},
    )
    assert response.status_code == 201
    assert response.json()["plant_id"] == plant_id


@patch("app.cache.redis")
@patch("app.services.plant_service.redis")
def test_add_photo_to_plant_not_found(mock_redis, mock_cache, client):
    mock_redis.get.return_value = None
    mock_cache.scan_iter.return_value = []
    fake_file = _create_fake_file("fantasma.jpg")
    response = client.post(
        "/plants/9999/photo",
        files={"file": ("fantasma.jpg", fake_file, "image/jpeg")},
    )
    assert response.status_code == 404


def test_add_photo_no_file(client):
    with Session(test_engine) as session:
        plant = Plant(name="Girasol", species="Helianthus")
        session.add(plant)
        session.commit()
        session.refresh(plant)
        plant_id = plant.id

    response = client.post(f"/plants/{plant_id}/photo", data={"city": "Bogota"})
    assert response.status_code == 422


def test_root(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "message" in response.json()
