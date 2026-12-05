from dataclasses import dataclass
from datetime import date, datetime, time

from app.domain.constants import (
    CLOSING_TIME,
    MAX_DURATION_MINUTES,
    MIN_DURATION_MINUTES,
    OPENING_TIME,
)
from app.domain.exceptions import BusinessRuleViolation


@dataclass(frozen=True)
class TimeSlot:
    """Value Object: una franja horaria valida dentro de un mismo dia."""

    day: date
    start: time
    end: time

    def __post_init__(self):
        if self.end <= self.start:
            raise BusinessRuleViolation("La hora de fin debe ser posterior a la hora de inicio")
        if self.start < OPENING_TIME or self.end > CLOSING_TIME:
            raise BusinessRuleViolation(
                f"La reserva debe estar entre {OPENING_TIME:%H:%M} y {CLOSING_TIME:%H:%M}"
            )
        minutes = self.duration_minutes()
        if minutes < MIN_DURATION_MINUTES or minutes > MAX_DURATION_MINUTES:
            raise BusinessRuleViolation(
                f"La duracion debe estar entre {MIN_DURATION_MINUTES} y {MAX_DURATION_MINUTES} minutos"
            )

    def duration_minutes(self) -> int:
        start = datetime.combine(self.day, self.start)
        end = datetime.combine(self.day, self.end)
        return int((end - start).total_seconds() // 60)

    def starts_at(self) -> datetime:
        return datetime.combine(self.day, self.start)

    def overlaps(self, other: "TimeSlot") -> bool:
        """Dos franjas se cruzan si son el mismo dia y una empieza antes de que la otra termine."""
        return self.day == other.day and self.start < other.end and other.start < self.end
