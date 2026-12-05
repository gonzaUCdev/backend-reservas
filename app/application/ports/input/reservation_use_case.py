from abc import ABC, abstractmethod
from typing import List

from app.application.dto.command.reservation_commands import (
    CreateReservationCommand,
    UpdateReservationCommand,
)
from app.application.dto.query.queries import ListReservationsQuery
from app.application.dto.request.actor import Actor
from app.application.dto.response.results import ReservationResult


class ManageReservationsUseCase(ABC):
    """Puerto de entrada: CRUD de reservas + cancelar."""

    @abstractmethod
    def create(self, actor: Actor, command: CreateReservationCommand) -> ReservationResult: ...

    @abstractmethod
    def get(self, actor: Actor, reservation_id: int) -> ReservationResult: ...

    @abstractmethod
    def list(self, actor: Actor, query: ListReservationsQuery) -> List[ReservationResult]: ...

    @abstractmethod
    def update(self, actor: Actor, command: UpdateReservationCommand) -> ReservationResult: ...

    @abstractmethod
    def cancel(self, actor: Actor, reservation_id: int) -> ReservationResult: ...

    @abstractmethod
    def delete(self, actor: Actor, reservation_id: int) -> None: ...
