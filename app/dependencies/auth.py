import jwt
from fastapi import Depends, HTTPException, Request, status

from app.config import Settings, get_settings
from app.services.auth_service import AuthService, get_auth_service


async def get_is_admin(
    request: Request,
    auth_service: AuthService = Depends(get_auth_service),
    settings: Settings = Depends(get_settings),
) -> bool:
    token = request.cookies.get(settings.cookie_name)
    if not token:
        return False

    try:
        username = auth_service.get_token_username(token)
    except jwt.PyJWTError:
        return False

    return username == settings.admin_username


async def get_current_admin(
    request: Request,
    auth_service: AuthService = Depends(get_auth_service),
    settings: Settings = Depends(get_settings),
) -> str:
    token = request.cookies.get(settings.cookie_name)
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
        )

    try:
        username = auth_service.get_token_username(token)
    except jwt.PyJWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        ) from None

    if username != settings.admin_username:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
        )

    return username
