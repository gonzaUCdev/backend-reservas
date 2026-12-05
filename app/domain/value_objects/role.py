from enum import Enum


class Role(str, Enum):
    """Roles del sistema. ADMIN gestiona todo; USER solo lo suyo."""

    ADMIN = "ADMIN"
    USER = "USER"
