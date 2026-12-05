from typing import List

from fastapi import APIRouter, Depends, Query, status

from app.application.dto.query.queries import ListUsersQuery
from app.application.dto.request.actor import Actor
from app.application.ports.input.user_use_case import ManageUsersUseCase
from app.config.dependencies import get_users_use_case
from app.domain.value_objects.role import Role
from app.entrypoints.rest.v1.dto.requests import UserCreateRequest, UserUpdateRequest
from app.entrypoints.rest.v1.dto.responses import ErrorResponse, UserResponse
from app.entrypoints.rest.v1.mappers.api_mappers import (
    to_create_user_command,
    to_update_user_command,
    to_user_response,
)
from app.entrypoints.rest.v1.security import get_current_actor, require_roles

router = APIRouter(
    prefix="/api/v1/users",
    tags=["2. Usuarios"],
    responses={401: {"model": ErrorResponse}, 403: {"model": ErrorResponse}},
)

only_admin = require_roles(Role.ADMIN)


@router.post("", response_model=UserResponse, status_code=status.HTTP_201_CREATED,
             summary="Crear usuario con cualquier rol (solo ADMIN)")
def create_user(
    body: UserCreateRequest,
    actor: Actor = Depends(only_admin),
    users: ManageUsersUseCase = Depends(get_users_use_case),
):
    return to_user_response(users.create(actor, to_create_user_command(body)))


@router.get("", response_model=List[UserResponse], summary="Listar usuarios (solo ADMIN)")
def list_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    actor: Actor = Depends(only_admin),
    users: ManageUsersUseCase = Depends(get_users_use_case),
):
    return [to_user_response(u) for u in users.list(actor, ListUsersQuery(skip, limit))]


@router.get("/{user_id}", response_model=UserResponse,
            summary="Consultar un usuario (ADMIN cualquiera, USER solo a si mismo)")
def get_user(
    user_id: int,
    actor: Actor = Depends(get_current_actor),
    users: ManageUsersUseCase = Depends(get_users_use_case),
):
    return to_user_response(users.get(actor, user_id))


@router.put("/{user_id}", response_model=UserResponse,
            summary="Actualizar usuario (USER solo nombre/clave propios; ADMIN todo)")
def update_user(
    user_id: int,
    body: UserUpdateRequest,
    actor: Actor = Depends(get_current_actor),
    users: ManageUsersUseCase = Depends(get_users_use_case),
):
    return to_user_response(users.update(actor, to_update_user_command(user_id, body)))


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT,
               summary="Eliminar usuario y sus reservas (solo ADMIN)")
def delete_user(
    user_id: int,
    actor: Actor = Depends(only_admin),
    users: ManageUsersUseCase = Depends(get_users_use_case),
):
    users.delete(actor, user_id)
