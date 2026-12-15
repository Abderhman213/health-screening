from fastapi import APIRouter, HTTPException
from sqlalchemy import select, update

from ..db import DB
from ..models import ModelVersion, User
from ..schemas import ActivateIn, RoleIn, UserOut
from ..security import Admin, audit

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/models")
def list_models(_: Admin, db: DB):
    return db.scalars(select(ModelVersion).order_by(ModelVersion.condition, ModelVersion.id.desc())).all()


@router.post("/models")
def activate_model(body: ActivateIn, user: Admin, db: DB):
    m = db.get(ModelVersion, body.model_id)
    if not m:
        raise HTTPException(404, "Model not found")
    db.execute(update(ModelVersion).where(ModelVersion.condition == m.condition).values(is_active=False))
    m.is_active = True
    audit(db, user, "activate_model", f"model:{m.id}")
    db.commit()
    return {"id": m.id, "condition": m.condition, "version": m.version, "is_active": True}


@router.get("/users", response_model=list[UserOut])
def list_users(user: Admin, db: DB):
    audit(db, user, "list_users", "users")
    db.commit()
    return db.scalars(select(User).order_by(User.id)).all()


@router.patch("/users/{user_id}/role", response_model=UserOut)
def set_role(user_id: int, body: RoleIn, admin: Admin, db: DB):
    u = db.get(User, user_id)
    if not u:
        raise HTTPException(404, "User not found")
    u.role = body.role
    audit(db, admin, "set_role", f"user:{u.id}:{body.role}")
    db.commit()
    return u
