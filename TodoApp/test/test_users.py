from .utils import *


def test_return_user(client, test_user):
    response = client.get("/users/me")
    assert response.status_code == status.HTTP_200_OK


def test_password_change(client, test_user):
    response = client.put(
        "/users/update", json={"password": "qwerty123", "new_password": "zxc123"}
    )

    assert response.status_code == status.HTTP_200_OK


def test_password_change(client, test_user):
    response = client.put(
        "/users/update", json={"password": "qwerty1234", "new_password": "zxc123"}
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST


def test_change_phone_number(client, test_user):
    response = client.put(
        "users/update/phone_number",
    )
