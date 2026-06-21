from datetime import datetime
from sqlmodel import SQLModel

# --- NESTED SCHEMAS ---
class CareRecommendation(SQLModel):
    watering: str
    light: str
    ph: str
    temperature: str
    fertilizer: str

# --- PLANTS ---
class PlantBase(SQLModel):
    name: str | None = None
    species: str | None = None

class PlantCreate(PlantBase):
    pass

# --- PHOTOS --- 
class PhotoBase(SQLModel):
    plant_id: int
    image_path: str
    health_status: str
    possible_issue: str
    care_recommendation: CareRecommendation
    ai_response: str

class PhotoCreate(PhotoBase):
    pass

class PhotoRead(PhotoBase):
    id: int
    created_at: datetime

# --- PLANTS ---
class PlantBase(SQLModel):
    name: str
    species: str | None = None

class PlantCreate(PlantBase):
    pass

class PlantRead(PlantBase):
    id: int
    created_at: datetime
    photos: list[PhotoRead] = []    
