from datetime import datetime
from typing import Callable, List

from app.application.dto.command.reservation_commands import (
    CreateReservationCommand,
    UpdateReservationCommand,
)
from app.application.dto.query.queries import ListReservationsQuery
from app.application.dto.request.actor import Actor
from app.application.dto.response.results import ReservationResult
from app.application.mappers.result_mappers import to_reservation_result
from app.application.ports.input.reservation_use_case import ManageReservationsUseCase
from app.common.clock import now_local
from app.domain.exceptions import NotFoundError, PermissionDeniedError
from app.domain.models.reservation import Reservation, ReservationStatus
from app.domain.ports.output.reservation_repository_port import ReservationRepositoryPort
from app.domain.value_objects.room_code import RoomCode
from app.domain.value_objects.time_slot import TimeSlot


class ReservationService(ManageReservationsUseCase):
    def __init__(
        self,
        reservations: ReservationRepositoryPort,
        clock: Callable[[], datetime] = now_local,
    ):
        self._reservations = reservations
        self._clock = clock

    def create(self, actor: Actor, command: CreateReservationCommand) -> ReservationResult:
        # 1. Construir el modelo: los Value Objects validan sala, horario y duracion
        reservation = Reservation(
            user_id=actor.id,
            room=RoomCode(command.room),
            slot=TimeSlot(command.day, command.start, command.end),
            purpose=command.purpose,
        )
        now = self._clock()
        # 2. Reglas del caso que necesitan datos guardados (se piden por el puerto de salida)
        reservation.ensure_is_in_future(now)
        Reservation.ensure_user_has_quota(self._reservations.count_active_from(actor.id, now))
        reservation.ensure_no_conflict(
            self._reservations.find_active_by_room_and_day(reservation.room, reservation.slot.day)
        )
        # 3. Guardar usando el puerto (no sabemos si es SQLite, Postgres o Mongo)
        return to_reservation_result(self._reservations.save(reservation))

    def get(self, actor: Actor, reservation_id: int) -> ReservationResult:
        return to_reservation_result(self._find_owned(actor, reservation_id))

    def list(self, actor: Actor, query: ListReservationsQuery) -> List[ReservationResult]:
        found = self._reservations.find_all(
            user_id=None if actor.is_admin() else actor.id,  # el usuario comun solo ve las suyas
            room=RoomCode(query.room) if query.room else None,
            status=ReservationStatus(query.status.upper()) if query.status else None,
            day=query.day,
        )
        return [to_reservation_result(r) for r in found]

    def update(self, actor: Actor, command: UpdateReservationCommand) -> ReservationResult:
        reservation = self._find_owned(actor, command.reservation_id)
        reservation.reschedule(
            room=RoomCode(command.room),
            slot=TimeSlot(command.day, command.start, command.end),
            purpose=command.purpose,
        )
        reservation.ensure_is_in_future(self._clock())
        reservation.ensure_no_conflict(
            self._reservations.find_active_by_room_and_day(reservation.room, reservation.slot.day)
        )
        return to_reservation_result(self._reservations.save(reservation))

    def cancel(self, actor: Actor, reservation_id: int) -> ReservationResult:
        reservation = self._find_owned(actor, reservation_id)
        reservation.cancel()
        return to_reservation_result(self._reservations.save(reservation))

    def delete(self, actor: Actor, reservation_id: int) -> None:
        self._find_owned(actor, reservation_id)
        self._reservations.delete(reservation_id)

    # ---------- helpers ----------

    def _find_owned(self, actor: Actor, reservation_id: int) -> Reservation:
        reservation = self._reservations.find_by_id(reservation_id)
        if reservation is None:
            raise NotFoundError(f"No existe la reserva con id {reservation_id}")
        if not reservation.can_be_managed_by(actor.user):
            raise PermissionDeniedError("No puedes gestionar reservas de otro usuario")
        return reservation
