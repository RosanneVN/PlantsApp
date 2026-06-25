from fastapi import APIRouter, HTTPException
from app.services.weather_service import get_countries, get_cities_for_country


router = APIRouter(prefix="/weather", tags=["Weather"])


@router.get("/countries", response_model=list[str])
async def list_countries():
    countries = get_countries()
    if not countries:
        raise HTTPException(status_code=404, detail="No countries found")
    return countries


@router.get("/countries/{country}/cities", response_model=list[str])
async def list_cities(country: str):
    cities = get_cities_for_country(country)
    if not cities:
        raise HTTPException(
            status_code=404, detail=f"No cities found for {country}"
        )
    return cities
