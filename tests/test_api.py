import pytest
from fastapi.testclient import TestClient

from app.db import Base, engine
from app.main import app


@pytest.fixture(autouse=True)
def clean_db():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    yield


@pytest.fixture
def client():
    return TestClient(app)


def make_volunteer(client, email="a@test.kz"):
    r = client.post("/volunteers", json={"full_name": "Aidos", "email": email})
    assert r.status_code == 201
    return r.json()


def make_event(client, max_v=2):
    r = client.post("/events", json={
        "title": "Cleanup", "date": "2026-12-20", "max_volunteers": max_v})
    assert r.status_code == 201
    return r.json()


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_create_volunteer_and_event(client):
    v = make_volunteer(client)
    e = make_event(client)
    assert v["id"] == 1
    assert e["title"] == "Cleanup"


def test_assign_success(client):
    v = make_volunteer(client)
    e = make_event(client)
    r = client.post(f"/events/{e['id']}/assign", json={"volunteer_id": v["id"]})
    assert r.status_code == 201


def test_duplicate_assignment_returns_409(client):
    v = make_volunteer(client)
    e = make_event(client)
    client.post(f"/events/{e['id']}/assign", json={"volunteer_id": v["id"]})
    r = client.post(f"/events/{e['id']}/assign", json={"volunteer_id": v["id"]})
    assert r.status_code == 409


def test_event_limit_returns_400(client):
    v1 = make_volunteer(client, "a@test.kz")
    v2 = make_volunteer(client, "b@test.kz")
    e = make_event(client, max_v=1)
    r1 = client.post(f"/events/{e['id']}/assign", json={"volunteer_id": v1["id"]})
    r2 = client.post(f"/events/{e['id']}/assign", json={"volunteer_id": v2["id"]})
    assert r1.status_code == 201
    assert r2.status_code == 400


def test_total_hours(client):
    v = make_volunteer(client)
    e = make_event(client)
    a = client.post(f"/events/{e['id']}/assign", json={"volunteer_id": v["id"]}).json()
    client.post(f"/assignments/{a['id']}/hours", json={"hours": 2.5})
    client.post(f"/assignments/{a['id']}/hours", json={"hours": 1.5})
    r = client.get(f"/volunteers/{v['id']}/hours")
    assert r.json()["total_hours"] == 4.0


def test_negative_hours_rejected(client):
    v = make_volunteer(client)
    e = make_event(client)
    a = client.post(f"/events/{e['id']}/assign", json={"volunteer_id": v["id"]}).json()
    r = client.post(f"/assignments/{a['id']}/hours", json={"hours": -1})
    assert r.status_code == 422
