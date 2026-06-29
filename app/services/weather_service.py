import requests
from app.cache import cache_response

@cache_response("weather:countries", ttl=86400) 
def get_countries() -> list[str]:

    response = requests.get(
        "https://countriesnow.space/api/v0.1/countries",
        timeout=10,
    )
    response.raise_for_status()

    data = response.json()
    countries = []

    for country in data.get("data", []):
        country_name = country.get("country")
        if country_name:
            countries.append(country_name)

    return countries

@cache_response("weather:cities", ttl=86400)
def get_cities_for_country(country: str) -> list[str]:
    if not country:
        return []

    response = requests.post(
        "https://countriesnow.space/api/v0.1/countries/cities",
        json={"country": country},
        timeout=10,
    )
    response.raise_for_status()

    data = response.json()
    cities = data.get("data", [])

    return cities if isinstance(cities, list) else []


def get_coordinates(city: str):
    url = (
        "https://geocoding-api.open-meteo.com/v1/search"
        f"?name={city}"
        "&count=1"
        "&language=es"
        "&format=json"
    )

    response = requests.get(url)
    data = response.json()

    if "results" not in data:
        return None

    result = data["results"][0]

    return {
        "latitude": result["latitude"],
        "longitude": result["longitude"],
        "country": result["country"],
        "city": result["name"]
    }


def get_weather(latitude: float, longitude: float):
    url = (
    "https://api.open-meteo.com/v1/forecast"
    f"?latitude={latitude}"
    f"&longitude={longitude}"
    "&current=temperature_2m,"
    "relative_humidity_2m,"
    "precipitation,"
    "uv_index"
    "&daily=sunshine_duration,"
    "precipitation_sum"
    "&forecast_days=1"
)

    response = requests.get(url)

    return response.json()
