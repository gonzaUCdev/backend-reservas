from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

from app.common.clock import now_local
from app.domain.exceptions import BusinessRuleViolation
from app.domain.value_objects.email import Email
from app.domain.value_objects.role import Role


@dataclass
class User:
    """Modelo de dominio del usuario. Guarda el HASH, nunca la contrasena."""

    full_name: str
    email: Email
    password_hash: str
    role: Role = Role.USER
    active: bool = True
    id: Optional[int] = None
    created_at: datetime = field(default_factory=now_local)

    def __post_init__(self):
        self.full_name = self.full_name.strip()
        if len(self.full_name) < 3:
            raise BusinessRuleViolation("El nombre debe tener al menos 3 caracteres")

    def is_admin(self) -> bool:
        return self.role == Role.ADMIN

    def rename(self, full_name: str) -> None:
        if len(full_name.strip()) < 3:
            raise BusinessRuleViolation("El nombre debe tener al menos 3 caracteres")
        self.full_name = full_name.strip()
