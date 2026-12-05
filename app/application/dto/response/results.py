"""Responses: lo que devuelven los casos de uso. Fijate que UserResult NO tiene contrasena."""
from dataclasses import dataclass
from datetime import date, datetime, time


@dataclass(frozen=True)
class UserResult:
    id: int
    full_name: str
    email: str
    role: str
    active: bool
    created_at: datetime


@dataclass(frozen=True)
class ReservationResult:
    id: int
    user_id: int
    room: str
    day: date
    start: time
    end: time
    duration_minutes: int
    purpose: str
    status: str
    created_at: datetime


@dataclass(frozen=True)
class TokenResult:
    access_token: str
    token_type: str
    expires_in: int
    user: UserResult
