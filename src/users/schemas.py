import uuid
from datetime import datetime

from ninja import Schema


class APIKeyCreateSchema(Schema):
    name: str


class APIKeyResponseSchema(Schema):
    id: uuid.UUID
    name: str
    key: str
    created_at: datetime
    last_used_at: datetime | None


class APIKeyListSchema(Schema):
    id: uuid.UUID
    name: str
    is_active: bool
    created_at: datetime
    last_used_at: datetime | None
