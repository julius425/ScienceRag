from ninja import Router
from ninja.errors import HttpError
from ninja.security import django_auth

from src.users.auth import APIKeyAuth, generate_api_key
from src.users.models import APIKey
from src.users.schemas import APIKeyCreateSchema, APIKeyListSchema, APIKeyResponseSchema

router = Router()


@router.post("/api-keys", response={201: APIKeyResponseSchema}, auth=django_auth)
def create_api_key(request, payload: APIKeyCreateSchema):
    key_value = generate_api_key()
    api_key = APIKey.objects.create(
        user=request.user,
        name=payload.name,
        key=key_value,
    )
    return 201, {
        "id": api_key.id,
        "name": api_key.name,
        "key": key_value,
        "created_at": api_key.created_at,
        "last_used_at": api_key.last_used_at,
    }


@router.get("/api-keys", response=list[APIKeyListSchema], auth=django_auth)
def list_api_keys(request):
    return list(APIKey.objects.filter(user=request.user))


@router.delete("/api-keys/{key_id}", response={204: None}, auth=django_auth)
def delete_api_key(request, key_id: str):
    deleted, _ = APIKey.objects.filter(user=request.user, id=key_id).delete()
    if not deleted:
        raise HttpError(404, "API key not found")
    return 204, None
