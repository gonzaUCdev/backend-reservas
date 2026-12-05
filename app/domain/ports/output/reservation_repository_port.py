from abc import ABC, abstractmethod
from datetime import date, datetime
from typing import List, Optional

from app.domain.models.reservation import Reservation, ReservationStatus
from app.domain.value_objects.room_code import RoomCode


class ReservationRepositoryPort(ABC):
    """Puerto de salida para las reservas."""

    @abstractmethod
    def save(self, reservation: Reservation) -> Reservation: ...

    @abstractmethod
    def find_by_id(self, reservation_id: int) -> Optional[Reservation]: ...

    @abstractmethod
    def find_all(
        self,
        user_id: Optional[int] = None,
        room: Optional[RoomCode] = None,
        status: Optional[ReservationStatus] = None,
        day: Optional[date] = None,
    ) -> List[Reservation]: ...

    @abstractmethod
    def find_active_by_room_and_day(self, room: RoomCode, day: date) -> List[Reservation]: ...

    @abstractmethod
    def count_active_from(self, user_id: int, now: datetime) -> int:
        """Reservas ACTIVAS del usuario que todavia no han empezado."""

    @abstractmethod
    def delete(self, reservation_id: int) -> None: ...
