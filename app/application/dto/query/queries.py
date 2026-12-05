"""Queries: datos de entrada para operaciones que solo CONSULTAN."""
from dataclasses import dataclass
from datetime import date
from typing import Optional


@dataclass(frozen=True)
class ListUsersQuery:
    skip: int = 0
    limit: int = 50


@dataclass(frozen=True)
class ListReservationsQuery:
    room: Optional[str] = None
    status: Optional[str] = None
    day: Optional[date] = None
