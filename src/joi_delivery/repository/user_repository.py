from __future__ import annotations

from sqlalchemy.orm import Session

from joi_delivery.db.models import UserModel
from joi_delivery.domain.user import User


class UserRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, user_id: str) -> User | None:
        row = self.db.get(UserModel, user_id)
        if not row:
            return None

        return User(
            user_id=row.user_id,
            first_name=row.first_name,
            last_name=row.last_name,
            email=row.email,
            phone_number=row.phone_number,
            username=row.username,
        )

