"""Inyeccion de dependencias: aqui se conecta cada puerto con su adaptador.

Es el UNICO lugar que conoce a la vez los servicios y las tecnologias concretas.
Si manana cambio SQL por Mongo, solo cambio este archivo y el adaptador.
"""
from fastapi import Depends
from sqlalchemy.orm import Session

from app.adapters.output.persistence.sql.config import get_session
from app.adapters.output.persistence.sql.reservation_sql_adapter import ReservationSqlAdapter
from app.adapters.output.persistence.sql.user_sql_adapter import UserSqlAdapter
from app.adapters.output.security.bcrypt_password_hasher import BcryptPasswordHasher
from app.adapters.output.security.jwt_token_provider import JwtTokenProvider
from app.application.ports.input.auth_use_case import AuthUseCase
from app.application.ports.input.reservation_use_case import ManageReservationsUseCase
from app.application.ports.input.user_use_case import ManageUsersUseCase
from app.application.services.auth_service import AuthService
from app.application.services.reservation_service import ReservationService
from app.application.services.user_service import UserService
from app.config.settings import settings

_hasher = BcryptPasswordHasher()
_tokens = JwtTokenProvider(
    secret=settings.jwt_secret,
    algorithm=settings.jwt_algorithm,
    expires_minutes=settings.jwt_expires_minutes,
)


def get_auth_use_case(session: Session = Depends(get_session)) -> AuthUseCase:
    return AuthService(UserSqlAdapter(session), _hasher, _tokens)


def get_users_use_case(session: Session = Depends(get_session)) -> ManageUsersUseCase:
    return UserService(UserSqlAdapter(session), _hasher)


def get_reservations_use_case(
    session: Session = Depends(get_session),
) -> ManageReservationsUseCase:
    return ReservationService(ReservationSqlAdapter(session))


def get_password_hasher() -> BcryptPasswordHasher:
    return _hasher
