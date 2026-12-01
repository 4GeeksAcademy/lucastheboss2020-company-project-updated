from fastapi import FastAPI
from fastapi.testclient import TestClient
from backend.auth import get_current_user
from services.suppliers import api as suppliers
from services.incidents import api as incidents
from services.routers.telemetry import router as telemetry_router


def test_anonymous_cannot_read_or_delete_suppliers(monkeypatch):
    monkeypatch.setattr(suppliers, "get_all", lambda: [])
    deleted = []
    monkeypatch.setattr(suppliers, "delete_one", lambda value: deleted.append(value) or True)
    app = FastAPI()
    app.include_router(suppliers.router)
    client = TestClient(app)
    assert client.delete("/suppliers/1").status_code == 401
    assert client.get("/suppliers").status_code == 401
    assert not deleted


def test_anonymous_cannot_read_incident_analyses(monkeypatch):
    monkeypatch.setattr(incidents, "get_all_analyses", lambda: [])
    app = FastAPI()
    app.include_router(incidents.router)
    assert TestClient(app).get("/incidents/analyses").status_code == 401


def test_authenticated_staff_can_read_suppliers(monkeypatch):
    monkeypatch.setattr(suppliers, "get_all", lambda: [])
    app = FastAPI()
    app.include_router(suppliers.router)
    app.dependency_overrides[get_current_user] = lambda: {"id": "approved-staff", "is_active": True}
    assert TestClient(app).get("/suppliers").status_code == 200


def test_anonymous_cannot_read_operational_telemetry():
    app = FastAPI()
    app.include_router(telemetry_router)
    assert TestClient(app).get("/telemetry/report").status_code == 401
