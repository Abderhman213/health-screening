"""Checks the whole platform through the website address (as the browser uses it).

Run after start.bat:  python scripts/full_check.py
"""
import json
import urllib.parse
import urllib.request
from pathlib import Path

SITE = "http://localhost:5173/api/v1"
env = dict(line.split("=", 1) for line in Path(__file__).resolve().parents[1].joinpath(".env").read_text().splitlines()
           if "=" in line and not line.startswith("#"))


def call(path, token=None, data=None, form=False, raw=False, method=None):
    h = {"Authorization": f"Bearer {token}"} if token else {}
    body = None
    if data is not None:
        body = urllib.parse.urlencode(data).encode() if form else json.dumps(data).encode()
        if not form:
            h["Content-Type"] = "application/json"
    with urllib.request.urlopen(urllib.request.Request(SITE + path, data=body, headers=h, method=method)) as r:
        return r.read() if raw else json.loads(r.read() or b"null")


ok = lambda name, cond: print(("OK   " if cond else "FAIL ") + name)  # noqa: E731
token = call("/auth/login", data={"username": env["FIRST_ADMIN_EMAIL"], "password": env["FIRST_ADMIN_PASSWORD"].strip()}, form=True)["access_token"]
ok("admin login", bool(token))
pop = call("/reports/population", token)
ok(f"community report ({pop['total_screenings']} screenings, no names)", "@" not in json.dumps(pop))
cases = call("/staff/high-risk", token)
ok(f"high-risk list ({len(cases)} open cases)", isinstance(cases, list))
if cases:
    c = cases[0]
    r = call(f"/follow-ups/{c['follow_up_id']}", token, {"status": "contacted", "note": "check"}, method="PATCH")
    ok("staff follow-up saved", r["status"] == "contacted")
    for lang in ("ar", "en"):
        pdf = call(f"/screenings/{c['screening_id']}/report.pdf?lang={lang}", token, raw=True)
        ok(f"report PDF ({lang})", pdf[:4] == b"%PDF")
ok("admin: 4 models", len(call("/admin/models", token)) >= 4)
ok("admin: users list", len(call("/admin/users", token)) >= 1)
