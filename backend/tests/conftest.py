import os
import sys
from pathlib import Path

os.environ.setdefault("DATABASE_URL", "sqlite:///./test.db")
os.environ.setdefault("SECRET_KEY", "test-secret-key-not-for-production-0123456789")
os.environ.setdefault("FIRST_ADMIN_EMAIL", "admin@example.com")
os.environ.setdefault("FIRST_ADMIN_PASSWORD", "AdminPass123")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest
from fastapi.testclient import TestClient

from app.db import Base, engine
from app.main import app


@pytest.fixture(scope="session")
def client():
    Base.metadata.drop_all(engine)  # test database only
    with TestClient(app) as c:
        yield c


def login(client, email, password):
    r = client.post("/api/v1/auth/login", data={"username": email, "password": password})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


@pytest.fixture(scope="session")
def admin_h(client):
    return login(client, "admin@example.com", "AdminPass123")


def make_person(client, email):
    client.post("/api/v1/auth/register", json={"name": "Test User", "email": email, "password": "Password123",
                                               "age": 45, "sex": "male"})
    return login(client, email, "Password123")


ANSWERS = {
    "age": 52, "sex": "male", "height_cm": 172, "weight_kg": 98, "smoking": "current", "physically_active": False,
    "heavy_alcohol": False, "general_health": 4, "kidney_disease": False, "diabetes_known": False,
    "high_cholesterol": True, "poor_mental_days": 12, "depression_known": False, "family_history_overweight": True, "high_calorie_food_often": True,
    "vegetables_freq": 1, "main_meals": 3, "snacking": "Frequently", "water_litres": 1, "monitors_calories": False,
    "activity_days": 0, "screen_hours": 2, "alcohol_freq": "Sometimes", "transport": "Automobile",
}
