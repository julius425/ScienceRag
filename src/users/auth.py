import secrets
from typing import Any

from django.utils import timezone
from ninja.security import HttpBearer

from src.users.models import APIKey


class APIKeyAuth(HttpBearer):
    def authenticate(self, request: Any, token: str) -> APIKey | None:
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
