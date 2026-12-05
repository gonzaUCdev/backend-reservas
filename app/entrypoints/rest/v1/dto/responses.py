"""DTO de salida HTTP. UserResponse no tiene campo de contrasena: es imposible filtrarla."""
from datetime import date, datetime, time

from pydantic import BaseModel


class UserResponse(BaseModel):
    id: int
    full_name: str
    email: str
    role: str
    active: bool
    created_at: datetime


class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    expires_in: int
    user: UserResponse


class ReservationResponse(BaseModel):
    id: int
    user_id: int
    room: str
    day: date
    start_time: time
    end_time: time
    duration_minutes: int
    purpose: str
    status: str
    created_at: datetime


class ErrorResponse(BaseModel):
    error: str
    detail: str
