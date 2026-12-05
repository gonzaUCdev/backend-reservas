from fastapi import APIRouter, Depends, status

from app.application.dto.command.user_commands import LoginCommand
from app.application.dto.request.actor import Actor
from app.application.mappers.result_mappers import to_user_result
from app.application.ports.input.auth_use_case import AuthUseCase
from app.config.dependencies import get_auth_use_case
from app.entrypoints.rest.v1.dto.requests import LoginRequest, RegisterRequest
from app.entrypoints.rest.v1.dto.responses import ErrorResponse, TokenResponse, UserResponse
from app.entrypoints.rest.v1.mappers.api_mappers import (
    to_register_command,
    to_token_response,
    to_user_response,
)
from app.entrypoints.rest.v1.security import get_current_actor

router = APIRouter(prefix="/api/v1/auth", tags=["1. Autenticacion"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Registro publico (siempre crea rol USER)",
    responses={409: {"model": ErrorResponse}, 422: {"model": ErrorResponse}},
)
def register(body: RegisterRequest, auth: AuthUseCase = Depends(get_auth_use_case)):
    return to_user_response(auth.register(to_register_command(body)))


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Inicia sesion y devuelve el JWT",
    description="Copia el `access_token`, pulsa **Authorize** arriba y pegalo.",
    responses={401: {"model": ErrorResponse}},
)
def login(body: LoginRequest, auth: AuthUseCase = Depends(get_auth_use_case)):
    result = auth.login(LoginCommand(email=body.email, password=body.password))
    return to_token_response(result)


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Quien soy (lee el usuario del JWT)",
    responses={401: {"model": ErrorResponse}},
)
def me(actor: Actor = Depends(get_current_actor)):
    return to_user_response(to_user_result(actor.user))
