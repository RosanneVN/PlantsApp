from datetime import datetime
from sqlmodel import SQLModel, Field
from pydantic import EmailStr, field_validator
import re

# --- NESTED SCHEMAS ---
class CareRecommendation(SQLModel):
    watering: str
    light: str
    ph: str
    temperature: str
    fertilizer: str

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
    name: str | None = None
    species: str | None = None
    health_percentage: int | None = None

class PlantCreate(PlantBase):
    pass

class PlantRead(PlantBase):
    id: int
    created_at: datetime
    photos: list[PhotoRead] = []    


# ---------------------------------------------------------------------------
# Autenticación
# ---------------------------------------------------------------------------

class UserCreate(SQLModel):
    """
    Datos que el cliente envía para registrar un usuario nuevo.
    La contraseña llega en texto plano — el servicio se encarga de hashearla.
    """
    username: str = Field(min_length=3, max_length=30)
    full_name: str = Field(min_length=2, max_length=100)
    email: EmailStr                                      # valida formato real de email
    password: str = Field(min_length=8, max_length=72)  # bcrypt trunca silenciosamente a partir de 72 bytes

    @field_validator("username")
    @classmethod
    def username_alphanumeric(cls, v: str) -> str:
        """
        El username solo puede tener letras, números y guión bajo.
        Evita inyecciones y caracteres problemáticos.
        """
        if not re.match(r"^[a-zA-Z0-9_]+$", v):
            raise ValueError("El username solo puede contener letras, números y guión bajo (_)")
        return v.lower()  # guardamos siempre en minúsculas


class UserRead(SQLModel):
    """
    Datos públicos del usuario que se devuelven al cliente.
    Nunca incluye la contraseña, ni siquiera el hash.
    """
    id: int
    username: str
    full_name: str
    email: str
    disabled: bool
    created_at: datetime


class Token(SQLModel):
    """Respuesta del endpoint /auth/token al hacer login correctamente."""
    access_token: str
    token_type: str = "bearer"



class TokenData(SQLModel):
    """
    Payload interno extraído del JWT después de decodificarlo.
    Solo contiene el username (campo estándar 'sub' del JWT).
    """
    username: str | None = None
