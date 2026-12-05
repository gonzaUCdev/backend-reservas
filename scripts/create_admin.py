"""Crea un administrador desde la terminal, pidiendo los datos (no quedan en el codigo).

Uso:  python -m scripts.create_admin
"""
import getpass

from app.adapters.output.persistence.sql.config import init_db
from app.config.bootstrap import ensure_admin


def main() -> None:
    init_db()
    name = input("Nombre del admin: ").strip() or "Administrador"
    email = input("Correo del admin: ").strip()
    password = getpass.getpass("Contrasena (min 8, letras y numeros): ")
    created = ensure_admin(email, password, name)
    print("Admin creado" if created else "Ya existia un usuario con ese correo")


if __name__ == "__main__":
    main()
