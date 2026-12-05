"""Mappers del entrypoint: HTTP request -> command, y result -> HTTP response."""
from app.application.dto.command.reservation_commands import (
    CreateReservationCommand,
    UpdateReservationCommand,
)
from app.application.dto.command.user_commands import RegisterUserCommand, UpdateUserCommand
from app.application.dto.response.results import ReservationResult, TokenResult, UserResult
from app.entrypoints.rest.v1.dto.requests import (
    RegisterRequest,
    ReservationRequest,
    UserCreateRequest,
    UserUpdateRequest,
)
from app.entrypoints.rest.v1.dto.responses import ReservationResponse, TokenResponse, UserResponse


def to_register_command(body: RegisterRequest) -> RegisterUserCommand:
    return RegisterUserCommand(full_name=body.full_name, email=body.email, password=body.password)


def to_create_user_command(body: UserCreateRequest) -> RegisterUserCommand:
    return RegisterUserCommand(
        full_name=body.full_name, email=body.email, password=body.password, role=body.role
    )


def to_update_user_command(user_id: int, body: UserUpdateRequest) -> UpdateUserCommand:
    return UpdateUserCommand(user_id=user_id, **body.model_dump(exclude_unset=True))


def to_create_reservation_command(body: ReservationRequest) -> CreateReservationCommand:
    return CreateReservationCommand(
        room=body.room, day=body.day, start=body.start_time, end=body.end_time, purpose=body.purpose
    )


def to_update_reservation_command(rid: int, body: ReservationRequest) -> UpdateReservationCommand:
    return UpdateReservationCommand(
        reservation_id=rid, room=body.room, day=body.day,
        start=body.start_time, end=body.end_time, purpose=body.purpose,
    )


def to_user_response(result: UserResult) -> UserResponse:
    return UserResponse(**result.__dict__)


def to_token_response(result: TokenResult) -> TokenResponse:
    return TokenResponse(
        access_token=result.access_token,
        token_type=result.token_type,
        expires_in=result.expires_in,
        user=to_user_response(result.user),
    )


def to_reservation_response(result: ReservationResult) -> ReservationResponse:
    data = dict(result.__dict__)
    data["start_time"] = data.pop("start")
    data["end_time"] = data.pop("end")
    return ReservationResponse(**data)
