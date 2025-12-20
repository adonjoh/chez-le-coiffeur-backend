from typing import List
from app.models.base import BaseModel


class Salon(BaseModel):
    """Salon de coiffure."""

    table_name: str = "salons"
    primary_key: str = "id"
    fields: List[str] = [
        "owner_id",  # user.id du propriétaire
        "name",
        "description",
        "address",
        "city",
        "latitude",
        "longitude",
        "phone",
        "email",
        "is_verified",
        "rating",
        "opening_hours",  # JSON ou texte
        "created_at",
        "updated_at",
    ]