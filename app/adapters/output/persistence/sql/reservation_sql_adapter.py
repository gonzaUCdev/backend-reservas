from datetime import date, datetime
from typing import List, Optional

from sqlalchemy import and_, func, or_, select
from sqlalchemy.orm import Session

from app.adapters.output.persistence.sql.entities import ReservationEntity
from app.adapters.output.persistence.sql.mapper import (
    reservation_to_domain,
    reservation_to_entity,
)
from app.domain.models.reservation import Reservation, ReservationStatus
from app.domain.ports.output.reservation_repository_port import ReservationRepositoryPort
from app.domain.value_objects.room_code import RoomCode

_ACTIVE = ReservationStatus.ACTIVE.value


class ReservationSqlAdapter(ReservationRepositoryPort):
    def __init__(self, session: Session):
        self._session = session

    def save(self, reservation: Reservation) -> Reservation:
        row = self._session.get(ReservationEntity, reservation.id) if reservation.id else None
        row = reservation_to_entity(reservation, row)
        self._session.add(row)
        self._session.commit()
        self._session.refresh(row)
        return reservation_to_domain(row)

    def find_by_id(self, reservation_id: int) -> Optional[Reservation]:
        row = self._session.get(ReservationEntity, reservation_id)
        return reservation_to_domain(row) if row else None

    def find_all(
        self,
        user_id: Optional[int] = None,
        room: Optional[RoomCode] = None,
        status: Optional[ReservationStatus] = None,
        day: Optional[date] = None,
    ) -> List[Reservation]:
        stmt = select(ReservationEntity)
        if user_id is not None:
            stmt = stmt.where(ReservationEntity.user_id == user_id)
        if room is not None:
            stmt = stmt.where(ReservationEntity.room == str(room))
        if status is not None:
            stmt = stmt.where(ReservationEntity.status == status.value)
        if day is not None:
            stmt = stmt.where(ReservationEntity.day == day)
        stmt = stmt.order_by(ReservationEntity.day, ReservationEntity.start_time)
        return [reservation_to_domain(r) for r in self._session.scalars(stmt)]

    def find_active_by_room_and_day(self, room: RoomCode, day: date) -> List[Reservation]:
        stmt = select(ReservationEntity).where(
            ReservationEntity.room == str(room),
            ReservationEntity.day == day,
            ReservationEntity.status == _ACTIVE,
        )
        return [reservation_to_domain(r) for r in self._session.scalars(stmt)]

    def count_active_from(self, user_id: int, now: datetime) -> int:
        stmt = select(func.count(ReservationEntity.id)).where(
            ReservationEntity.user_id == user_id,
            ReservationEntity.status == _ACTIVE,
            or_(
                ReservationEntity.day > now.date(),
                and_(ReservationEntity.day == now.date(), ReservationEntity.start_time > now.time()),
            ),
        )
        return self._session.scalar(stmt) or 0

    def delete(self, reservation_id: int) -> None:
        row = self._session.get(ReservationEntity, reservation_id)
        if row:
            self._session.delete(row)
            self._session.commit()
