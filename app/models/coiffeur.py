from typing import List
from app.models.base import BaseModel


class Coiffeur(BaseModel):
    """Employé/coiffeur d'un salon."""

    table_name: str = "coiffeurs"
    primary_key: str = "id"
    fields: List[str] = [
        "salon_id",
        "name",
        "email",
        "phone",
        "speciality",  # tresses, barber, coloration, etc.
        "is_active",
        "avatar_url",
        "created_at",
        "updated_at",
    ]