"""Request: el contexto de QUIEN hace la peticion (sale del JWT)."""
from dataclasses import dataclass

from app.domain.models.user import User


@dataclass(frozen=True)
class Actor:
    user: User

    @property
    def id(self) -> int:
        return self.user.id

    def is_admin(self) -> bool:
        return self.user.is_admin()
