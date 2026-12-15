from datetime import UTC, datetime, timedelta
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jwt.exceptions import InvalidTokenError
from pwdlib import PasswordHash

from .config import settings
from .db import DB
from .models import AuditLog, User

password_hash = PasswordHash.recommended()  # Argon2, as in the current FastAPI docs
DUMMY_HASH = password_hash.hash("dummypassword")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


def hash_password(p: str) -> str:
    return password_hash.hash(p)


def verify_password(p: str, h: str) -> bool:
    return password_hash.verify(p, h)


def create_access_token(user: User) -> str:
    exp = datetime.now(UTC) + timedelta(minutes=settings.access_token_expire_minutes)
    return jwt.encode({"sub": str(user.id), "role": user.role, "exp": exp}, settings.secret_key, algorithm=settings.algorithm)


def get_current_user(token: Annotated[str, Depends(oauth2_scheme)], db: DB) -> User:
    err = HTTPException(status.HTTP_401_UNAUTHORIZED, "Could not validate credentials", headers={"WWW-Authenticate": "Bearer"})
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
        user = db.get(User, int(payload["sub"]))
    except (InvalidTokenError, KeyError, ValueError):
        raise err
    if user is None:
        raise err
    return user


def require_roles(*roles: str):
    def checker(user: Annotated[User, Depends(get_current_user)]) -> User:
        if user.role not in roles:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Not allowed for this role")
        return user
    return checker


# Every endpoint except register/login depends on one of these role checks.
AnyUser = Annotated[User, Depends(require_roles("person", "staff", "admin"))]
Staff = Annotated[User, Depends(require_roles("staff", "admin"))]
Admin = Annotated[User, Depends(require_roles("admin"))]


def audit(db, user: User, action: str, target: str) -> None:
    db.add(AuditLog(user_id=user.id, action=action, target=target))
