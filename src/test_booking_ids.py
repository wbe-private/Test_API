"""GET /booking: all ids, filter by name, filter by checkin / checkout date"""
import pytest
import pytest_check as check

from data import VALID_BOOKING, DATE_FILTER_CASES
from helpers import get_booking_ids, get_booking, check_booking, check_booking_id_list, is_iso_date

# a filter on a date in 2050 should match only a handful of bookings;
# more than this means the filter was ignored, and reading them all back would take minutes
MAX_READBACK = 20


def test_get_booking_ids_all():
    response = get_booking_ids()
    check.equal(response.status_code, 200)
    check.is_in("application/json", response.headers["Content-Type"])
    ids = check_booking_id_list(response.json())
    check.greater(len(ids), 0)

def test_get_booking_ids_filtered_name(make_booking):
    booking = {**VALID_BOOKING, "firstname": "Le Filtre", "lastname": "Filtro"}
    new_id = make_booking(booking).json()["bookingid"]

    response = get_booking_ids({"firstname": booking["firstname"], "lastname": booking["lastname"]})
    check.equal(response.status_code, 200)
    check.is_in("application/json", response.headers["Content-Type"])
    ids = check_booking_id_list(response.json())
    check.is_in(new_id, ids, msg="created booking is in the filtered result")

    for booking_id in ids:
        found = get_booking(booking_id).json()
        check_booking(found)
        check.equal(found.get("firstname"), booking["firstname"], msg=f"firstname of {booking_id}")
        check.equal(found.get("lastname"), booking["lastname"], msg=f"lastname of {booking_id}")

def test_get_booking_ids_filtered_name_no_match():
    response = get_booking_ids({"firstname": "InconnuFirstname", "lastname": "InconnuLastname"})
    check.equal(response.status_code, 200)
    check.equal(response.json(), [])

@pytest.mark.parametrize("key, filter_date, expected", DATE_FILTER_CASES,
                         ids=["checkin day before", "checkin same day", "checkin day after",
                              "checkout day before", "checkout same day", "checkout day after"])
def test_get_booking_ids_filtered_date(dated_booking_id, key, filter_date, expected):
    # other users share the server and may have bookings in 2050 too,
    # so check whether *our* booking is in the result, not how many there are
    response = get_booking_ids({key: filter_date})
    check.equal(response.status_code, 200)
    ids = check_booking_id_list(response.json())

    check.equal(dated_booking_id in ids, expected,
                msg=f"{key}>={filter_date}: test booking in result")

    # every other booking in the result must match the filter too.
    # Only the filtered date is checked: the other bookings belong to other users,
    # and their other fields say nothing about the filter.
    if not check.less_equal(len(ids), MAX_READBACK,
                            msg=f"{key}>={filter_date}: {len(ids)} bookings, filter probably ignored"):
        return
    for booking_id in ids:
        found = get_booking(booking_id).json()
        found_date = (found.get("bookingdates") or {}).get(key)
        if check.is_true(is_iso_date(found_date),
                         msg=f"booking {booking_id} matched {key}>={filter_date} with {key}={found_date!r}"):
            check.greater_equal(found_date, filter_date, msg=f"{key} of {booking_id}")


#ToDo checkin/checkout auslesen anzahl, erstellen, auslesen anzahl+1, auslesen aller ob datum wirklich richtig
