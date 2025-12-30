from .utils import *
from TodoApp.routers.auth import (
    authenticate_user,
    create_access_token,
    SECRET_KEY,
    ALGORITHM,
)
import pytest
from TodoApp.database import get_db
from jose import jwt
from datetime import datetime, timedelta
from fastapi import HTTPException

app.dependency_overrides[get_db] = override_get_db


def test_auth_user(test_user):
    db = TestSession()

    authenticated_user = authenticate_user(test_user.username, "qwerty123", db)

    assert authenticated_user.username == test_user.username

    non_authenticated_user = authenticate_user("hello", "qwerty123", db)

    assert non_authenticated_user is False


def test_create_access_token():
    username = "artjavlon"
    user_id = 1
    role = "user"
    expires_delta = timedelta(hours=1)
    access_token = create_access_token(
        username,
        user_id,
        role,
        expires_delta,
    )

    decoded_token = jwt.decode(
        access_token,
        SECRET_KEY,
        algorithms=[ALGORITHM],
        options={"verify_signature": False},
    )

    assert decoded_token["user_id"] == user_id
    assert decoded_token["role"] == role


@pytest.mark.asyncio
async def test_get_current_user_valid_token():
    encode = {"username": "username", "user_id": 1, "role": "admin"}
    token = jwt.encode(encode, SECRET_KEY, algorithm=ALGORITHM)

    user = await get_current_user(token)

    assert user == {"username": "username", "user_id": 1, "role": "admin"}


@pytest.mark.asyncio
async def test_get_current_user_missing_payload():
    encode = {"role": "user"}
    token = jwt.encode(encode, SECRET_KEY, algorithm=ALGORITHM)

    with pytest.raises(HTTPException) as e:
        await get_current_user(token)
    assert e.value.status_code == 401
    assert e.value.detail == "Could not validate credentials"
