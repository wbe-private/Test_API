"""POST /auth"""
import pytest
import pytest_check as check

from data import VALID_CREDENTIALS
from helpers import post_auth


def test_auth_valid():
    response = post_auth(VALID_CREDENTIALS)
    assert response.status_code == 200
    assert response.json()["token"]

@pytest.mark.parametrize("payload", [
    {**VALID_CREDENTIALS, "username": "admi"},
    {**VALID_CREDENTIALS, "password": "password12"},
    {**VALID_CREDENTIALS, "username": "ADMIN"},
    {"username": "", "password": ""},
    {"username": "admin"},
    {}
], ids=["wrong user", "wrong password", "case sensitive", "empty", "no-password", "empty-body"])
def test_auth_invalid(payload):
    response = post_auth(payload)
    check.equal(response.status_code, 401)
    check.is_not_in("token", response.json())
    check.equal(response.json().get("reason"), "Bad credentials")
