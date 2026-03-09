import secrets

from app.core.config import settings
from app.core.security.jwt_handler import (
    create_access_token,
    create_refresh_token,
    decode_refresh_token,
)


class AuthService:
    @staticmethod
    def allowed_scopes() -> set[str]:
        return set(settings.oauth_allowed_scopes.strip().split())

    @staticmethod
    def validate_scope(requested: str | None) -> str:
        allowed = AuthService.allowed_scopes()
        if not requested or not requested.strip():
            return " ".join(sorted(allowed))
        requested_set = set(s.strip() for s in requested.split() if s.strip())
        if not requested_set.issubset(allowed):
            raise ValueError("invalid_scope")
        return " ".join(sorted(requested_set))

    @staticmethod
    def validate_credentials(client_id: str, client_secret: str) -> bool:
        id_ok = secrets.compare_digest(client_id, settings.oauth_client_id)
        secret_ok = (
            secrets.compare_digest(client_secret, settings.oauth_client_secret)
            or (
                settings.oauth_client_secret_old
                and secrets.compare_digest(client_secret, settings.oauth_client_secret_old)
            )
        )
        return id_ok and secret_ok

    @staticmethod
    def issue_tokens(client_id: str, scope: str | None = None) -> dict:
        scope = scope or " ".join(sorted(AuthService.allowed_scopes()))
        access = create_access_token(subject=client_id, scope=scope)
        refresh = create_refresh_token(subject=client_id, scope=scope)
        return {
            "access_token": access,
            "token_type": "Bearer",
            "expires_in": settings.jwt_expire_seconds,
            "refresh_token": refresh,
            "refresh_expires_in": settings.jwt_refresh_expire_seconds,
            "scope": scope,
        }

    @staticmethod
    def issue_tokens_from_refresh(refresh_token: str) -> dict | None:
        payload = decode_refresh_token(refresh_token)
        if not payload:
            return None
        sub = payload.get("sub")
        scope = payload.get("scope", "data:read")
        if not sub:
            return None
        return AuthService.issue_tokens(client_id=sub, scope=scope)
