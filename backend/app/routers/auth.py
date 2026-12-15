from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select

from ..db import DB
from ..models import User
from ..schemas import RegisterIn, Token, UserOut
from ..security import DUMMY_HASH, AnyUser, create_access_token, hash_password, verify_password

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserOut, status_code=201)
def register(body: RegisterIn, db: DB):
    """Public. Always creates a 'person'; staff and admin roles are given by an admin."""
    if db.scalar(select(User).where(User.email == body.email.lower())):
        raise HTTPException(status.HTTP_409_CONFLICT, "Email already registered")
    user = User(name=body.name, email=body.email.lower(), password_hash=hash_password(body.password),
                age=body.age, sex=body.sex)
    db.add(user)
    db.commit()
    return user


@router.post("/login", response_model=Token)
def login(form: Annotated[OAuth2PasswordRequestForm, Depends()], db: DB):
    """Public. OAuth2 form: username = email."""
    user = db.scalar(select(User).where(User.email == form.username.lower()))
    if not user:
        verify_password(form.password, DUMMY_HASH)  # same timing whether the email exists or not
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Wrong email or password")
    if not verify_password(form.password, user.password_hash):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Wrong email or password")
    return Token(access_token=create_access_token(user), role=user.role)


@router.get("/me", response_model=UserOut)
def me(user: AnyUser):
    return user


@router.post("/consent", response_model=UserOut)
def consent(user: AnyUser, db: DB):
    """Required once before the first screening."""
    if not user.consented_at:
        user.consented_at = datetime.now(UTC)
        db.commit()
    return user
