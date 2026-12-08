"""PUT /booking/:id"""
import pytest
import pytest_check as check

from data import VALID_BOOKING, UPDATED_BOOKING, AUTH_HEADERS
from helpers import get_booking, update_booking, check_booking


@pytest.mark.parametrize("auth", AUTH_HEADERS.values(), ids=AUTH_HEADERS.keys())
def test_update_booking(booking_id, token, auth):
    response = update_booking(booking_id, UPDATED_BOOKING, auth(token))
    check.equal(response.status_code, 200)
    if response.status_code == 200:
        check.is_in("application/json", response.headers["Content-Type"])
        check_booking(response.json())
        check.equal(response.json(), UPDATED_BOOKING, msg="update response")

    read = get_booking(booking_id)
    check_booking(read.json())
    check.equal(read.json(), UPDATED_BOOKING, msg="update - readout check")

@pytest.mark.parametrize("auth_headers", [{}, {"Cookie": "token=invalid"}],
                         ids=["no auth", "wrong token"])
def test_update_booking_unauthorized(booking_id, auth_headers):
    response = update_booking(booking_id, UPDATED_BOOKING, auth_headers)
    check.equal(response.status_code, 403)

    read = get_booking(booking_id)
    check_booking(read.json())
    check.equal(read.json(), VALID_BOOKING, msg="booking must be unchanged")
