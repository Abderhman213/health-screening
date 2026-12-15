import logging
from contextlib import asynccontextmanager

import sentry_sdk
from fastapi import APIRouter, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select

from .config import settings
from .db import Base, SessionLocal, engine
from .models import ModelVersion, User
from .routers import admin, auth, screenings, staff
from .security import hash_password
from .services.ml import MODELS, load_models

logging.basicConfig(level=logging.INFO)

if settings.sentry_dsn:
    # Health data: no request bodies, no user details are sent to Sentry.
    sentry_sdk.init(dsn=settings.sentry_dsn, environment=settings.environment, traces_sample_rate=0.2,
                    send_default_pii=False)


def sync_models_table() -> None:
    with SessionLocal() as db:
        for cond, b in MODELS.items():
            mv = db.scalar(select(ModelVersion).where(ModelVersion.condition == cond, ModelVersion.version == b["version"]))
            if mv is None:
                db.query(ModelVersion).filter(ModelVersion.condition == cond).update({"is_active": False})
                db.add(ModelVersion(condition=cond, version=b["version"], algorithm=b["algorithm"],
                                    roc_auc=b["metrics"]["roc_auc"], recall=b["metrics"]["recall"],
                                    file_path=b["file_path"], is_active=True))
        db.commit()


def seed_first_admin() -> None:
    if not (settings.first_admin_email and settings.first_admin_password):
        return
    with SessionLocal() as db:
        if not db.scalar(select(User).where(User.role == "admin")):
            db.add(User(name="Admin", email=settings.first_admin_email.lower(), role="admin",
                        password_hash=hash_password(settings.first_admin_password)))
            db.commit()


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(engine)
    load_models(settings.models_dir)
    sync_models_table()
    seed_first_admin()
    yield
    MODELS.clear()


app = FastAPI(title="AI Health Screening and Prevention Platform", version="2.0.0", lifespan=lifespan,
              description="Screening only, not diagnosis.")
app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origins, allow_credentials=True,
                   allow_methods=["GET", "POST", "PATCH"], allow_headers=["Authorization", "Content-Type"])

api = APIRouter(prefix="/api/v1")
for r in (auth.router, screenings.router, staff.router, admin.router):
    api.include_router(r)
app.include_router(api)


@app.get("/health", tags=["meta"])
def health():
    return {"status": "ok", "models_loaded": sorted(MODELS)}
