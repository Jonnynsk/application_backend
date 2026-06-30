from datetime import datetime, timedelta, timezone

import jwt

from app.config import Settings, get_settings


class AuthService:
    def __init__(self, settings: Settings | None = None) -> None:
        self._settings = settings or get_settings()

    def authenticate(self, username: str, password: str) -> bool:
        return (
            username == self._settings.admin_username
            and password == self._settings.admin_password
        )

    def create_access_token(self, username: str) -> str:
        expires_at = datetime.now(timezone.utc) + timedelta(
            minutes=self._settings.jwt_expire_minutes
        )
        payload = {
            "sub": username,
            "exp": expires_at,
        }
        return jwt.encode(
            payload,
            self._settings.jwt_secret_key,
            algorithm=self._settings.jwt_algorithm,
        )

    def decode_access_token(self, token: str) -> dict[str, object]:
        return jwt.decode(
            token,
            self._settings.jwt_secret_key,
            algorithms=[self._settings.jwt_algorithm],
        )

    def get_token_username(self, token: str) -> str:
        payload = self.decode_access_token(token)
        username = payload.get("sub")
        if not isinstance(username, str) or not username:
            raise jwt.InvalidTokenError("Token subject is missing")
        return username


def get_auth_service() -> AuthService:
    return AuthService()
