from fastapi import APIRouter, HTTPException, status, Depends, File, UploadFile, Form
from sqlmodel import Session
from app.database import get_session
from app.models.models import User
from app.schemas.schemas import PlantRead, PhotoRead
from app.services.plant_service import PlantService
from app.dependencies.auth import get_current_active_user

router = APIRouter(prefix="/plants", tags=["Plants"])


@router.post("/", response_model=PlantRead, status_code=status.HTTP_201_CREATED)
async def create_plant(
    name: str = Form(""),
    species: str | None = Form(None),
    city: str | None = Form(None),
    file: UploadFile = File(...),
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_active_user),
):
    svc = PlantService(session)
    result = svc.create_plant_with_photo(name, species, city, file)

    if "error" in result:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT if "already exists" in result["error"] else status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=result["error"],
        )
    return result["plant"]


@router.get("/", response_model=list[PlantRead], status_code=status.HTTP_200_OK)
async def read_all_plants(
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_active_user),
):
    svc = PlantService(session)
    plants = svc.get_all_plants()
    if plants is None:
        raise HTTPException(status_code=404, detail="No plants found")
    return plants


@router.get("/{plant_id}", response_model=PlantRead, status_code=status.HTTP_200_OK)
async def read_plant(
    plant_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_active_user),
):
    svc = PlantService(session)
    plant = svc.get_plant_by_id(plant_id)
    if plant is None:
        raise HTTPException(status_code=404, detail="Plant not found")
    return plant


@router.delete("/{plant_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_plant(
    plant_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_active_user),
):
    svc = PlantService(session)
    if not svc.delete_plant(plant_id):
        raise HTTPException(status_code=404, detail="Plant not found")
    return None


@router.post("/{plant_id}/photo", response_model=PhotoRead, status_code=status.HTTP_201_CREATED)
async def upload_plant_photo(
    plant_id: int,
    city: str | None = Form(None),
    file: UploadFile = File(...),
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_active_user),
):
    svc = PlantService(session)
    result = svc.add_photo_to_plant(plant_id, file, city=city)

    if "error" in result:
        status_code_val = status.HTTP_404_NOT_FOUND if "not found" in result["error"].lower() else status.HTTP_422_UNPROCESSABLE_ENTITY
        raise HTTPException(status_code=status_code_val, detail=result["error"])
    return result["photo"]


@router.get("/{plant_id}/history", response_model=list[PhotoRead], status_code=status.HTTP_200_OK)
async def read_history(
    plant_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_active_user),
):
    svc = PlantService(session)
    photos = svc.get_plant_history(plant_id)
    if photos is None:
        raise HTTPException(status_code=404, detail="No photos found")
    return photos
