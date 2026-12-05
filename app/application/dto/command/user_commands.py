"""Commands: datos de entrada para operaciones que CAMBIAN algo (crear, actualizar, login)."""
from dataclasses import dataclass
from typing import Optional

from app.domain.value_objects.role import Role


@dataclass(frozen=True)
class RegisterUserCommand:
    full_name: str
    email: str
    password: str
    role: Role = Role.USER


@dataclass(frozen=True)
class UpdateUserCommand:
    user_id: int
    full_name: Optional[str] = None
    password: Optional[str] = None
    role: Optional[Role] = None
    active: Optional[bool] = None


@dataclass(frozen=True)
class LoginCommand:
    email: str
    password: str
