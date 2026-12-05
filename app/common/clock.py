"""Utilidades de fecha y hora compartidas."""
from datetime import datetime, timedelta, timezone

# Colombia no tiene horario de verano: UTC-5 fijo
COLOMBIA_TZ = timezone(timedelta(hours=-5), "America/Bogota")


def now_local() -> datetime:
    """Hora actual de Colombia, sin zona (asi se guarda en la base de datos)."""
    return datetime.now(COLOMBIA_TZ).replace(tzinfo=None, microsecond=0)
