from fastapi import APIRouter, Depends, Form, HTTPException, status

from app.models.schemas import TokenResponse
from app.services.auth_service import issue_token, validate_client_credentials

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post(
    "/token",
    response_model=TokenResponse,
    summary="OAuth2 client credentials token",
)
async def token(
    grant_type: str = Form(..., description="Must be client_credentials"),
    client_id: str = Form(...),
    client_secret: str = Form(...),
) -> TokenResponse:
    if grant_type != "client_credentials":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="grant_type must be client_credentials",
        )
    if not validate_client_credentials(client_id, client_secret):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid client credentials",
        )
    return TokenResponse(**issue_token(client_id))
