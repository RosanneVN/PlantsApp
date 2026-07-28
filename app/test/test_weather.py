"""
Tests para los endpoints de clima.
"""
from unittest.mock import patch, MagicMock
from app.main import app


@patch("app.services.weather_service.requests")
@patch("app.cache.redis")
def test_get_countries(mock_redis, mock_requests, client):
    mock_requests.get.return_value.json.return_value = {
        "data": [{"country": "Colombia"}, {"country": "México"}]
    }
    mock_requests.get.return_value.raise_for_status.return_value = None
    mock_redis.get.return_value = None

    response = client.get("/weather/countries")

    assert response.status_code == 200
    assert "Colombia" in response.json()


@patch("app.services.weather_service.requests")
@patch("app.cache.redis")
def test_get_countries_empty(mock_redis, mock_requests, client):
    mock_requests.get.return_value.json.return_value = {"data": []}
    mock_requests.get.return_value.raise_for_status.return_value = None
    mock_redis.get.return_value = None

    response = client.get("/weather/countries")

    assert response.status_code == 404


@patch("app.services.weather_service.requests")
@patch("app.cache.redis")
def test_get_cities(mock_redis, mock_requests, client):
    mock_requests.post.return_value.json.return_value = {
        "data": ["Bogotá", "Medellín"]
    }
    mock_requests.post.return_value.raise_for_status.return_value = None
    mock_redis.get.return_value = None

    response = client.get("/weather/countries/Colombia/cities")

    assert response.status_code == 200
    assert "Bogotá" in response.json()


@patch("app.services.weather_service.requests")
@patch("app.cache.redis")
def test_get_cities_empty(mock_redis, mock_requests, client):
    mock_requests.post.return_value.json.return_value = {"data": []}
    mock_requests.post.return_value.raise_for_status.return_value = None
    mock_redis.get.return_value = None

    response = client.get("/weather/countries/Colombia/cities")

    assert response.status_code == 404
