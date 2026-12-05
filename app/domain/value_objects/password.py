from dataclasses import dataclass

from app.domain.constants import MIN_PASSWORD_LENGTH
from app.domain.exceptions import BusinessRuleViolation


@dataclass(frozen=True)
class PlainPassword:
    """Contrasena en texto plano SOLO mientras se valida; luego se convierte en hash."""

    value: str

    def __post_init__(self):
        if len(self.value) < MIN_PASSWORD_LENGTH:
            raise BusinessRuleViolation(
                f"La contrasena debe tener al menos {MIN_PASSWORD_LENGTH} caracteres"
            )
        if not any(c.isdigit() for c in self.value) or not any(c.isalpha() for c in self.value):
            raise BusinessRuleViolation("La contrasena debe combinar letras y numeros")

    def __repr__(self) -> str:  # evita que aparezca en logs por accidente
        return "PlainPassword(****)"
