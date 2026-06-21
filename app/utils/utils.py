import base64
from sqlmodel import Session, select
from fastapi import UploadFile
from app.models.models import Photo
from app.services.storage_service import save_uploaded_image

def get_by_field(session: Session, model, field, key):
    statement = select(model).where(field == key)
    return session.exec(statement).first()

def create_and_save_photo(session: Session, file: UploadFile, plant_id: int) -> Photo:
    """
    Guarda físicamente la imagen, realiza el análisis mediante la IA (OpenRouter/Gemini),
    y registra la foto en la base de datos vinculada a la planta.
    """
    # 1. Guardar la imagen en el servidor
    image_path = save_uploaded_image(file)
    
    # 2. Llamar al servicio de análisis de IA (Importación local para evitar ciclo circular)
    from app.services.ai_service import analyze_plant
    ai_data = analyze_plant(image_path)
    
    # 3. Actualizar el nombre y la especie de la planta si están vacíos o no especificados
    from app.models.models import Plant
    plant = session.get(Plant, plant_id)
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
            
        session.add(plant)
    
    # 4. Registrar la foto en la base de datos con los datos devueltos por la IA
    db_photo = Photo(
        plant_id=plant_id,
        image_path=image_path,
        health_status=ai_data.get("health_status", "WARNING"),
        possible_issue=ai_data.get("possible_issue", "No disponible"),
        care_recommendation=ai_data.get("care_recommendation", {
            "watering": "Por determinar",
            "light": "Por determinar",
            "ph": "Por determinar",
            "temperature": "Por determinar",
            "fertilizer": "Por determinar"
        }),
        ai_response=ai_data.get("ai_response", "No disponible")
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


