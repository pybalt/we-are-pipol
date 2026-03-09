from app.core.config import settings
from app.core.security.jwt_handler import create_access_token


class AuthService:
    @staticmethod
    def validate_credentials(client_id: str, client_secret: str) -> bool:
        return (
            client_id == settings.oauth_client_id
            and client_secret == settings.oauth_client_secret
        )

    @staticmethod
    def issue_token(client_id: str) -> dict:
        token = create_access_token(subject=client_id)
        return {
            "access_token": token,
            "token_type": "bearer",
            "expires_in": settings.jwt_expire_seconds,
        }
