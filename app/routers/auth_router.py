import base64
from fastapi import APIRouter, Form, Request, status
from fastapi.responses import JSONResponse

from app.core.security.jwt_handler import decode_access_token, decode_refresh_token
from app.core.security.token_revoke import (
    is_refresh_used_or_revoked,
    mark_refresh_used,
    revoke_access_token,
    revoke_refresh_token,
)
from app.models.schemas import TokenResponse
from app.services import AuthService

router = APIRouter(prefix="/oauth", tags=["OAuth 2.0"])

OAUTH_HEADERS = {"Cache-Control": "no-store", "Pragma": "no-cache"}


def _oauth_error(status_code: int, error: str, error_description: str) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={"error": error, "error_description": error_description},
        headers=OAUTH_HEADERS,
    )


async def _client_credentials_from_request(
    request: Request, client_id: str | None, client_secret: str | None
) -> tuple[str, str] | None:
    if client_id and client_secret:
        return client_id, client_secret
    auth = request.headers.get("Authorization")
    if auth and auth.startswith("Basic "):
        try:
            decoded = base64.b64decode(auth[6:].strip()).decode("utf-8")
            id_secret = decoded.split(":", 1)
            if len(id_secret) == 2:
                return id_secret[0], id_secret[1]
        except Exception:
            pass
    return None


@router.post(
    "/token",
    response_model=TokenResponse,
    summary="OAuth 2.0 token endpoint (client_credentials and refresh_token)",
    responses={
        400: {"description": "invalid_request, unsupported_grant_type, invalid_scope"},
        401: {"description": "invalid_client or invalid_grant"},
    },
)
async def token(
    request: Request,
    grant_type: str | None = Form(None),
    client_id: str | None = Form(None),
    client_secret: str | None = Form(None),
    scope: str | None = Form(None),
    refresh_token: str | None = Form(None),
):
    if not grant_type:
        return _oauth_error(
            status.HTTP_400_BAD_REQUEST,
            "invalid_request",
            "Missing required parameter: grant_type",
        )
    if grant_type == "client_credentials":
        creds = await _client_credentials_from_request(request, client_id, client_secret)
        if not creds:
            return _oauth_error(
                status.HTTP_400_BAD_REQUEST,
                "invalid_request",
                "client_id and client_secret required (form or Authorization: Basic)",
            )
        cid, csecret = creds
        if not AuthService.validate_credentials(cid, csecret):
            return _oauth_error(
                status.HTTP_401_UNAUTHORIZED,
                "invalid_client",
                "Client authentication failed",
            )
        try:
            issued_scope = AuthService.validate_scope(scope)
        except ValueError:
            return _oauth_error(
                status.HTTP_400_BAD_REQUEST,
                "invalid_scope",
                "Requested scope not allowed",
            )
        body = AuthService.issue_tokens(cid, scope=issued_scope)
        return JSONResponse(content=body, headers=OAUTH_HEADERS)
    if grant_type == "refresh_token":
        if not refresh_token or not refresh_token.strip():
            return _oauth_error(
                status.HTTP_400_BAD_REQUEST,
                "invalid_request",
                "Missing parameter: refresh_token",
            )
        payload = decode_refresh_token(refresh_token.strip())
        if not payload:
            return _oauth_error(
                status.HTTP_401_UNAUTHORIZED,
                "invalid_grant",
                "Invalid or expired refresh token",
            )
        jti = payload.get("jti")
        exp = int(payload.get("exp", 0))
        if jti and await is_refresh_used_or_revoked(jti):
            return _oauth_error(
                status.HTTP_401_UNAUTHORIZED,
                "invalid_grant",
                "Refresh token already used or revoked",
            )
        if jti:
            await mark_refresh_used(jti, exp)
        body = AuthService.issue_tokens_from_refresh(refresh_token.strip())
        if not body:
            return _oauth_error(
                status.HTTP_401_UNAUTHORIZED,
                "invalid_grant",
                "Invalid refresh token",
            )
        return JSONResponse(content=body, headers=OAUTH_HEADERS)
    return _oauth_error(
        status.HTTP_400_BAD_REQUEST,
        "unsupported_grant_type",
        "grant_type must be client_credentials or refresh_token",
    )


@router.post(
    "/revoke",
    status_code=status.HTTP_200_OK,
    summary="OAuth 2.0 revoke endpoint (RFC 7009)",
)
async def revoke(
    token: str = Form(..., alias="token"),
    token_type_hint: str | None = Form(None),
):
    hint = (token_type_hint or "").strip().lower() or None
    if hint not in (None, "access_token", "refresh_token"):
        hint = None
    revoked = False
    if hint != "refresh_token":
        access_payload = decode_access_token(token)
        if access_payload:
            jti = access_payload.get("jti")
            exp = int(access_payload.get("exp", 0))
            if jti:
                await revoke_access_token(jti, exp)
                revoked = True
    if hint != "access_token" and not revoked:
        refresh_payload = decode_refresh_token(token)
        if refresh_payload:
            jti = refresh_payload.get("jti")
            exp = int(refresh_payload.get("exp", 0))
            if jti:
                await revoke_refresh_token(jti, exp)
    return {}
