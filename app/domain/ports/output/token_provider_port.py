from abc import ABC, abstractmethod
from dataclasses import dataclass

from app.domain.models.user import User
from app.domain.value_objects.role import Role


@dataclass(frozen=True)
class TokenClaims:
    user_id: int
    role: Role


class TokenProviderPort(ABC):
    """Puerto de salida: emitir y leer tokens (el adaptador usa JWT)."""

    @abstractmethod
    def issue(self, user: User) -> str: ...

    @abstractmethod
    def read(self, token: str) -> TokenClaims:
        """Devuelve los datos del token o lanza AuthenticationError."""

    @property
    @abstractmethod
    def expires_in_seconds(self) -> int: ...
