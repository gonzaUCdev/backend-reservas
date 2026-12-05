"""Constantes del negocio: las reglas 'numericas' del caso viven aqui."""
from datetime import time

# Salas que se pueden reservar
AVAILABLE_ROOMS = ("SALA-A", "SALA-B", "SALA-C", "LAB-1")

# Horario de atencion de la biblioteca
OPENING_TIME = time(7, 0)
CLOSING_TIME = time(22, 0)

# Duracion permitida de una reserva
MIN_DURATION_MINUTES = 30
MAX_DURATION_MINUTES = 240

# Cuantas reservas activas (a futuro) puede tener un usuario a la vez
MAX_ACTIVE_RESERVATIONS_PER_USER = 3

# Politica de contrasenas
MIN_PASSWORD_LENGTH = 8
