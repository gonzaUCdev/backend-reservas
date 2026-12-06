# API de Reservas de Salas de Estudio — Arquitectura Hexagonal

Backend web hecho con **FastAPI** (Python) para el examen final de Desarrollo Web (Unidad 4).
Permite gestionar **usuarios** (con login JWT y roles) y **reservas de salas de estudio**,
respetando las reglas del caso.

| | |
|---|---|
| Backend desplegado | `https://api-reservas-salas.onrender.com` *(cambiar por la URL real)* |
| Swagger / OpenAPI | `<URL>/docs` · JSON en `<URL>/openapi.json` |
| Colección Postman | [`postman/API-Reservas-Salas.postman_collection.json`](postman/API-Reservas-Salas.postman_collection.json) |

> Las credenciales del administrador de prueba **no** están en este repositorio. Se entregan en el PDF de Moodle.

## Caso: reservas de salas

**Relación:** `Usuario 1 ── N Reserva`. Cada reserva pertenece al usuario que la creó.

**Reglas del caso** (viven en `app/domain`):
1. Solo existen las salas `SALA-A`, `SALA-B`, `SALA-C` y `LAB-1`.
2. Horario de 07:00 a 22:00, duración entre 30 min y 4 h, siempre dentro del mismo día.
3. No se puede reservar en el pasado.
4. Una sala no puede tener dos reservas **activas** que se crucen.
5. Un usuario tiene máximo **3 reservas activas a futuro**.
6. Una reserva cancelada no se puede modificar.

**Permisos:**

| Operación | ADMIN | USER |
|---|---|---|
| Crear / listar / eliminar usuarios | OK | ❌ 403 |
| Ver / editar un usuario | cualquiera | solo a sí mismo (sin cambiar rol) |
| Crear reserva | OK | OK (a su nombre) |
| Ver / editar / cancelar / eliminar reserva | todas | solo las suyas |

## Arquitectura hexagonal

```
app/
├── domain/                      ← reglas del caso (no conoce FastAPI ni SQL)
│   ├── constants.py  exceptions.py
│   ├── value_objects/           Email, PlainPassword, Role, RoomCode, TimeSlot
│   ├── models/                  User, Reservation
│   └── ports/output/            UserRepositoryPort, ReservationRepositoryPort,
│                                PasswordHasherPort, TokenProviderPort
├── application/
│   ├── dto/command|query|request|response
│   ├── mappers/
│   ├── ports/input/             AuthUseCase, ManageUsersUseCase, ManageReservationsUseCase
│   └── services/                AuthService, UserService, ReservationService
├── adapters/output/
│   ├── persistence/sql/         config, entities (DTO), mapper, *SqlAdapter
│   └── security/                BcryptPasswordHasher, JwtTokenProvider
├── entrypoints/rest/v1/
│   ├── dto/  mappers/  controllers/
│   ├── security.py              ← validación del JWT y control por rol
│   └── error_handlers.py        ← excepciones de dominio → códigos HTTP
├── common/                      utilidades compartidas (reloj de Colombia)
├── config/                      settings, inyección de dependencias, admin inicial
└── main.py
```

**Flujo de una petición:** `ReservationController` → `ManageReservationsUseCase` (`ReservationService`)
→ el dominio valida (`Reservation`, `TimeSlot`) → `ReservationRepositoryPort` → `ReservationSqlAdapter` → PostgreSQL.

## Cómo enviar el JWT
1. `POST /api/v1/auth/login` → copia el `access_token`.
2. Envíalo en cada petición protegida: `Authorization: Bearer <token>`.
   En Swagger es el botón **Authorize**. En Postman, los requests de login lo guardan solos en `adminToken` y `userToken`.

## Ejecutar en local
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
copy .env.example .env        # y edita los valores
uvicorn app.main:app --reload
```
Abre http://127.0.0.1:8000/docs. Para crear un admin desde la terminal: `python -m scripts.create_admin`.

Pruebas: `pytest -v`

## Despliegue (Render + Neon)
1. Crea una base PostgreSQL gratis en **Neon** y copia su *connection string*.
2. En **Render**: New → Blueprint → este repositorio (usa `render.yaml`).
3. Llena las variables `DATABASE_URL`, `ADMIN_EMAIL` y `ADMIN_PASSWORD`. `JWT_SECRET` se genera sola.
4. Al arrancar se crean las tablas y el administrador inicial.

> El plan gratis de Render se duerme tras 15 min sin uso. La primera petición puede tardar unos 50 s.

## Postman
Importa la colección y, en la pestaña **Variables**, configura `baseUrl`, `adminEmail` y `adminPassword`.
