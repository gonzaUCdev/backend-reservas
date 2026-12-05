from abc import ABC, abstractmethod
from typing import List, Optional

from app.domain.models.user import User
from app.domain.value_objects.email import Email


class UserRepositoryPort(ABC):
    """Puerto de salida: lo que el dominio NECESITA para guardar usuarios, sin decir con que tecnologia."""

    @abstractmethod
    def save(self, user: User) -> User: ...

    @abstractmethod
    def find_by_id(self, user_id: int) -> Optional[User]: ...

    @abstractmethod
    def find_by_email(self, email: Email) -> Optional[User]: ...

    @abstractmethod
    def find_all(self, skip: int, limit: int) -> List[User]: ...

    @abstractmethod
    def delete(self, user_id: int) -> None: ...
