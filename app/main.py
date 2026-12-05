"""Punto de arranque: crea la app FastAPI, registra rutas, errores y prepara la base de datos."""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse

from app.adapters.output.persistence.sql.config import init_db
from app.config.bootstrap import seed_admin_from_env
from app.entrypoints.rest.v1.controllers import (
    auth_controller,
    reservation_controller,
    user_controller,
)
from app.entrypoints.rest.v1.error_handlers import register_error_handlers

DESCRIPTION = """
API para **reservar salas de estudio** de la biblioteca.

### Como probar con JWT
1. `POST /api/v1/auth/login` con tu correo y contrasena.
2. Copia el `access_token` de la respuesta.
3. Pulsa el boton **Authorize** (candado) y pegalo. Swagger enviara
   `Authorization: Bearer <token>` en cada peticion.

### Reglas del caso
- Salas: `SALA-A`, `SALA-B`, `SALA-C`, `LAB-1`.
- Horario 07:00 - 22:00, duracion entre 30 min y 4 h, nunca en el pasado.
- Una sala no puede tener dos reservas activas que se crucen.
- Maximo 3 reservas activas a futuro por usuario.
- Una reserva cancelada no se modifica.

### Permisos
- **ADMIN**: gestiona usuarios y todas las reservas.
- **USER**: solo su perfil y sus propias reservas.
"""


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    seed_admin_from_env()
    yield


app = FastAPI(
    title="API Reservas de Salas - Arquitectura Hexagonal",
    version="1.0.0",
    description=DESCRIPTION,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"]
)

register_error_handlers(app)
app.include_router(auth_controller.router)
app.include_router(user_controller.router)
app.include_router(reservation_controller.router)


@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse(url="/docs")


@app.get("/health", tags=["0. Estado"], summary="Verifica que el servicio esta vivo")
def health():
    return {"status": "ok"}
