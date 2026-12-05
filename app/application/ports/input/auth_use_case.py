from abc import ABC, abstractmethod

from app.application.dto.command.user_commands import LoginCommand, RegisterUserCommand
from app.application.dto.request.actor import Actor
from app.application.dto.response.results import TokenResult, UserResult


class AuthUseCase(ABC):
    """Puerto de entrada: lo que la app OFRECE en autenticacion."""

    @abstractmethod
    def register(self, command: RegisterUserCommand) -> UserResult: ...

    @abstractmethod
    def login(self, command: LoginCommand) -> TokenResult: ...

    @abstractmethod
    def authenticate(self, token: str) -> Actor:
        """Valida el token y devuelve quien es el usuario."""
