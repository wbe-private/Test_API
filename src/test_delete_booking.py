"""DELETE /booking/:id"""
import pytest
import pytest_check as check

from helpers import get_booking, delete_booking


def test_delete_booking(booking_id, token):
    check.equal(get_booking(booking_id).status_code, 200, msg="Booking exists before delete")

    deleted = delete_booking(booking_id, token)
    check.equal(deleted.status_code, 201, msg="Booking deleted")

    check.equal(get_booking(booking_id).status_code, 404, msg="gone after delete")

@pytest.mark.parametrize("bad_token", [None, "invalid"],
                         ids=["no token", "wrong token"])
def test_delete_booking_unauthorized(booking_id, bad_token):
    response = delete_booking(booking_id, bad_token)
    check.equal(response.status_code, 403)
    check.equal(get_booking(booking_id).status_code, 200, msg="booking must still exist")
