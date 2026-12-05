import os

# La base de pruebas se define ANTES de importar la app
os.environ["DATABASE_URL"] = "sqlite:///./test_reservas.db"
os.environ["ADMIN_EMAIL"] = "admin.pruebas@reservas.com"
os.environ["ADMIN_PASSWORD"] = "AdminPrueba123"

if os.path.exists("test_reservas.db"):
    os.remove("test_reservas.db")
