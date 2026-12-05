"""Seguridad de las rutas: aqui se lee y valida el JWT, y aqui se exige el rol."""
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.application.dto.request.actor import Actor
from app.application.ports.input.auth_use_case import AuthUseCase
from app.config.dependencies import get_auth_use_case
from app.domain.exceptions import AuthenticationError, PermissionDeniedError
from app.domain.value_objects.role import Role

# Esto es lo que hace aparecer el boton "Authorize" en Swagger
bearer_scheme = HTTPBearer(
    auto_error=False,
    description="Pega aqui el access_token que devuelve /api/v1/auth/login",
)


def get_current_actor(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    auth: AuthUseCase = Depends(get_auth_use_case),
) -> Actor:
    """1) Exige el header 'Authorization: Bearer <token>'  2) valida firma y expiracion."""
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise AuthenticationError("Falta el token. Envia el header Authorization: Bearer <token>")
    return auth.authenticate(credentials.credentials)


def require_roles(*roles: Role):
    """Fabrica de dependencias: protege una ruta para ciertos roles."""

    def checker(actor: Actor = Depends(get_current_actor)) -> Actor:
        if actor.user.role not in roles:
            raise PermissionDeniedError(
                f"Necesitas rol {' o '.join(r.value for r in roles)} para esta operacion"
            )
        return actor

    return checker
