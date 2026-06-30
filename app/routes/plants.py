import json
from fastapi import APIRouter, HTTPException, status, Depends, File, UploadFile, Form
from sqlmodel import Session, select
from app.database import get_session
from app.models.models import Plant, Photo, User
from app.schemas.schemas import PlantRead, PhotoRead
from app.utils.utils import get_by_field, create_and_save_photo
from app.redis_connection import redis
from app.cache import invalidate_cache
from app.services.auth_service import get_current_active_user


router = APIRouter(prefix="/plants", tags=["Plants"])

@router.post("/", response_model=PlantRead, status_code=status.HTTP_201_CREATED)
async def create_plant(
    name: str = Form(""),
    species: str | None = Form(None),
    city: str | None = Form(None),
    file: UploadFile = File(...),
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_active_user)
):
    # Limpiar los campos para quitar \r\n o espacios adicionales
    clean_name = name.strip() if name else ""
    clean_species = species.strip() if species else None
    clean_city = city.strip() if city else None
    
    if clean_species == "":
        clean_species = None

    if clean_name and get_by_field(session, Plant, Plant.name, clean_name):
        raise HTTPException(status_code=409, detail="Plant already exists")
    
    # 1. Crear la planta en memoria (puede ir con name/species limpios o vacíos)
    db_plant = Plant(name=clean_name, species=clean_species)
    session.add(db_plant)
    
    # 2. Utilizar flush() para asignarle un ID antes de confirmar
    session.flush()
    
    # 3. Guardar la imagen física, realizar análisis IA y registrar la foto
    # La función se encargará de actualizar el nombre y la especie si están vacíos
    result = create_and_save_photo(session, file, db_plant.id, city=clean_city)
    
    # Si el análisis falló, devolver error y eliminar la planta creada
    if isinstance(result, dict) and not result.get("success"):
        session.delete(db_plant)
        session.commit()
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=result.get("error", "No se pudo analizar la planta")
        )
    
    # 4. Confirmar transacción de base de datos
    session.refresh(db_plant)

    # Invalidar la cache de la lista de plantas porque hay una nueva
    invalidate_cache("plants:all")
    
    return db_plant

@router.get("/", response_model=list[PlantRead], status_code=status.HTTP_200_OK)    
async def read_all_plants(session: Session = Depends(get_session), current_user: User = Depends(get_current_active_user)):
    # --- CACHE ---
    # Key estática porque GET / no tiene parámetros propios (solo session, que excluimos)
    cache_key = "plants:all:[]:{}"  # mismo formato que cache_response genera
    cached = redis.get(cache_key)
    if cached:
        return json.loads(cached)
  

    statement = select(Plant)
    db_plants = session.exec(statement).all()
    if not db_plants:
        raise HTTPException(status_code=404, detail="No plants found")

    # Serializar con el schema antes de guardar en cache
    result = [PlantRead.model_validate(p).model_dump(mode="json") for p in db_plants]
    redis.setex(cache_key, 3600, json.dumps(result))  # TTL: 1 hora

    return db_plants

@router.get("/{plant_id}", response_model=PlantRead, status_code=status.HTTP_200_OK)    
async def read_plant(plant_id: int,
                     session: Session = Depends(get_session),
                     current_user: User = Depends(get_current_active_user)):
    cache_key = f"plants:id:[{plant_id}]:{{}}"
    cached = redis.get(cache_key)
    if cached:
        return json.loads(cached)
    
    plant = get_by_field(session, Plant, Plant.id, plant_id)
    if not plant:
        raise HTTPException(status_code=404, detail="Plant not found")
    
    result = PlantRead.model_validate(plant).model_dump(mode="json")
    redis.setex(cache_key, 3600, json.dumps(result))
    
    return plant    

    

@router.delete("/{plant_id}", status_code=status.HTTP_204_NO_CONTENT)    
async def delete_plant(plant_id: int, session: Session = Depends(get_session), current_user: User = Depends(get_current_active_user)):
    
    plant = get_by_field(session, Plant, Plant.id, plant_id)
    if not plant:
        raise HTTPException(status_code=404, detail="Plant not found")
    session.delete(plant) #Elimina el objeto en memoria pero aun no en la BD
    session.commit() #Confirma la transacción anterior y se elimina de la BD    
    
    invalidate_cache("plants:all")
    invalidate_cache(f"plants:id:[{plant_id}]")        

@router.post("/{plant_id}/photo", response_model=PhotoRead, status_code=status.HTTP_201_CREATED)
async def upload_plant_photo(
    plant_id: int,
    city: str | None = Form(None),
    file: UploadFile = File(...),
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_active_user)
):
    # 1. Validar que la planta exista en la base de datos
    plant = get_by_field(session, Plant, Plant.id, plant_id)
    if not plant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Plant not found"
        )
    
    clean_city = city.strip() if city else None

    # 2. Guardar la imagen física e insertarla en la BD con la función común
    result = create_and_save_photo(session, file, plant_id, city=clean_city)
    
    # Si el análisis falló, devolver error
    if isinstance(result, dict) and not result.get("success"):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=result.get("error", "No se pudo analizar la planta")
        )
    
    invalidate_cache(f"plants:id:[{plant_id}]")
    invalidate_cache(f"plants:history:[{plant_id}]")
    
    return result

@router.get("/{plant_id}/history", response_model=list[PhotoRead], status_code=status.HTTP_200_OK)
async def read_history(plant_id: int, session: Session = Depends(get_session), current_user: User = Depends(get_current_active_user)):
    cache_key = f"plants:history:[{plant_id}]:{{}}"
    cached = redis.get(cache_key)
    if cached:
        return json.loads(cached)
    
    statement = select(Photo).where(Photo.plant_id == plant_id)
    db_photos = session.exec(statement).all()
    if not db_photos:
        raise HTTPException(status_code=404, detail="No photos found")
    
    result = [PhotoRead.model_validate(p).model_dump(mode="json") for p in db_photos]
    redis.setex(cache_key, 3600, json.dumps(result))  # TTL: 1 hora
    
    return db_photos    
    