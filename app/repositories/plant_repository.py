from sqlmodel import Session, select
from app.models.models import Plant


class PlantRepository:
    """Solo contiene consultas a la base de datos sobre Plant."""

    def __init__(self, session: Session):
        self.session = session

    def get_by_id(self, plant_id: int) -> Plant | None:
        return self.session.get(Plant, plant_id)

    def get_by_name(self, name: str) -> Plant | None:
        statement = select(Plant).where(Plant.name == name)
        return self.session.exec(statement).first()

    def get_all(self) -> list[Plant]:
        statement = select(Plant)
        return list(self.session.exec(statement).all())

    def create(self, name: str | None = None, species: str | None = None) -> Plant:
        plant = Plant(name=name, species=species)
        self.session.add(plant)
        self.session.flush()
        return plant

    def update_health(self, plant: Plant, health_percentage: int | None) -> Plant:
        plant.health_percentage = health_percentage
        self.session.add(plant)
        return plant

    def update_names(
        self, plant: Plant, name: str | None = None, species: str | None = None
    ) -> Plant:
        if name is not None:
            plant.name = name
        if species is not None:
            plant.species = species
        self.session.add(plant)
        return plant

    def delete(self, plant: Plant) -> None:
        self.session.delete(plant)
        self.session.commit()
