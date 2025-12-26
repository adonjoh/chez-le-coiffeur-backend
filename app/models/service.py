from typing import List
from app.models.base import BaseModel


class Service(BaseModel):
    """Prestation proposée par un salon."""

    table_name: str = "services"
    primary_key: str = "id"
    fields: List[str] = [
        "salon_id",
        "name",
        "description",
        "duration_minutes",
        "price",
        "currency",
        "is_active",
        "created_at",
        "updated_at",
    ]