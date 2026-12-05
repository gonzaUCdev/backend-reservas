from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.adapters.output.persistence.sql.entities import UserEntity
from app.adapters.output.persistence.sql.mapper import user_to_domain, user_to_entity
from app.domain.models.user import User
from app.domain.ports.output.user_repository_port import UserRepositoryPort
from app.domain.value_objects.email import Email


class UserSqlAdapter(UserRepositoryPort):
    """Adaptador de salida: implementa el puerto usando SQLAlchemy."""

    def __init__(self, session: Session):
        self._session = session

    def save(self, user: User) -> User:
        row = self._session.get(UserEntity, user.id) if user.id else None
        row = user_to_entity(user, row)
        self._session.add(row)
        self._session.commit()
        self._session.refresh(row)
        return user_to_domain(row)

    def find_by_id(self, user_id: int) -> Optional[User]:
        row = self._session.get(UserEntity, user_id)
        return user_to_domain(row) if row else None

    def find_by_email(self, email: Email) -> Optional[User]:
        row = self._session.scalar(select(UserEntity).where(UserEntity.email == str(email)))
        return user_to_domain(row) if row else None

    def find_all(self, skip: int, limit: int) -> List[User]:
        rows = self._session.scalars(
            select(UserEntity).order_by(UserEntity.id).offset(skip).limit(limit)
        )
        return [user_to_domain(r) for r in rows]

    def delete(self, user_id: int) -> None:
        row = self._session.get(UserEntity, user_id)
        if row:
            self._session.delete(row)
            self._session.commit()
