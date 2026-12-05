import re
from dataclasses import dataclass

from app.domain.exceptions import BusinessRuleViolation

_EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[a-zA-Z]{2,}$")


@dataclass(frozen=True)
class Email:
    """Value Object: un correo siempre valido y en minusculas."""

    value: str

    def __post_init__(self):
        normalized = self.value.strip().lower()
        if not _EMAIL_PATTERN.match(normalized):
            raise BusinessRuleViolation(f"El correo '{self.value}' no es valido")
        object.__setattr__(self, "value", normalized)

    def __str__(self) -> str:
        return self.value
