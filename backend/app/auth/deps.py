from fastapi import Cookie, Depends, Header, Request
from sqlalchemy.orm import Session

from app.auth.security import decode_token
from app.core.config import get_settings
from app.core.errors import AppError
from app.db.session import get_db
from app.models import User

OFFICER, ANALYST, SUPERVISOR, ADMIN = "OFFICER", "ANALYST", "SUPERVISOR", "ADMIN"
ALL = (OFFICER, ANALYST, SUPERVISOR, ADMIN)
MUTATING = {"POST", "PUT", "PATCH", "DELETE"}


def current_user(
    request: Request,
    authorization: str = Header(default=""),
    cpdi_session: str | None = Cookie(default=None),
    cpdi_csrf: str | None = Cookie(default=None),
    x_csrf_token: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> User:
    token: str | None = None
    via_cookie = False
    if authorization.startswith("Bearer "):
        token = authorization[7:]
    elif cpdi_session:
        token = cpdi_session
        via_cookie = True

    if not token:
        raise AppError(401, "UNAUTHENTICATED", "Missing authentication token")

    if via_cookie and request.method in MUTATING:
        if not cpdi_csrf or not x_csrf_token or cpdi_csrf != x_csrf_token:
            raise AppError(403, "CSRF_FAILED", "Missing or invalid CSRF token")

    sub = decode_token(token, get_settings().secret_key)
    user = db.get(User, sub) if sub else None
    if not user or not user.is_active:
        raise AppError(401, "UNAUTHENTICATED", "Invalid or expired token")
    return user


def require_roles(*roles: str):
    def dep(user: User = Depends(current_user)) -> User:
        if not set(user.role_codes) & set(roles):
            raise AppError(403, "FORBIDDEN", f"Requires one of: {', '.join(roles)}")
        return user
    return dep
