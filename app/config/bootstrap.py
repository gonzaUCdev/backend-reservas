"""Crea el administrador inicial desde variables de entorno (sin credenciales en el codigo)."""
import logging

from app.adapters.output.persistence.sql.config import SessionLocal
from app.adapters.output.persistence.sql.user_sql_adapter import UserSqlAdapter
from app.adapters.output.security.bcrypt_password_hasher import BcryptPasswordHasher
from app.config.settings import settings
from app.domain.models.user import User
from app.domain.value_objects.email import Email
from app.domain.value_objects.password import PlainPassword
from app.domain.value_objects.role import Role

log = logging.getLogger("bootstrap")


def ensure_admin(email: str, password: str, name: str) -> bool:
    """Devuelve True si lo creo, False si ya existia."""
    with SessionLocal() as session:
        users = UserSqlAdapter(session)
        if users.find_by_email(Email(email)):
            return False
        users.save(
            User(
                full_name=name,
                email=Email(email),
                password_hash=BcryptPasswordHasher().hash(PlainPassword(password).value),
                role=Role.ADMIN,
            )
        )
        return True


def seed_admin_from_env() -> None:
    if not settings.admin_email or not settings.admin_password:
        log.info("ADMIN_EMAIL/ADMIN_PASSWORD no definidos: no se crea admin inicial")
        return
    if ensure_admin(settings.admin_email, settings.admin_password, settings.admin_name):
        log.info("Administrador inicial creado: %s", settings.admin_email)
