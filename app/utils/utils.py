import base64
from sqlmodel import Session, select
from fastapi import UploadFile
from app.models.models import Photo
from app.services.storage_service import save_uploaded_image

def get_by_field(session: Session, model, field, key):
    statement = select(model).where(field == key)
    return session.exec(statement).first()

def create_and_save_photo(session: Session, file: UploadFile, plant_id: int, city: str | None = None) -> Photo:
    """
    Guarda físicamente la imagen, realiza el análisis mediante la IA (OpenRouter/Gemini),
    obtiene datos meteorológicos si se proporciona una ciudad,
    y registra la foto en la base de datos vinculada a la planta.
    """
    # 1. Guardar la imagen en el servidor
    image_path = save_uploaded_image(file)
    
    # 2. Obtener datos meteorológicos si se proporciona ciudad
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
                    "sunshine_duration": daily.get("sunshine_duration", [None])[0]
                }

    # 3. Llamar al servicio de análisis de IA (Importación local para evitar ciclo circular)
    from app.services.ai_service import analyze_plant
    ai_data = analyze_plant(image_path, weather_data=weather_data)
    
    # Verificar si el análisis falló
    failed_names = ["No identificada", "Error de comunicación"]
    is_failed = ai_data.get("common_name") in failed_names
    
    if is_failed:
        return {
            "success": False,
            "error": ai_data.get("possible_issue", "No se pudo analizar la planta"),
            "ai_response": ai_data.get("ai_response", "Intenta con otra foto.")
        }
    
    # 4. Actualizar el nombre, especie y salud de la planta
    from app.models.models import Plant
    plant = session.get(Plant, plant_id)
    ai_health_percentage = ai_data.get("health_percentage")
    
    # Intentar parsear el porcentaje a un entero
    health_pct = None
    if ai_health_percentage is not None:
        try:
            health_pct = int(ai_health_percentage)
        except (ValueError, TypeError):
            pass
            
    if plant:
        current_name = plant.name.strip() if plant.name else ""
        current_species = plant.species.strip() if plant.species else ""
        
        # Filtrar valores incorrectos como cabeceras del multipart generadas por errores en el cliente HTTP
        if "WebAppBoundary" in current_name or "Content-Disposition" in current_name:
            current_name = ""
        if "WebAppBoundary" in current_species or "Content-Disposition" in current_species:
            current_species = ""
            
        ai_common = ai_data.get("common_name", "").strip()
        ai_scientific = ai_data.get("scientific_name", "").strip()
        ai_fallback = ai_data.get("plant_name", "").strip()
        
        ai_name = ai_common if ai_common else ai_fallback
        ai_species = ai_scientific if ai_scientific else ai_fallback
        
        if not current_name or current_name == "":
            base_name = ai_name if ai_name else "Planta no identificada"
            unique_name = base_name
            counter = 1
            while get_by_field(session, Plant, Plant.name, unique_name):
                counter += 1
                unique_name = f"{base_name} {counter}"
            plant.name = unique_name
        else:
            plant.name = current_name
            
        if not current_species or current_species == "":
            plant.species = ai_species if ai_species else "Especie no identificada"
        else:
            plant.species = current_species
            
        # Guardar el porcentaje de salud en el modelo Plant
        plant.health_percentage = health_pct
            
        session.add(plant)
    
    # 4. Registrar la foto en la base de datos con los datos devueltos por la IA
    db_photo = Photo(
        plant_id=plant_id,
        image_path=image_path,
        health_status=ai_data.get("health_status", "WARNING"),
        health_percentage=health_pct,
        possible_issue=ai_data.get("possible_issue", "No disponible"),
        care_recommendation=ai_data.get("care_recommendation", {
            "watering": "Por determinar",
            "light": "Por determinar",
            "ph": "Por determinar",
            "temperature": "Por determinar",
            "fertilizer": "Por determinar"
        }),
        ai_response=ai_data.get("ai_response", "No disponible"),
        **weather_info
    )
    
    # 5. Guardar cambios en base de datos
    session.add(db_photo)
    session.commit()
    session.refresh(db_photo)
    
    return db_photo

def image_to_base64(path: str) -> str:
    """
    Lee un archivo de imagen en la ruta especificada y lo convierte
    a una cadena codificada en base64 (UTF-8).
    """
    with open(path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode("utf-8")


