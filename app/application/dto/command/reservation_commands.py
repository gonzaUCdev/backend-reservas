from dataclasses import dataclass
from datetime import date, time


@dataclass(frozen=True)
class CreateReservationCommand:
    room: str
    day: date
    start: time
    end: time
    purpose: str


@dataclass(frozen=True)
class UpdateReservationCommand:
    reservation_id: int
    room: str
    day: date
    start: time
    end: time
    purpose: str
