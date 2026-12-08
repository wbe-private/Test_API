"""POST /booking"""
import pytest
import pytest_check as check

from data import (VALID_BOOKING, INVALID_STRINGS, INVALID_INTEGERS, INVALID_BOOL,
                  INVALID_DATES, INVALID_DATE_ORDER)
from helpers import (get_booking, check_booking, check_booking_created,
                     booking_with, booking_with_date)


def test_create_valid_booking(make_booking):
    created = make_booking(VALID_BOOKING)
    check.equal(created.status_code, 200)
    check.is_in("application/json", created.headers["Content-Type"])
    check_booking_created(created.json())
    read = get_booking(created.json()["bookingid"])
    check.equal(created.json()["booking"], read.json(), msg= "create booking - readout check")
    check.equal(VALID_BOOKING, read.json())

@pytest.mark.parametrize("payload", [
    *[booking_with(key, value)
      for key in ("firstname", "lastname")
      for value in INVALID_STRINGS],
    *[booking_with("totalprice", value) for value in INVALID_INTEGERS],
    *[booking_with("depositpaid", value) for value in INVALID_BOOL],
    *[booking_with_date(key, value)
      for key in ("checkin", "checkout")
      for value in INVALID_DATES],
    *[{**VALID_BOOKING, "bookingdates": dates} for dates in INVALID_DATE_ORDER.values()],
], ids=[
    *[f"invalid {key} {value!r}" for key in ("firstname", "lastname") for value in INVALID_STRINGS],
    *[f"invalid totalprice {value!r}" for value in INVALID_INTEGERS],
    *[f"invalid depositpaid {value!r}" for value in INVALID_BOOL],
    *[f"{key} {value}" for key in ("checkin", "checkout") for value in INVALID_DATES],
    *INVALID_DATE_ORDER,
])
def test_create_invalid_booking(make_booking, payload):
    # make_booking deletes the booking afterwards if the API accepted it
    created = make_booking(payload)
    if not (check.equal(created.status_code, 500)):
        check.is_in("application/json", created.headers["Content-Type"])
        check_booking_created(created.json())
        read = get_booking(created.json()["bookingid"])
        check_booking(read.json())
        check.not_equal(read.json(), payload, msg= "invalid payload was stored unchanged")
