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
    "&hourly=soil_temperature_0cm,"
    "soil_moisture_0_to_1cm"
    "&daily=sunshine_duration,"
    "precipitation_sum"
    "&forecast_days=1"
)

    response = requests.get(url)

    return response.json()


city = input("Ciudad: ")

location = get_coordinates(city)

if not location:
    print("Ciudad no encontrada")
else:
    weather = get_weather(
        location["latitude"],
        location["longitude"]
    )

    current = weather["current"]

    print(f"Temperatura: {current['temperature_2m']}°C")
    print(f"Humedad: {current['relative_humidity_2m']}%")
    print(f"Índice UV: {current['uv_index']}")
    print(f"Lluvia actual: {current['precipitation']} mm")
    print(f"Lluvia acumulada: {weather['daily']['precipitation_sum'][0]} mm")
    print(f"Horas de sol: {weather['daily']['sunshine_duration'][0]:.1f}")
    print(f"Temperatura del suelo: {weather['hourly']['soil_temperature_0cm'][0]}°C")
    print(f"Humedad del suelo: {weather['hourly']['soil_moisture_0_to_1cm'][0]}%")