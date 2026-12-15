# AI Health Screening and Prevention Platform (project #17)

Screens for diabetes, high blood pressure, heart disease and obesity from a short questionnaire.
**Screening only, not a diagnosis.**

```
ml/        training scripts, feature map, trained models (models/*.joblib), evaluation report
backend/   FastAPI: app/{routers,models,schemas,services/ml}, tests/
frontend/  (phase 3)
```

## Easiest way (Windows)

1. Install Docker Desktop (once).
2. Double-click **start.bat**: it starts Docker if needed, runs everything, and opens http://localhost:5173
3. **stop.bat** stops it (your data is kept). **seed_demo.bat** adds 150 demo people for the dashboard.
4. `python scripts/full_check.py` checks every part of the platform.

## Run with Docker (manual)

```bash
cp .env.example .env        # fill SECRET_KEY, POSTGRES_PASSWORD, FIRST_ADMIN_*
docker compose up --build
```
Swagger: http://localhost:8000/docs

## Run without Docker

```bash
cd backend
pip install -r requirements.txt -r requirements-dev.txt
fastapi dev app/main.py     # needs DATABASE_URL and SECRET_KEY in ../.env
pytest -q                   # uses SQLite, no setup needed
```

## Try a screening in Swagger

1. `POST /api/v1/auth/register`, then **Authorize** (top right) with the email and password.
2. `POST /api/v1/auth/consent` (required once).
3. `POST /api/v1/screenings` with the example body: the response has 4 predictions with top factors.

## Automation

- `ci.yml`: lint + backend tests on every push and pull request.
- `ai-review.yml`: Claude reviews every pull request (needs repo secret `CLAUDE_CODE_OAUTH_TOKEN` from `claude setup-token`, uses the Claude Pro/Max subscription, no API billing).
- `sentry-autofix.yml`: a Sentry error becomes an issue labelled `sentry`; Claude opens a fix PR. Nothing is merged without review.
