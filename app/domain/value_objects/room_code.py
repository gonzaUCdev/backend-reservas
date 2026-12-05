from dataclasses import dataclass

from app.domain.constants import AVAILABLE_ROOMS
from app.domain.exceptions import BusinessRuleViolation


@dataclass(frozen=True)
class RoomCode:
    """Value Object: solo existen las salas definidas en las constantes."""

    value: str

    def __post_init__(self):
        normalized = self.value.strip().upper()
        if normalized not in AVAILABLE_ROOMS:
            raise BusinessRuleViolation(
                f"La sala '{self.value}' no existe. Salas validas: {', '.join(AVAILABLE_ROOMS)}"
            )
        object.__setattr__(self, "value", normalized)

    def __str__(self) -> str:
        return self.value
