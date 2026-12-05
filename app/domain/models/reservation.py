from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Iterable, Optional

from app.common.clock import now_local
from app.domain.constants import MAX_ACTIVE_RESERVATIONS_PER_USER
from app.domain.exceptions import BusinessRuleViolation, ConflictError
from app.domain.models.user import User
from app.domain.value_objects.room_code import RoomCode
from app.domain.value_objects.time_slot import TimeSlot


class ReservationStatus(str, Enum):
    ACTIVE = "ACTIVE"
    CANCELLED = "CANCELLED"


@dataclass
class Reservation:
    """Entidad principal del caso: la reserva de una sala de estudio (Usuario 1 -> N Reservas)."""

    user_id: int
    room: RoomCode
    slot: TimeSlot
    purpose: str
    status: ReservationStatus = ReservationStatus.ACTIVE
    id: Optional[int] = None
    created_at: datetime = field(default_factory=now_local)

    def __post_init__(self):
        self.purpose = self.purpose.strip()
        if not 3 <= len(self.purpose) <= 200:
            raise BusinessRuleViolation("El motivo debe tener entre 3 y 200 caracteres")

    # ---------- Reglas del caso ----------

    def ensure_is_in_future(self, now: datetime) -> None:
        if self.slot.starts_at() <= now:
            raise BusinessRuleViolation("No se puede reservar en una fecha u hora que ya paso")

    def ensure_no_conflict(self, others: Iterable["Reservation"]) -> None:
        for other in others:
            if other.id == self.id or other.status != ReservationStatus.ACTIVE:
                continue
            if other.room == self.room and other.slot.overlaps(self.slot):
                raise ConflictError(
                    f"La sala {self.room} ya esta reservada de "
                    f"{other.slot.start:%H:%M} a {other.slot.end:%H:%M} ese dia"
                )

    @staticmethod
    def ensure_user_has_quota(active_reservations: int) -> None:
        if active_reservations >= MAX_ACTIVE_RESERVATIONS_PER_USER:
            raise BusinessRuleViolation(
                f"Solo puedes tener {MAX_ACTIVE_RESERVATIONS_PER_USER} reservas activas a la vez"
            )

    def ensure_is_modifiable(self) -> None:
        if self.status == ReservationStatus.CANCELLED:
            raise BusinessRuleViolation("Una reserva cancelada no se puede modificar")

    def can_be_managed_by(self, actor: User) -> bool:
        """Permiso a nivel de registro: el admin todo, el usuario solo lo suyo."""
        return actor.is_admin() or actor.id == self.user_id

    # ---------- Cambios de estado ----------

    def reschedule(self, room: RoomCode, slot: TimeSlot, purpose: str) -> None:
        self.ensure_is_modifiable()
        if not 3 <= len(purpose.strip()) <= 200:
            raise BusinessRuleViolation("El motivo debe tener entre 3 y 200 caracteres")
        self.room, self.slot, self.purpose = room, slot, purpose.strip()

    def cancel(self) -> None:
        self.ensure_is_modifiable()
        self.status = ReservationStatus.CANCELLED
