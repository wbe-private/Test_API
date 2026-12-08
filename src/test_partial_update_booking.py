"""PATCH /booking/:id"""
import pytest
import pytest_check as check

from data import VALID_BOOKING, AUTH_HEADERS, PARTIAL_UPDATES, INVALID_PARTIAL_UPDATES
from helpers import get_booking, patch_booking, check_booking, merge_booking


def test_partial_update_booking_each_parameter(booking_id, token):
    auth = {"Cookie": f"token={token}"}
    expected = VALID_BOOKING

    for name, change in PARTIAL_UPDATES.items():
        expected = merge_booking(expected, change)

        response = patch_booking(booking_id, change, auth)
        check.equal(response.status_code, 200, msg=f"patch {name}: status")
        if response.status_code != 200:
            continue  # no JSON body to check
        check.is_in("application/json", response.headers["Content-Type"])
        check_booking(response.json())
        check.equal(response.json(), expected, msg=f"patch {name}: response")

        read = get_booking(booking_id)
        check_booking(read.json())
        check.equal(read.json(), expected, msg=f"patch {name}: readout check")

    # in the end, the booking differs from the created one in every parameter
    final = get_booking(booking_id).json()
    for key, original in VALID_BOOKING.items():
        if key == "bookingdates":
            for date_key in ("checkin", "checkout"):
                check.not_equal(final[key][date_key], original[date_key], msg=f"{date_key} still unchanged")
        else:
            check.not_equal(final[key], original, msg=f"{key} still unchanged")

@pytest.mark.parametrize("auth", AUTH_HEADERS.values(), ids=AUTH_HEADERS.keys())
def test_partial_update_booking_auth(booking_id, token, auth):
    change = PARTIAL_UPDATES["firstname"]

    response = patch_booking(booking_id, change, auth(token))
    if check.equal(response.status_code, 200):
        check.equal(response.json(), merge_booking(VALID_BOOKING, change))

@pytest.mark.parametrize("auth_headers", [{}, {"Cookie": "token=invalid"}],
                         ids=["no auth", "wrong token"])
def test_partial_update_booking_unauthorized(booking_id, auth_headers):
    response = patch_booking(booking_id, PARTIAL_UPDATES["firstname"], auth_headers)
    check.equal(response.status_code, 403)

    read = get_booking(booking_id)
    check_booking(read.json())
    check.equal(read.json(), VALID_BOOKING, msg="booking must be unchanged")

@pytest.mark.parametrize("change", INVALID_PARTIAL_UPDATES.values(), ids=INVALID_PARTIAL_UPDATES.keys())
def test_partial_update_booking_invalid_data(booking_id, token, change):
    auth = {"Cookie": f"token={token}"}

    response = patch_booking(booking_id, change, auth)
    check.greater_equal(response.status_code, 400, msg="wrong data type must be rejected")

    read = get_booking(booking_id)
    check_booking(read.json())
    check.equal(read.json(), VALID_BOOKING, msg="booking must be unchanged")
