from app.application.dto.command.user_commands import LoginCommand, RegisterUserCommand
from app.application.dto.request.actor import Actor
from app.application.dto.response.results import TokenResult, UserResult
from app.application.mappers.result_mappers import to_user_result
from app.application.ports.input.auth_use_case import AuthUseCase
from app.domain.exceptions import AuthenticationError, ConflictError
from app.domain.models.user import User
from app.domain.ports.output.password_hasher_port import PasswordHasherPort
from app.domain.ports.output.token_provider_port import TokenProviderPort
from app.domain.ports.output.user_repository_port import UserRepositoryPort
from app.domain.value_objects.email import Email
from app.domain.value_objects.password import PlainPassword
from app.domain.value_objects.role import Role


class AuthService(AuthUseCase):
    def __init__(
        self,
        users: UserRepositoryPort,
        hasher: PasswordHasherPort,
        tokens: TokenProviderPort,
    ):
        self._users = users
        self._hasher = hasher
        self._tokens = tokens

    def register(self, command: RegisterUserCommand) -> UserResult:
        # El registro publico SIEMPRE crea usuarios comunes, aunque manden role=ADMIN
        email = Email(command.email)
        if self._users.find_by_email(email):
            raise ConflictError("Ya existe un usuario con ese correo")
        password = PlainPassword(command.password)
        user = User(
            full_name=command.full_name,
            email=email,
            password_hash=self._hasher.hash(password.value),
            role=Role.USER,
        )
        return to_user_result(self._users.save(user))

    def login(self, command: LoginCommand) -> TokenResult:
        # Mismo mensaje si falla el correo o la clave: no le damos pistas a un atacante
        invalid = AuthenticationError("Correo o contrasena incorrectos")
        try:
            email = Email(command.email)
        except Exception:
            raise invalid
        user = self._users.find_by_email(email)
        if user is None or not self._hasher.verify(command.password, user.password_hash):
            raise invalid
        if not user.active:
            raise AuthenticationError("El usuario esta inactivo")
        return TokenResult(
            access_token=self._tokens.issue(user),
            token_type="bearer",
            expires_in=self._tokens.expires_in_seconds,
            user=to_user_result(user),
        )

    def authenticate(self, token: str) -> Actor:
        claims = self._tokens.read(token)
        user = self._users.find_by_id(claims.user_id)
        if user is None or not user.active:
            raise AuthenticationError("El usuario del token ya no existe o esta inactivo")
        return Actor(user=user)
