import json

from sqlmodel import Session
from fastapi import UploadFile

from app.repositories.plant_repository import PlantRepository
from app.repositories.photo_repository import PhotoRepository
from app.services.storage_service import save_uploaded_image
from app.redis_connection import redis
from app.cache import invalidate_cache


class PlantService:
    """Lógica de negocio relacionada a plantas.

    Orquesta: guardar imagen → obtener clima → llamar AI → guardar en DB.
    No escribe queries directas; delega en los repositorios.
    """

    def __init__(self, session: Session):
        self.plant_repo = PlantRepository(session)
        self.photo_repo = PhotoRepository(session)
        self.session = session

    # ------------------------------------------------------------------
    # Creación de planta + foto + análisis AI
    # ------------------------------------------------------------------

    def create_plant_with_photo(
        self,
        name: str,
        species: str | None,
        city: str | None,
        file: UploadFile,
    ) -> dict:
        """Crea una planta, analiza la foto con AI y devuelve el resultado.

        Returns:
            dict con "plant" (Plant) o "error" (str) si el análisis falló.
        """
        clean_name = name.strip() if name else ""
        clean_species = species.strip() if species else None
        clean_city = city.strip() if city else None

        if clean_species == "":
            clean_species = None

        if clean_name and self.plant_repo.get_by_name(clean_name):
            return {"error": "Plant already exists"}

        db_plant = self.plant_repo.create(name=clean_name, species=clean_species)

        result = self._process_photo(db_plant.id, file, city=clean_city)
        if isinstance(result, dict) and not result.get("success"):
            self.plant_repo.delete(db_plant)
            return {"error": result.get("error", "No se pudo analizar la planta")}

        self.session.refresh(db_plant)
        invalidate_cache("plants:all")
        return {"plant": db_plant}

    def add_photo_to_plant(
        self, plant_id: int, file: UploadFile, city: str | None = None
    ) -> dict:
        """Agrega una foto a una planta existente."""
        plant = self.plant_repo.get_by_id(plant_id)
        if not plant:
            return {"error": "Plant not found"}

        clean_city = city.strip() if city else None
        result = self._process_photo(plant_id, file, city=clean_city)
        if isinstance(result, dict) and not result.get("success"):
            return {"error": result.get("error", "No se pudo analizar la planta")}

        invalidate_cache(f"plants:id:{plant_id}")
        invalidate_cache(f"plants:history:{plant_id}")
        return {"photo": result}

    # ------------------------------------------------------------------
    # Lectura con caché
    # ------------------------------------------------------------------

    def get_all_plants(self):
        cache_key = "plants:all:[]:{}"
        cached = redis.get(cache_key)
        if cached:
            return json.loads(cached)

        plants = self.plant_repo.get_all()
        if not plants:
            return None

        from app.schemas.schemas import PlantRead

        result = [PlantRead.model_validate(p).model_dump(mode="json") for p in plants]
        redis.setex(cache_key, 3600, json.dumps(result))
        return result

    def get_plant_by_id(self, plant_id: int):
        cache_key = f"plants:id:{plant_id}:{{}}"
        cached = redis.get(cache_key)
        if cached:
            return json.loads(cached)

        plant = self.plant_repo.get_by_id(plant_id)
        if not plant:
            return None

        from app.schemas.schemas import PlantRead

        result = PlantRead.model_validate(plant).model_dump(mode="json")
        redis.setex(cache_key, 3600, json.dumps(result))
        return result

    def get_plant_history(self, plant_id: int):
        cache_key = f"plants:history:{plant_id}:{{}}"
        cached = redis.get(cache_key)
        if cached:
            return json.loads(cached)

        photos = self.photo_repo.get_by_plant_id(plant_id)
        if not photos:
            return None

        from app.schemas.schemas import PhotoRead

        result = [PhotoRead.model_validate(p).model_dump(mode="json") for p in photos]
        redis.setex(cache_key, 3600, json.dumps(result))
        return result

    # ------------------------------------------------------------------
    # Eliminación
    # ------------------------------------------------------------------

    def delete_plant(self, plant_id: int) -> bool:
        plant = self.plant_repo.get_by_id(plant_id)
        if not plant:
            return False
        self.plant_repo.delete(plant)
        invalidate_cache("plants:all")
        invalidate_cache(f"plants:id:{plant_id}")
        return True

    # ------------------------------------------------------------------
    # Interno: procesar foto (guardar + clima + AI + persistir)
    # ------------------------------------------------------------------

    def _process_photo(
        self, plant_id: int, file: UploadFile, city: str | None = None
    ):
        image_path = save_uploaded_image(file)

        weather_data = None
        weather_info = {}
        if city:
            from app.services.weather_service import get_coordinates, get_weather

            location = get_coordinates(city)
            if location:
                weather_data = get_weather(location["latitude"], location["longitude"])
                if weather_data:
                    current = weather_data.get("current", {})
                    daily = weather_data.get("daily", {})
                    weather_info = {
                        "city": location.get("city", city),
                        "temperature": current.get("temperature_2m"),
                        "humidity": current.get("relative_humidity_2m"),
                        "uv_index": current.get("uv_index"),
                        "precipitation": current.get("precipitation"),
                        "precipitation_sum": daily.get("precipitation_sum", [None])[0],
                        "sunshine_duration": daily.get("sunshine_duration", [None])[0],
                    }

        from app.services.ai_service import analyze_plant

        ai_data = analyze_plant(image_path, weather_data=weather_data)

        failed_names = ["No identificada", "Error de comunicación"]
        if ai_data.get("common_name") in failed_names:
            return {
                "success": False,
                "error": ai_data.get("possible_issue", "No se pudo analizar la planta"),
                "ai_response": ai_data.get("ai_response", "Intenta con otra foto."),
            }

        ai_health_pct = ai_data.get("health_percentage")
        health_pct = None
        if ai_health_pct is not None:
            try:
                health_pct = int(ai_health_pct)
            except (ValueError, TypeError):
                pass

        plant = self.plant_repo.get_by_id(plant_id)
        if plant:
            self._update_plant_from_ai(plant, ai_data, health_pct)
            self.plant_repo.update_health(plant, health_pct)

        photo = self.photo_repo.create(
            plant_id=plant_id,
            image_path=image_path,
            health_status=ai_data.get("health_status", "WARNING"),
            health_percentage=health_pct,
            possible_issue=ai_data.get("possible_issue", "No disponible"),
            care_recommendation=ai_data.get(
                "care_recommendation",
                {
                    "watering": "Por determinar",
                    "light": "Por determinar",
                    "ph": "Por determinar",
                    "temperature": "Por determinar",
                    "fertilizer": "Por determinar",
                },
            ),
            ai_response=ai_data.get("ai_response", "No disponible"),
            **weather_info,
        )
        return photo

    def _update_plant_from_ai(self, plant, ai_data: dict, health_pct: int | None):
        current_name = plant.name.strip() if plant.name else ""
        current_species = plant.species.strip() if plant.species else ""

        if "WebAppBoundary" in current_name or "Content-Disposition" in current_name:
            current_name = ""
        if "WebAppBoundary" in current_species or "Content-Disposition" in current_species:
            current_species = ""

        ai_common = ai_data.get("common_name", "").strip()
        ai_scientific = ai_data.get("scientific_name", "").strip()
        ai_fallback = ai_data.get("plant_name", "").strip()
        ai_name = ai_common or ai_fallback
        ai_species = ai_scientific or ai_fallback

        new_name = plant.name
        new_species = plant.species

        if not current_name:
            base_name = ai_name or "Planta no identificada"
            unique_name = base_name
            counter = 1
            while self.plant_repo.get_by_name(unique_name):
                counter += 1
                unique_name = f"{base_name} {counter}"
            new_name = unique_name

        if not current_species:
            new_species = ai_species or "Especie no identificada"

        self.plant_repo.update_names(plant, name=new_name, species=new_species)
