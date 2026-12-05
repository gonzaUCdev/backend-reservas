from datetime import datetime, timedelta, timezone

import jwt

from app.domain.exceptions import AuthenticationError
from app.domain.models.user import User
from app.domain.ports.output.token_provider_port import TokenClaims, TokenProviderPort
from app.domain.value_objects.role import Role


class JwtTokenProvider(TokenProviderPort):
    """Adaptador: emite y valida JSON Web Tokens firmados con HS256."""

    def __init__(self, secret: str, algorithm: str = "HS256", expires_minutes: int = 60):
        self._secret = secret
        self._algorithm = algorithm
        self._expires_minutes = expires_minutes

    @property
    def expires_in_seconds(self) -> int:
        return self._expires_minutes * 60

    def issue(self, user: User) -> str:
        now = datetime.now(timezone.utc)
        payload = {
            "sub": str(user.id),           # a quien pertenece el token
            "role": user.role.value,       # que puede hacer
            "iat": now,                    # cuando se emitio
            "exp": now + timedelta(minutes=self._expires_minutes),  # cuando vence
        }
        return jwt.encode(payload, self._secret, algorithm=self._algorithm)

    def read(self, token: str) -> TokenClaims:
        try:
            payload = jwt.decode(token, self._secret, algorithms=[self._algorithm])
        except jwt.ExpiredSignatureError:
            raise AuthenticationError("El token expiro, inicia sesion de nuevo")
        except jwt.InvalidTokenError:
            raise AuthenticationError("Token invalido")
        return TokenClaims(user_id=int(payload["sub"]), role=Role(payload["role"]))
