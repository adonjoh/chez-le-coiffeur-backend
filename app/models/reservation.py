from typing import List
from app.models.base import BaseModel


class Reservation(BaseModel):
    """Réservation d’un service dans un salon."""

    table_name: str = "reservations"
    primary_key: str = "id"
    fields: List[str] = [
        "user_id",
        "salon_id",
        "coiffeur_id",
        "service_id",
        "scheduled_at",  # datetime
        "status",  # PENDING, CONFIRMED, IN_PROGRESS, COMPLETED, CANCELLED
        "total_price",
        "currency",
        "payment_status",  # UNPAID, PAID, REFUNDED
        "created_at",
        "updated_at",
    ]