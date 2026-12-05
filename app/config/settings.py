"""Configuracion leida desde variables de entorno (.env en local, panel de Render en produccion)."""
import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


def _normalize_db_url(url: str) -> str:
    # Neon/Render entregan "postgres://" o "postgresql://"; SQLAlchemy + psycopg3 necesita "postgresql+psycopg://"
    if url.startswith("postgres://"):
        url = url.replace("postgres://", "postgresql://", 1)
    if url.startswith("postgresql://"):
        url = url.replace("postgresql://", "postgresql+psycopg://", 1)
    return url


@dataclass(frozen=True)
class Settings:
    database_url: str
    jwt_secret: str
    jwt_algorithm: str
    jwt_expires_minutes: int
    admin_email: str
    admin_password: str
    admin_name: str


settings = Settings(
    database_url=_normalize_db_url(os.getenv("DATABASE_URL", "sqlite:///./reservas.db")),
    jwt_secret=os.getenv("JWT_SECRET", "solo-para-desarrollo-local"),
    jwt_algorithm="HS256",
    jwt_expires_minutes=int(os.getenv("JWT_EXPIRES_MINUTES", "60")),
    admin_email=os.getenv("ADMIN_EMAIL", ""),
    admin_password=os.getenv("ADMIN_PASSWORD", ""),
    admin_name=os.getenv("ADMIN_NAME", "Administrador"),
)
