"""Mappers de aplicacion: convierten modelos de dominio en DTO de respuesta."""
from app.application.dto.response.results import ReservationResult, UserResult
from app.domain.models.reservation import Reservation
from app.domain.models.user import User


def to_user_result(user: User) -> UserResult:
    return UserResult(
        id=user.id,
        full_name=user.full_name,
        email=str(user.email),
        role=user.role.value,
        active=user.active,
        created_at=user.created_at,
    )


def to_reservation_result(reservation: Reservation) -> ReservationResult:
    return ReservationResult(
        id=reservation.id,
        user_id=reservation.user_id,
        room=str(reservation.room),
        day=reservation.slot.day,
        start=reservation.slot.start,
        end=reservation.slot.end,
        duration_minutes=reservation.slot.duration_minutes(),
        purpose=reservation.purpose,
        status=reservation.status.value,
        created_at=reservation.created_at,
    )
