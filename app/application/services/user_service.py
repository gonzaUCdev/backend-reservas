from typing import List

from app.application.dto.command.user_commands import RegisterUserCommand, UpdateUserCommand
from app.application.dto.query.queries import ListUsersQuery
from app.application.dto.request.actor import Actor
from app.application.dto.response.results import UserResult
from app.application.mappers.result_mappers import to_user_result
from app.application.ports.input.user_use_case import ManageUsersUseCase
from app.domain.exceptions import (
    BusinessRuleViolation,
    ConflictError,
    NotFoundError,
    PermissionDeniedError,
)
from app.domain.models.user import User
from app.domain.ports.output.password_hasher_port import PasswordHasherPort
from app.domain.ports.output.user_repository_port import UserRepositoryPort
from app.domain.value_objects.email import Email
from app.domain.value_objects.password import PlainPassword
from app.domain.value_objects.role import Role


class UserService(ManageUsersUseCase):
    def __init__(self, users: UserRepositoryPort, hasher: PasswordHasherPort):
        self._users = users
        self._hasher = hasher

    def create(self, actor: Actor, command: RegisterUserCommand) -> UserResult:
        self._require_admin(actor)
        email = Email(command.email)
        if self._users.find_by_email(email):
            raise ConflictError("Ya existe un usuario con ese correo")
        user = User(
            full_name=command.full_name,
            email=email,
            password_hash=self._hasher.hash(PlainPassword(command.password).value),
            role=command.role,
        )
        return to_user_result(self._users.save(user))

    def get(self, actor: Actor, user_id: int) -> UserResult:
        if not actor.is_admin() and actor.id != user_id:
            raise PermissionDeniedError("Solo puedes consultar tu propio usuario")
        return to_user_result(self._find(user_id))

    def list(self, actor: Actor, query: ListUsersQuery) -> List[UserResult]:
        self._require_admin(actor)
        return [to_user_result(u) for u in self._users.find_all(query.skip, query.limit)]

    def update(self, actor: Actor, command: UpdateUserCommand) -> UserResult:
        is_self = actor.id == command.user_id
        if not actor.is_admin() and not is_self:
            raise PermissionDeniedError("Solo puedes modificar tu propio usuario")
        if not actor.is_admin() and (command.role is not None or command.active is not None):
            raise PermissionDeniedError("Solo un administrador puede cambiar el rol o el estado")
        if is_self and actor.is_admin() and (command.active is False or command.role == Role.USER):
            raise BusinessRuleViolation("No puedes desactivarte ni quitarte el rol de administrador")

        user = self._find(command.user_id)
        if command.full_name is not None:
            user.rename(command.full_name)
        if command.password is not None:
            user.password_hash = self._hasher.hash(PlainPassword(command.password).value)
        if command.role is not None:
            user.role = command.role
        if command.active is not None:
            user.active = command.active
        return to_user_result(self._users.save(user))

    def delete(self, actor: Actor, user_id: int) -> None:
        self._require_admin(actor)
        if actor.id == user_id:
            raise BusinessRuleViolation("Un administrador no puede eliminarse a si mismo")
        self._find(user_id)
        self._users.delete(user_id)

    # ---------- helpers ----------

    def _find(self, user_id: int) -> User:
        user = self._users.find_by_id(user_id)
        if user is None:
            raise NotFoundError(f"No existe el usuario con id {user_id}")
        return user

    @staticmethod
    def _require_admin(actor: Actor) -> None:
        if not actor.is_admin():
            raise PermissionDeniedError("Esta operacion es solo para administradores")
