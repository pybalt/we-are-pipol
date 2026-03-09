import uuid
from datetime import datetime, timezone, timedelta
from typing import Any

from jose import JWTError, jwt

from app.core.config import settings


def _encode(payload: dict, secret: str) -> str:
    return jwt.encode(payload, secret, algorithm=settings.jwt_algorithm)


def create_access_token(subject: str, scope: str = "data:read", jti: str | None = None) -> str:
    now = datetime.now(timezone.utc)
    expire = now + timedelta(seconds=settings.jwt_expire_seconds)
    payload = {
        "sub": subject,
        "exp": expire,
        "iat": now,
        "scope": scope,
        "jti": jti or str(uuid.uuid4()),
        "type": "access",
    }
    return _encode(payload, settings.jwt_secret)


def create_refresh_token(subject: str, scope: str = "data:read", jti: str | None = None) -> str:
    now = datetime.now(timezone.utc)
    expire = now + timedelta(seconds=settings.jwt_refresh_expire_seconds)
    payload = {
        "sub": subject,
        "exp": expire,
        "iat": now,
        "scope": scope,
        "jti": jti or str(uuid.uuid4()),
        "type": "refresh",
    }
    return _encode(payload, settings.jwt_secret)


def decode_access_token(token: str) -> dict[str, Any] | None:
    for secret in (settings.jwt_secret, settings.jwt_secret_old):
        if not secret:
            continue
        try:
            payload = jwt.decode(token, secret, algorithms=[settings.jwt_algorithm])
            if payload.get("type") != "access":
                return None
            return payload
        except JWTError:
            continue
    return None


def decode_refresh_token(token: str) -> dict[str, Any] | None:
    for secret in (settings.jwt_secret, settings.jwt_secret_old):
        if not secret:
            continue
        try:
            payload = jwt.decode(token, secret, algorithms=[settings.jwt_algorithm])
            if payload.get("type") != "refresh":
                return None
            return payload
        except JWTError:
            continue
    return None
