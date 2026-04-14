import secrets
from typing import Any

import jwt
from django.utils import timezone
from ninja.security import HttpBearer

from src.users.models import APIKey, User


class APIKeyAuth(HttpBearer):
    def authenticate(self, request: Any, token: str) -> APIKey | User | None:
        # Try JWT first
        try:
            from src.users.jwt import decode_token

            payload = decode_token(token)
            if payload.get("type") == "access":
                return User.objects.get(id=payload["sub"], is_active=True)
        except (jwt.PyJWTError, User.DoesNotExist):
            pass

        # Fall back to API key
        try:
            api_key = APIKey.objects.select_related("user").get(
                key=token, is_active=True
            )
            api_key.last_used_at = timezone.now()
            api_key.save(update_fields=["last_used_at"])
            return api_key
        except APIKey.DoesNotExist:
            return None


def generate_api_key() -> str:
    return secrets.token_urlsafe(48)
