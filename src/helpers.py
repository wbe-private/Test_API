"""API calls and checks shared by the test files."""
from datetime import datetime
import requests
import pytest_check as check

from data import VALID_CREDENTIALS, VALID_BOOKING

ENDPOINT = "https://restful-booker.herokuapp.com/"

TIMEOUT = 10

#------------------API calls---------------------------------#
def get_health():
    return requests.get(ENDPOINT + "ping", timeout=TIMEOUT)

def post_auth(credentials):
    return requests.post(ENDPOINT + f'auth', json=credentials, timeout=TIMEOUT)

def get_booking_ids(params=None):
    return requests.get(ENDPOINT + "booking", params=params, timeout=TIMEOUT)

def get_booking(id):
    return requests.get(ENDPOINT + "booking/" + str(id), timeout=TIMEOUT)

def create_booking(payload):
    return requests.post(ENDPOINT + "booking", json=payload,
                         headers={"Accept": "application/json"}, timeout=TIMEOUT)

def get_token():
    return post_auth(VALID_CREDENTIALS).json()["token"]

def delete_booking(id, token):
    # token=None sends no cookie at all (not the text "None")
    headers = {"Cookie": f"token={token}"} if token is not None else {}
    return requests.delete(ENDPOINT + "booking/" + str(id), headers=headers, timeout=TIMEOUT)

def update_booking(id, payload, auth_headers):
    return requests.put(ENDPOINT + "booking/" + str(id), json=payload,
                        headers={"Accept": "application/json", **auth_headers}, timeout=TIMEOUT)

def patch_booking(id, payload, auth_headers):
    return requests.patch(ENDPOINT + "booking/" + str(id), json=payload,
                          headers={"Accept": "application/json", **auth_headers}, timeout=TIMEOUT)

#------------------Building payloads---------------------------------#
def merge_booking(booking, change):
    merged = {**booking}
    for key, value in change.items():
        merged[key] = {**booking[key], **value} if isinstance(value, dict) else value
    return merged

def booking_with(key, value):
    return {**VALID_BOOKING, key: value}

def booking_with_date(key, value):
    return {**VALID_BOOKING,
            "bookingdates": {**VALID_BOOKING["bookingdates"], key: value}}

def loop_bookingdates(key, value):
    return {**VALID_BOOKING,
            "bookingdates": {**VALID_BOOKING["bookingdates"], key: value}}

#------------------Checks---------------------------------#
def is_iso_date(value):
    try:
        datetime.strptime(value, "%Y-%m-%d")
        return True
    except (ValueError, TypeError):
        return False

def is_int(value):
    # bool is a subclass of int in Python: isinstance(True, int) is True
    return type(value) is int

def check_booking(booking):
    # .get() instead of [...]: a missing field is reported, the other fields are still checked
    if not check.is_instance(booking, dict, msg= "booking is a JSON object"):
        return
    check.is_instance(booking.get("firstname"), str, msg= "firstname")
    check.is_instance(booking.get("lastname"), str, msg= "lastname")
    totalprice = booking.get("totalprice")
    if check.is_true(is_int(totalprice), msg= f"totalprice_instance: {totalprice!r}"):
        check.greater(totalprice, 0, msg= "totalprice_positive")
    check.is_instance(booking.get("depositpaid"), bool, msg= "depositpaid")

    dates = booking.get("bookingdates")
    if check.is_instance(dates, dict, msg= "bookingdates"):
        for key in ("checkin", "checkout"):
            check.is_in(key, dates, msg= f"bookingdates_{key}_missing")
            check.is_instance(dates.get(key), str, msg= f"bookingdates_{key}")
            check.is_true(is_iso_date(dates.get(key)), msg= f"bookingdates_{key}_format")

        if is_iso_date(dates.get("checkin")) and is_iso_date(dates.get("checkout")):
            check.less(datetime.strptime(dates["checkin"], "%Y-%m-%d"),
                       datetime.strptime(dates["checkout"], "%Y-%m-%d"),
                       msg= "bookingdates_checkout_after_checkin")

    check.is_instance(booking.get("additionalneeds"), str, msg= "additionalneeds")

def check_booking_created(response):
    check.is_true(is_int(response.get("bookingid")), msg= "booking created id")
    check_booking(response.get("booking"))

def check_booking_id_list(items):
    # response of GET /booking: a list of {"bookingid": int}; returns the ids
    check.is_instance(items, list, msg= "booking id list")
    for item in items:
        check.is_in("bookingid", item, msg= "bookingid missing")
        check.is_true(is_int(item.get("bookingid")), msg= "bookingid type")
    return [item.get("bookingid") for item in items]
