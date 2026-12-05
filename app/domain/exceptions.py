"""Excepciones del dominio. No saben nada de HTTP: el entrypoint decide el codigo de estado."""


class DomainError(Exception):
    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


class BusinessRuleViolation(DomainError):
    """Se rompio una regla del caso (horario, duracion, limite de reservas...)."""


class NotFoundError(DomainError):
    """El recurso pedido no existe."""


class ConflictError(DomainError):
    """Choque con datos existentes (correo repetido, sala ocupada)."""


class AuthenticationError(DomainError):
    """Credenciales o token invalidos."""


class PermissionDeniedError(DomainError):
    """El usuario esta autenticado pero no tiene permiso para esa operacion."""
