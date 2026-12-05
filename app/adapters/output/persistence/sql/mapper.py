"""Traduce entre el modelo de dominio y las filas de la base de datos."""
from app.adapters.output.persistence.sql.entities import ReservationEntity, UserEntity
from app.domain.models.reservation import Reservation, ReservationStatus
from app.domain.models.user import User
from app.domain.value_objects.email import Email
from app.domain.value_objects.role import Role
from app.domain.value_objects.room_code import RoomCode
from app.domain.value_objects.time_slot import TimeSlot


def user_to_domain(row: UserEntity) -> User:
    return User(
        id=row.id,
        full_name=row.full_name,
        email=Email(row.email),
        password_hash=row.password_hash,
        role=Role(row.role),
        active=row.active,
        created_at=row.created_at,
    )


def user_to_entity(user: User, row: UserEntity | None = None) -> UserEntity:
    row = row or UserEntity()
    row.full_name = user.full_name
    row.email = str(user.email)
    row.password_hash = user.password_hash
    row.role = user.role.value
    row.active = user.active
    row.created_at = user.created_at
    return row


def reservation_to_domain(row: ReservationEntity) -> Reservation:
    return Reservation(
        id=row.id,
        user_id=row.user_id,
        room=RoomCode(row.room),
        slot=TimeSlot(row.day, row.start_time, row.end_time),
        purpose=row.purpose,
        status=ReservationStatus(row.status),
        created_at=row.created_at,
    )


def reservation_to_entity(
    reservation: Reservation, row: ReservationEntity | None = None
) -> ReservationEntity:
    row = row or ReservationEntity()
    row.user_id = reservation.user_id
    row.room = str(reservation.room)
    row.day = reservation.slot.day
    row.start_time = reservation.slot.start
    row.end_time = reservation.slot.end
    row.purpose = reservation.purpose
    row.status = reservation.status.value
    row.created_at = reservation.created_at
    return row
