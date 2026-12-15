"""Quick check against the running server: register, consent, screen, print 4 results."""
import json
import random
import urllib.parse
import urllib.request

BASE = "http://localhost:8000/api/v1"


def call(method, path, body=None, headers=None, form=False):
    headers = dict(headers or {})
    data = None
    if body is not None:
        data = urllib.parse.urlencode(body).encode() if form else json.dumps(body).encode()
        if not form:
            headers["Content-Type"] = "application/json"
    req = urllib.request.Request(BASE + path, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req) as r:
        raw = r.read()
    return json.loads(raw) if raw else None


email = f"demo{random.randint(1, 999999)}@example.com"
call("POST", "/auth/register", {"name": "Demo", "email": email, "password": "Password123", "age": 52, "sex": "male"})
token = call("POST", "/auth/login", {"username": email, "password": "Password123"}, form=True)["access_token"]
h = {"Authorization": f"Bearer {token}"}
call("POST", "/auth/consent", {}, h)
answers = dict(age=52, sex="male", height_cm=172, weight_kg=98, smoking="current", physically_active=False,
               heavy_alcohol=False, general_health=4, kidney_disease=False, diabetes_known=False,
               high_cholesterol=True, family_history_overweight=True, high_calorie_food_often=True,
               vegetables_freq=1, main_meals=3, snacking="Frequently", water_litres=1, monitors_calories=False,
               activity_days=0, screen_hours=2, alcohol_freq="Sometimes", transport="Automobile")
result = call("POST", "/screenings", answers, h)
for p in result["predictions"]:
    print(f"{p['condition']:15s} {p['risk_score']:.0%}  {p['risk_level']}")
print(result["disclaimer"])
