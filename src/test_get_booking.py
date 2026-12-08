"""GET /booking/:id"""
import pytest_check as check

from data import VALID_BOOKING
from helpers import get_booking, check_booking


def test_get_booking(booking_id):
    response = get_booking(booking_id)

    check.equal(response.status_code, 200)
    check.is_in("application/json", response.headers["Content-Type"])
    check_booking(response.json())
    check.equal(response.json(), VALID_BOOKING, msg="read booking equals the created one")
