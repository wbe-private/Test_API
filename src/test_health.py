"""GET /ping"""
import pytest_check as check

from helpers import get_health


def test_health_check():
    response = get_health()
    check.equal(response.status_code, 201)
