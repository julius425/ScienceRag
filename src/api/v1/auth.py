from ninja import Router, Schema
from ninja.errors import HttpError

from src.users.jwt import create_access_token, create_refresh_token, decode_token
from src.users.models import User

import jwt

router = Router()


class LoginSchema(Schema):
    email: str
    password: str


class TokenSchema(Schema):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshSchema(Schema):
    refresh_token: str


class AccessTokenSchema(Schema):
    access_token: str
    token_type: str = "bearer"


@router.post("/login", response=TokenSchema, auth=None)
def login(request, payload: LoginSchema):
    user = User.objects.filter(email=payload.email, is_active=True).first()
    if user is None or not user.check_password(payload.password):
        raise HttpError(401, "Invalid email or password")
    return {
        "access_token": create_access_token(str(user.id)),
        "refresh_token": create_refresh_token(str(user.id)),
        "token_type": "bearer",
    }


@router.post("/refresh", response=AccessTokenSchema, auth=None)
def refresh(request, payload: RefreshSchema):
    try:
        decoded = decode_token(payload.refresh_token)
    except jwt.PyJWTError:
        raise HttpError(401, "Invalid or expired refresh token")

    if decoded.get("type") != "refresh":
        raise HttpError(401, "Invalid token type")

    user = User.objects.filter(id=decoded["sub"], is_active=True).first()
    if user is None:
        raise HttpError(401, "User not found or inactive")

    return {
        "access_token": create_access_token(str(user.id)),
        "token_type": "bearer",
    }
