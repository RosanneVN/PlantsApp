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
    health_percentage: int | None = None
    possible_issue: str
    care_recommendation: CareRecommendation
    ai_response: str
    city: str | None = None
    temperature: float | None = None
    humidity: float | None = None
    uv_index: float | None = None
    precipitation: float | None = None
    precipitation_sum: float | None = None
    sunshine_duration: float | None = None
   
    

class PhotoCreate(PhotoBase):
    pass

class PhotoRead(PhotoBase):
    id: int
    created_at: datetime

# --- PLANTS ---
class PlantBase(SQLModel):
    name: str
    species: str | None = None
    health_percentage: int | None = None

class PlantCreate(PlantBase):
    pass

class PlantRead(PlantBase):
    id: int
    created_at: datetime
    photos: list[PhotoRead] = []    
