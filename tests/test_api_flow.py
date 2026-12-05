"""Prueba de punta a punta: login, JWT, permisos y CRUD por HTTP."""
from datetime import date, timedelta

from fastapi.testclient import TestClient

from app.main import app

TOMORROW = (date.today() + timedelta(days=2)).isoformat()


def login(client, email, password):
    r = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def test_flujo_completo():
    with TestClient(app) as client:
        admin = login(client, "admin.pruebas@reservas.com", "AdminPrueba123")

        r = client.post("/api/v1/auth/register",
                        json={"full_name": "Laura Gomez", "email": "laura@correo.com", "password": "Clave1234"})
        assert r.status_code == 201 and "password" not in r.text
        laura = login(client, "laura@correo.com", "Clave1234")

        # sin token -> 401 ; usuario comun listando usuarios -> 403
        assert client.get("/api/v1/users").status_code == 401
        assert client.get("/api/v1/users", headers=laura).status_code == 403
        assert client.get("/api/v1/users", headers=admin).status_code == 200

        body = {"room": "SALA-A", "day": TOMORROW, "start_time": "09:00",
                "end_time": "11:00", "purpose": "Parcial de calculo"}
        r = client.post("/api/v1/reservations", json=body, headers=laura)
        assert r.status_code == 201, r.text
        rid = r.json()["id"]

        # misma sala y hora cruzada -> 409
        clash = {**body, "start_time": "10:00", "end_time": "12:00"}
        assert client.post("/api/v1/reservations", json=clash, headers=admin).status_code == 409

        # 5 horas -> 422 (regla de negocio)
        long = {**body, "room": "SALA-B", "start_time": "08:00", "end_time": "13:00"}
        assert client.post("/api/v1/reservations", json=long, headers=laura).status_code == 422

        r = client.put(f"/api/v1/reservations/{rid}", json={**body, "end_time": "10:00"}, headers=laura)
        assert r.status_code == 200 and r.json()["duration_minutes"] == 60

        assert client.patch(f"/api/v1/reservations/{rid}/cancel", headers=laura).json()["status"] == "CANCELLED"
        assert client.delete(f"/api/v1/reservations/{rid}", headers=laura).status_code == 204
        assert client.get(f"/api/v1/reservations/{rid}", headers=laura).status_code == 404
