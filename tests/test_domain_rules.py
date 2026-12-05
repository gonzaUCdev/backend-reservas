"""Pruebas de las reglas del dominio: no necesitan base de datos ni servidor."""
from datetime import date, datetime, time

import pytest

from app.domain.exceptions import BusinessRuleViolation, ConflictError
from app.domain.models.reservation import Reservation
from app.domain.value_objects.email import Email
from app.domain.value_objects.password import PlainPassword
from app.domain.value_objects.room_code import RoomCode
from app.domain.value_objects.time_slot import TimeSlot

DAY = date(2030, 5, 20)


def make(start: str, end: str, room: str = "SALA-A", rid=None) -> Reservation:
    return Reservation(
        id=rid,
        user_id=1,
        room=RoomCode(room),
        slot=TimeSlot(DAY, time.fromisoformat(start), time.fromisoformat(end)),
        purpose="Estudiar",
    )


def test_franja_fuera_de_horario_falla():
    with pytest.raises(BusinessRuleViolation):
        TimeSlot(DAY, time(6, 0), time(8, 0))


def test_duracion_mayor_a_4_horas_falla():
    with pytest.raises(BusinessRuleViolation):
        TimeSlot(DAY, time(8, 0), time(12, 30))


def test_sala_inexistente_falla():
    with pytest.raises(BusinessRuleViolation):
        RoomCode("SALA-Z")


def test_cruce_de_horarios_en_la_misma_sala():
    existing = make("09:00", "11:00", rid=1)
    with pytest.raises(ConflictError):
        make("10:30", "12:00").ensure_no_conflict([existing])


def test_reservas_seguidas_no_se_cruzan():
    existing = make("09:00", "11:00", rid=1)
    make("11:00", "12:00").ensure_no_conflict([existing])  # no lanza


def test_otra_sala_no_genera_conflicto():
    existing = make("09:00", "11:00", rid=1)
    make("09:00", "11:00", room="SALA-B").ensure_no_conflict([existing])


def test_no_se_reserva_en_el_pasado():
    with pytest.raises(BusinessRuleViolation):
        make("09:00", "10:00").ensure_is_in_future(datetime(2030, 5, 20, 9, 30))


def test_limite_de_reservas_activas():
    with pytest.raises(BusinessRuleViolation):
        Reservation.ensure_user_has_quota(3)


def test_cancelada_no_se_modifica():
    reservation = make("09:00", "10:00", rid=1)
    reservation.cancel()
    with pytest.raises(BusinessRuleViolation):
        reservation.cancel()


def test_email_y_password():
    assert Email("  LAURA@Correo.com ").value == "laura@correo.com"
    with pytest.raises(BusinessRuleViolation):
        PlainPassword("solotexto")
