from typing import List
from app.models.base import BaseModel


class User(BaseModel):
    """Utilisateur de l'application (client ou propriétaire)."""

    table_name: str = "users"
    primary_key: str = "id"
    fields: List[str] = [
        "name",
        "email",
        "phone",
        "password_hash",
        "role",  # 'CLIENT', 'COIFFEURE', 'ADMIN', etc.
        "status",  # 'ACTIVE', 'SUSPENDED', 'DELETED'
        "avatar_url",
        "created_at",
        "updated_at",
    ]