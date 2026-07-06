from sqlmodel import Session, select
from app.models.models import Photo


class PhotoRepository:
    """Solo contiene consultas a la base de datos sobre Photo."""

    def __init__(self, session: Session):
        self.session = session

    def get_by_plant_id(self, plant_id: int) -> list[Photo]:
        statement = select(Photo).where(Photo.plant_id == plant_id)
        return list(self.session.exec(statement).all())

    def create(
        self,
        plant_id: int,
        image_path: str,
        health_status: str,
        health_percentage: int | None,
        possible_issue: str,
        care_recommendation: dict,
        ai_response: str,
        **extra_fields,
    ) -> Photo:
        photo = Photo(
            plant_id=plant_id,
            image_path=image_path,
            health_status=health_status,
            health_percentage=health_percentage,
            possible_issue=possible_issue,
            care_recommendation=care_recommendation,
            ai_response=ai_response,
            **extra_fields,
        )
        self.session.add(photo)
        self.session.commit()
        self.session.refresh(photo)
        return photo
