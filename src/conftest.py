"""Fixtures: pytest makes them available to every test file in this folder.

Cleanup lives in fixtures: the code after `yield` runs even when the test fails,
so no booking is left behind on the shared server.
"""
import pytest

from data import VALID_BOOKING, DATE_FILTER_BOOKING
from helpers import get_token, create_booking, delete_booking


@pytest.fixture
def token():
    # a fresh token for every test: the shared server sometimes stops accepting
    # older tokens during a run, and the cookie-token tests then fail with 403
    return get_token()

@pytest.fixture
def make_booking(token):
    """Create bookings in a test; every booking the API accepted is deleted afterwards."""
    created_ids = []

    def make(payload=VALID_BOOKING):
        response = create_booking(payload)
        if response.status_code == 200:
            created_ids.append(response.json()["bookingid"])
        return response

    yield make
    for booking_id in created_ids:
        delete_booking(booking_id, token)

@pytest.fixture
def booking_id(make_booking):
    """Id of a fresh VALID_BOOKING."""
    return make_booking().json()["bookingid"]

@pytest.fixture
def dated_booking_id(make_booking):
    """Id of a fresh DATE_FILTER_BOOKING."""
    return make_booking(DATE_FILTER_BOOKING).json()["bookingid"]
