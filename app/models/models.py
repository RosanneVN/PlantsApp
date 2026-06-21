from sqlmodel import SQLModel, Field, Column, JSON, Relationship
from datetime import datetime

class Plant(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str | None = None
    species: str | None = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relación con fotos
    photos: list["Photo"] = Relationship(back_populates="plant", sa_relationship_kwargs={"cascade": "all, delete-orphan"})

class Photo(SQLModel, table=True):    
    id: int | None = Field(default=None, primary_key=True)    
    plant_id: int = Field(foreign_key="plant.id") 
    image_path: str
    health_status: str    
    possible_issue: str
    care_recommendation: dict = Field(default={}, sa_column=Column(JSON))
    ai_response: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relación inversa
    plant: Plant = Relationship(back_populates="photos")   
