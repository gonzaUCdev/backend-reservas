"""DTO de entrada HTTP. Pydantic valida tipos/formato; las reglas del negocio las valida el dominio."""
from datetime import date, time
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.domain.value_objects.role import Role


class LoginRequest(BaseModel):
    email: EmailStr = Field(examples=["laura@correo.com"])
    password: str = Field(examples=["Clave1234"])


class RegisterRequest(BaseModel):
    full_name: str = Field(min_length=3, max_length=120, examples=["Laura Gomez"])
    email: EmailStr = Field(examples=["laura@correo.com"])
    password: str = Field(min_length=8, examples=["Clave1234"])


class UserCreateRequest(RegisterRequest):
    role: Role = Field(default=Role.USER, examples=["USER"])


class UserUpdateRequest(BaseModel):
    model_config = ConfigDict(json_schema_extra={"example": {"full_name": "Laura M. Gomez"}})

    full_name: Optional[str] = Field(default=None, min_length=3, max_length=120)
    password: Optional[str] = Field(default=None, min_length=8)
    role: Optional[Role] = Field(default=None, description="Solo ADMIN")
    active: Optional[bool] = Field(default=None, description="Solo ADMIN")


class ReservationRequest(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "room": "SALA-A",
                "day": "2026-12-15",
                "start_time": "09:00",
                "end_time": "11:00",
                "purpose": "Estudiar para el parcial de calculo",
            }
        }
    )

    room: str = Field(description="SALA-A, SALA-B, SALA-C o LAB-1")
    day: date
    start_time: time
    end_time: time
    purpose: str = Field(min_length=3, max_length=200)
