from abc import ABC, abstractmethod
from typing import List

from app.application.dto.command.user_commands import RegisterUserCommand, UpdateUserCommand
from app.application.dto.query.queries import ListUsersQuery
from app.application.dto.request.actor import Actor
from app.application.dto.response.results import UserResult


class ManageUsersUseCase(ABC):
    """Puerto de entrada: CRUD de usuarios."""

    @abstractmethod
    def create(self, actor: Actor, command: RegisterUserCommand) -> UserResult: ...

    @abstractmethod
    def get(self, actor: Actor, user_id: int) -> UserResult: ...

    @abstractmethod
    def list(self, actor: Actor, query: ListUsersQuery) -> List[UserResult]: ...

    @abstractmethod
    def update(self, actor: Actor, command: UpdateUserCommand) -> UserResult: ...

    @abstractmethod
    def delete(self, actor: Actor, user_id: int) -> None: ...
