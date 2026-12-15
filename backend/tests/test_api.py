from .conftest import ANSWERS, login, make_person

API = "/api/v1"


def test_health_has_four_models(client):
    assert client.get("/health").json()["models_loaded"] == ["cardiovascular", "diabetes", "hypertension", "obesity"]


def test_endpoints_need_auth(client):
    for path in ("/questionnaire", "/screenings", "/staff/high-risk", "/reports/population", "/admin/users", "/admin/models"):
        assert client.get(API + path).status_code == 401


def test_screening_needs_consent(client):
    h = make_person(client, "noconsent@example.com")
    assert client.post(f"{API}/screenings", json=ANSWERS, headers=h).status_code == 403


def test_screening_returns_four_scores(client):
    h = make_person(client, "p1@example.com")
    client.post(f"{API}/auth/consent", headers=h)
    r = client.post(f"{API}/screenings", json=ANSWERS, headers=h)
    assert r.status_code == 201, r.text
    body = r.json()
    assert {p["condition"] for p in body["predictions"]} == {"diabetes", "hypertension", "cardiovascular", "obesity"}
    for p in body["predictions"]:
        assert 0 <= p["risk_score"] <= 1 and p["risk_level"] in ("low", "medium", "high")
        assert 1 <= len(p["top_factors"]) <= 3
    assert "not a diagnosis" in body["disclaimer"]
    for lang in ("en", "ar"):
        pdf = client.get(f"{API}/screenings/{body['id']}/report.pdf?lang={lang}", headers=h)
        assert pdf.status_code == 200 and pdf.content[:4] == b"%PDF"


def test_invalid_answers_rejected(client):
    h = make_person(client, "p2@example.com")
    client.post(f"{API}/auth/consent", headers=h)
    assert client.post(f"{API}/screenings", json={**ANSWERS, "age": 7}, headers=h).status_code == 422


def test_users_see_only_their_own_data(client):
    a = make_person(client, "owner@example.com")
    client.post(f"{API}/auth/consent", headers=a)
    sid = client.post(f"{API}/screenings", json=ANSWERS, headers=a).json()["id"]
    b = make_person(client, "other@example.com")
    assert client.get(f"{API}/screenings/{sid}", headers=b).status_code == 404
    assert client.get(f"{API}/screenings/{sid}/report.pdf", headers=b).status_code == 404
    assert client.get(f"{API}/screenings", headers=b).json() == []


def test_person_cannot_reach_staff_or_admin(client):
    h = make_person(client, "p3@example.com")
    for path in ("/staff/high-risk", "/reports/population", "/admin/users", "/admin/models"):
        assert client.get(API + path, headers=h).status_code == 403


def test_staff_follow_up_and_audit(client, admin_h):
    staff = make_person(client, "staff@example.com")
    uid = next(u["id"] for u in client.get(f"{API}/admin/users", headers=admin_h).json() if u["email"] == "staff@example.com")
    assert client.patch(f"{API}/admin/users/{uid}/role", json={"role": "staff"}, headers=admin_h).status_code == 200
    staff = login(client, "staff@example.com", "Password123")
    cases = client.get(f"{API}/staff/high-risk", headers=staff).json()
    assert cases, "the test answers should produce at least one high-risk case"
    fid = cases[0]["follow_up_id"]
    r = client.patch(f"{API}/follow-ups/{fid}", json={"status": "contacted", "note": "Called"}, headers=staff)
    assert r.json()["status"] == "contacted"
    pdf = client.get(f"{API}/screenings/{cases[0]['screening_id']}/report.pdf", headers=staff)
    assert pdf.status_code == 200


def test_population_report_has_no_personal_data(client, admin_h):
    body = client.get(f"{API}/reports/population", headers=admin_h).text
    assert "@example.com" not in body and "Test User" not in body


def test_admin_models_list_and_activate(client, admin_h):
    models = client.get(f"{API}/admin/models", headers=admin_h).json()
    assert len(models) == 4
    r = client.post(f"{API}/admin/models", json={"model_id": models[0]["id"]}, headers=admin_h)
    assert r.json()["is_active"] is True


def test_unknown_answers_are_accepted(client):
    h = make_person(client, "unknown@example.com")
    client.post(f"{API}/auth/consent", headers=h)
    body = {**ANSWERS, "diabetes_known": None, "high_cholesterol": None, "poor_mental_days": None, "depression_known": None}
    r = client.post(f"{API}/screenings", json=body, headers=h)
    assert r.status_code == 201, r.text
    diabetes = next(p for p in r.json()["predictions"] if p["condition"] == "diabetes")
    assert diabetes["top_factors"][0]["label"] != "Already diagnosed"


def test_benchmarks_are_aggregates(client, admin_h):
    r = client.get(f"{API}/benchmarks", headers=admin_h)
    assert r.status_code == 200 and all(set(x) == {"condition", "avg_risk", "high_share", "n"} for x in r.json())
