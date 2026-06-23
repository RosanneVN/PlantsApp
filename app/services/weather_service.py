import requests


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
