from typing import List
from app.models.base import BaseModel


class Payment(BaseModel):
    """Paiement d’une réservation (Mobile Money, Orange, MTN)."""

    table_name: str = "payments"
    primary_key: str = "id"
    fields: List[str] = [
        "reservation_id",
        "provider",  # ORANGE_MONEY, MTN_MOMO, CASH
        "transaction_id",
        "amount",
        "currency",
        "status",  # PENDING, SUCCESS, FAILED, REFUNDED
        "raw_payload",  # JSON/texte reçu du provider
        "created_at",
        "updated_at",
    ]