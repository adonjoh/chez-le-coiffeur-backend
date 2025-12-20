from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple
from app.config.database import get_db_connection


class BaseModel:
    """
    Modèle de base minimaliste pour MySQL (via pymysql).

    Chaque sous‑classe doit définir:
    - table_name: nom de la table MySQL
    - primary_key: clé primaire (par défaut 'id')
    - fields: liste des colonnes manipulables (hors clé auto si nécessaire)

    Ce modèle fournit des opérations CRUD communes et un mapping dict.<
    """

    table_name: str = ""
    primary_key: str = "id"
    fields: List[str] = []

    def __init__(self, **data: Any) -> None:
        self._data: Dict[str, Any] = {}
        # Accepter seulement les champs connus
        for key, value in data.items():
            if key == self.primary_key or key in self.fields:
                self._data[key] = value

    # ---------------------
    # Utilitaires
    # ---------------------
    def to_dict(self) -> Dict[str, Any]:
        return dict(self._data)

    @property
    def id(self) -> Optional[Any]:
        return self._data.get(self.primary_key)

    def set_id(self, value: Any) -> None:
        self._data[self.primary_key] = value

    # ---------------------
    # CRUD
    # ---------------------
    def insert(self) -> Any:
        """Insérer l'objet et retourner la clé primaire."""
        cols: List[str] = [c for c in self.fields if c in self._data]
        values: List[Any] = [self._data[c] for c in cols]

        placeholders = ", ".join(["%s"] * len(cols))
        columns = ", ".join(cols)
        query = f"INSERT INTO {self.table_name} ({columns}) VALUES ({placeholders})"

        with get_db_connection() as conn:
            cur = conn.cursor()
            cur.execute(query, values)
            # Récupérer l'id auto si disponible
            last_id = cur.lastrowid
            if last_id:
                self.set_id(last_id)
            return last_id

    def update(self, **updates: Any) -> int:
        """Mettre à jour l'objet dans la base. Retourne le nombre de lignes."""
        if self.id is None:
            raise ValueError("Impossible d'update: clé primaire absente")

        # Ne garder que les champs connus
        for k, v in list(updates.items()):
            if k != self.primary_key and k in self.fields:
                self._data[k] = v
            else:
                updates.pop(k, None)

        if not updates:
            return 0

        set_parts = []
        values: List[Any] = []
        for col, val in updates.items():
            set_parts.append(f"{col}=%s")
            values.append(val)

        values.append(self.id)
        set_clause = ", ".join(set_parts)
        query = f"UPDATE {self.table_name} SET {set_clause} WHERE {self.primary_key}=%s"

        with get_db_connection() as conn:
            cur = conn.cursor()
            cur.execute(query, values)
            return cur.rowcount

    def delete(self) -> int:
        """Supprimer l'objet par clé primaire."""
        if self.id is None:
            raise ValueError("Impossible de supprimer: clé primaire absente")
        query = f"DELETE FROM {self.table_name} WHERE {self.primary_key}=%s"
        with get_db_connection() as conn:
            cur = conn.cursor()
            cur.execute(query, (self.id,))
            return cur.rowcount

    # ---------------------
    # Classmethods - lecture
    # ---------------------
    @classmethod
    def get_by_id(cls, pk: Any) -> Optional["BaseModel"]:
        query = f"SELECT * FROM {cls.table_name} WHERE {cls.primary_key}=%s"
        with get_db_connection() as conn:
            cur = conn.cursor()
            cur.execute(query, (pk,))
            row = cur.fetchone()
            if not row:
                return None
            return cls(**row)

    @classmethod
    def list(
        cls,
        filters: Optional[Dict[str, Any]] = None,
        limit: Optional[int] = None,
        offset: Optional[int] = None,
        order_by: Optional[str] = None,
        order: str = "ASC",
    ) -> List["BaseModel"]:
        """Lister avec filtres simples (=) et pagination."""
        where_parts: List[str] = []
        values: List[Any] = []
        if filters:
            for col, val in filters.items():
                where_parts.append(f"{col}=%s")
                values.append(val)
        where_clause = f" WHERE {' AND '.join(where_parts)}" if where_parts else ""

        order_clause = f" ORDER BY {order_by} {order}" if order_by else ""
        limit_clause = ""
        if limit is not None:
            limit_clause += f" LIMIT {int(limit)}"
        if offset is not None:
            limit_clause += f" OFFSET {int(offset)}"

        query = f"SELECT * FROM {cls.table_name}{where_clause}{order_clause}{limit_clause}"
        with get_db_connection() as conn:
            cur = conn.cursor()
            cur.execute(query, values)
            rows = cur.fetchall() or []
            return [cls(**row) for row in rows]

    @classmethod
    def count(cls, filters: Optional[Dict[str, Any]] = None) -> int:
        where_parts: List[str] = []
        values: List[Any] = []
        if filters:
            for col, val in filters.items():
                where_parts.append(f"{col}=%s")
                values.append(val)
        where_clause = f" WHERE {' AND '.join(where_parts)}" if where_parts else ""
        query = f"SELECT COUNT(*) AS c FROM {cls.table_name}{where_clause}"
        with get_db_connection() as conn:
            cur = conn.cursor()
            cur.execute(query, values)
            row = cur.fetchone()
            return int(row.get("c", 0)) if row else 0