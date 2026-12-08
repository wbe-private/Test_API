from datetime import datetime, timedelta
import requests
import pytest
import pytest_check as check

ENDPOINT = "https://restful-booker.herokuapp.com/"

VALID_CREDENTIALS = {"username" : "admin",
                    "password" : "password123"}

VALID_BOOKING = {
    "firstname": "Max",
    "lastname": "Mustermann",
    "totalprice": 5000,
    "depositpaid": True,
    "bookingdates": {
        "checkin": "2025-01-01",
        "checkout": "2026-01-01"
    },
    "additionalneeds": "Breakfast"
}

INVALID_STRINGS = [1, None, True]
INVALID_INTEGERS = [-1, str(1), None, True]
INVALID_BOOL = [1, str(1), None]
INVALID_DATES = ["15-01-2018", "01-15-2018", "2018/01/15"]
INVALID_DATE_ORDER = {
    "checkout before checkin": {"checkin": "2019-01-01", "checkout": "2018-01-01"},
    "checkout same day as checkin": {"checkin": "2018-01-01", "checkout": "2018-01-01"},
}

TIMEOUT = 10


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
    return requests.delete(ENDPOINT + "booking/" + str(id),
                           headers={"Cookie": f"token={token}"}, timeout=TIMEOUT)

def update_booking(id, payload, auth_headers):
    return requests.put(ENDPOINT + "booking/" + str(id), json=payload,
                        headers={"Accept": "application/json", **auth_headers}, timeout=TIMEOUT)

def patch_booking(id, payload, auth_headers):
    return requests.patch(ENDPOINT + "booking/" + str(id), json=payload,
                          headers={"Accept": "application/json", **auth_headers}, timeout=TIMEOUT)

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

def is_iso_date(value):
    try:
        datetime.strptime(value, "%Y-%m-%d")
        return True
    except (ValueError, TypeError):
        return False

def check_booking(booking):
    check.is_instance(booking["firstname"], str, msg= "firstname")
    check.is_instance(booking["lastname"], str, msg= "lastname")
    check.is_instance(booking["totalprice"], int, msg= "totalprice_instance")
    check.greater(booking["totalprice"], 0, msg= "totalprice_positive")
    check.is_instance(booking["depositpaid"], bool, msg= "depositpaid")

    dates = booking["bookingdates"]
    check.is_instance(dates, dict, msg= "bookingdates")
    for key in ("checkin", "checkout"):
        check.is_in(key, dates, msg= f"bookingdates_{key}_missing")
        check.is_instance(dates.get(key), str, msg= f"bookingdates_{key}")
        check.is_true(is_iso_date(dates.get(key)), msg= f"bookingdates_{key}_format")

    if is_iso_date(dates.get("checkin")) and is_iso_date(dates.get("checkout")):
        check.less(datetime.strptime(dates["checkin"], "%Y-%m-%d"),
                   datetime.strptime(dates["checkout"], "%Y-%m-%d"),
                   msg= "bookingdates_checkout_after_checkin")

    check.is_instance(booking["additionalneeds"], str, msg= "additionalneeds")



def check_booking_created(response):
    check.is_instance(response["bookingid"], int, msg= "booking created id")
    check_booking(response["booking"])

def check_booking_id_list(items):
    # response of GET /booking: a list of {"bookingid": int}; returns the ids
    check.is_instance(items, list, msg= "booking id list")
    for item in items:
        check.is_in("bookingid", item, msg= "bookingid missing")
        check.is_instance(item.get("bookingid"), int, msg= "bookingid type")
    return [item.get("bookingid") for item in items]

#------------------Health Check---------------------------------#
def test_health_check():
    response = get_health()
    check.equal(response.status_code, 201)

#------------------Authentification---------------------------------#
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

#------------------Get Booking ID---------------------------------#
def test_get_booking_ids_all():
    response = get_booking_ids()
    check.equal(response.status_code, 200)
    check.is_in("application/json", response.headers["Content-Type"])
    ids = response.json()
    check.greater(len(ids), 0)
    for item in ids:
        check.is_in("bookingid", item)
        check.is_instance(item["bookingid"], int)

def test_get_booking_ids_filtered_name():
    booking = {**VALID_BOOKING, "firstname": "Le Filtre", "lastname": "Filtro"}
    new_id = create_booking(booking).json()["bookingid"]

    response = get_booking_ids({"firstname": booking["firstname"], "lastname": booking["lastname"]})
    check.equal(response.status_code, 200)
    check.is_in("application/json", response.headers["Content-Type"])
    ids = [item["bookingid"] for item in response.json()]
    check.is_in(new_id, ids, msg="created booking is in the filtered result")

    for booking_id in ids:
        found = get_booking(booking_id).json()
        check_booking(found)
        check.equal(found["firstname"], booking["firstname"], msg=f"firstname of {booking_id}")
        check.equal(found["lastname"], booking["lastname"], msg=f"lastname of {booking_id}")

    delete_booking(new_id, get_token())

def test_get_booking_ids_filtered_name_no_match():
    response = get_booking_ids({"firstname": "InconnuFirstname", "lastname": "InconnuLastname"})
    check.equal(response.status_code, 200)
    check.equal(response.json(), [])

CHECKIN = datetime(2050, 5, 10)
CHECKOUT = datetime(2050, 5, 15)

def day(date, offset=0):
    return (date + timedelta(days=offset)).strftime("%Y-%m-%d")

DATE_FILTER_BOOKING = {**VALID_BOOKING, "firstname": "Datefilter", "lastname": "Test",
                       "bookingdates": {"checkin": day(CHECKIN), "checkout": day(CHECKOUT)}}

# (filter, filter date, should the booking above be in the result?)
# each filter date is one day before / on / one day after the booking's own date
DATE_FILTER_CASES = [
    ("checkin",  day(CHECKIN, -1),  True),
    ("checkin",  day(CHECKIN),      True),
    ("checkin",  day(CHECKIN, +1),  False),
    ("checkout", day(CHECKOUT, -1), True),
    ("checkout", day(CHECKOUT),     True),
    ("checkout", day(CHECKOUT, +1), False),
]

@pytest.fixture
def dated_booking_id():
    booking_id = create_booking(DATE_FILTER_BOOKING).json()["bookingid"]
    yield booking_id
    delete_booking(booking_id, get_token())

@pytest.mark.parametrize("key, filter_date, expected", DATE_FILTER_CASES,
                         ids=["checkin day before", "checkin same day", "checkin day after",
                              "checkout day before", "checkout same day", "checkout day after"])
def test_get_booking_ids_filtered_date(dated_booking_id, key, filter_date, expected):
    # the fixture created the only booking that can match, so the result must hold 1 id (or 0)
    response = get_booking_ids({key: filter_date})
    check.equal(response.status_code, 200)
    ids = check_booking_id_list(response.json())

    expected_count = 1 if expected else 0
    check.equal(len(ids), expected_count, msg=f"{key}>={filter_date}: number of bookings")
    if len(ids) != expected_count:
        return  # wrong result: skip the read-back, it would send one request per id

    for booking_id in ids:
        found = get_booking(booking_id).json()
        check_booking(found)
        check.equal(booking_id, dated_booking_id, msg="returned booking is the test booking")
        check.greater_equal(found["bookingdates"][key], filter_date, msg=f"{key} of {booking_id}")


#------------------Get Booking---------------------------------#
def test_get_booking():
    response = get_booking(2)

    check.equal(response.status_code, 200)
    check.is_in("application/json", response.headers["Content-Type"])
    check_booking(response.json())

#------------------Create Booking---------------------------------#
def test_create_valid_booking():
    created = create_booking(VALID_BOOKING)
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
def test_create_invalid_booking(payload):
    created = create_booking(payload)
    if not (check.equal(created.status_code, 500)):
        check.is_in("application/json", created.headers["Content-Type"])
        check_booking_created(created.json())
        read = get_booking(created.json()["bookingid"])
        check_booking(read.json())
        check.not_equal(read.json(), payload, msg= "invalid payload was stored unchanged")

    # cleanup: the API accepted an invalid booking, so remove it from the shared server
    if created.status_code == 200:
        delete_booking(created.json()["bookingid"], get_token())

#------------------Update Booking---------------------------------#
UPDATED_BOOKING = {
    "firstname": "James",
    "lastname": "Smith",
    "totalprice": 222,
    "depositpaid": False,
    "bookingdates": {"checkin": "2020-02-01", "checkout": "2020-02-10"},
    "additionalneeds": "Lunch"
}

# the spec allows a token cookie or a basic auth header (admin:password123)
AUTH_HEADERS = {
    "cookie token": lambda: {"Cookie": f"token={get_token()}"},
    "basic auth": lambda: {"Authorization": "Basic YWRtaW46cGFzc3dvcmQxMjM="},
}

@pytest.mark.parametrize("auth", AUTH_HEADERS.values(), ids=AUTH_HEADERS.keys())
def test_update_booking(auth):
    booking_id = create_booking(VALID_BOOKING).json()["bookingid"]

    response = update_booking(booking_id, UPDATED_BOOKING, auth())
    check.equal(response.status_code, 200)
    check.is_in("application/json", response.headers["Content-Type"])
    check_booking(response.json())
    check.equal(response.json(), UPDATED_BOOKING, msg="update response")

    read = get_booking(booking_id)
    check_booking(read.json())
    check.equal(read.json(), UPDATED_BOOKING, msg="update - readout check")

    delete_booking(booking_id, get_token())

@pytest.mark.parametrize("auth_headers", [{}, {"Cookie": "token=invalid"}],
                         ids=["no auth", "wrong token"])
def test_update_booking_unauthorized(auth_headers):
    booking_id = create_booking(VALID_BOOKING).json()["bookingid"]

    response = update_booking(booking_id, UPDATED_BOOKING, auth_headers)
    check.equal(response.status_code, 403)

    read = get_booking(booking_id)
    check_booking(read.json())
    check.equal(read.json(), VALID_BOOKING, msg="booking must be unchanged")

    delete_booking(booking_id, get_token())



#------------------Partial Update Booking---------------------------------#
# one change per parameter, each sends only that parameter (values from UPDATED_BOOKING)
PARTIAL_UPDATES = {
    "firstname": {"firstname": UPDATED_BOOKING["firstname"]},
    "lastname": {"lastname": UPDATED_BOOKING["lastname"]},
    "totalprice": {"totalprice": UPDATED_BOOKING["totalprice"]},
    "depositpaid": {"depositpaid": UPDATED_BOOKING["depositpaid"]},
    "checkin": {"bookingdates": {"checkin": UPDATED_BOOKING["bookingdates"]["checkin"]}},
    "checkout": {"bookingdates": {"checkout": UPDATED_BOOKING["bookingdates"]["checkout"]}},
    "additionalneeds": {"additionalneeds": UPDATED_BOOKING["additionalneeds"]},
}

def test_partial_update_booking_each_parameter():
    booking_id = create_booking(VALID_BOOKING).json()["bookingid"]
    auth = {"Cookie": f"token={get_token()}"}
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

    delete_booking(booking_id, get_token())

@pytest.mark.parametrize("auth", AUTH_HEADERS.values(), ids=AUTH_HEADERS.keys())
def test_partial_update_booking_auth(auth):
    booking_id = create_booking(VALID_BOOKING).json()["bookingid"]
    change = PARTIAL_UPDATES["firstname"]

    response = patch_booking(booking_id, change, auth())
    check.equal(response.status_code, 200)
    check.equal(response.json(), merge_booking(VALID_BOOKING, change))

    delete_booking(booking_id, get_token())

@pytest.mark.parametrize("auth_headers", [{}, {"Cookie": "token=invalid"}],
                         ids=["no auth", "wrong token"])
def test_partial_update_booking_unauthorized(auth_headers):
    booking_id = create_booking(VALID_BOOKING).json()["bookingid"]

    response = patch_booking(booking_id, PARTIAL_UPDATES["firstname"], auth_headers)
    check.equal(response.status_code, 403)

    read = get_booking(booking_id)
    check_booking(read.json())
    check.equal(read.json(), VALID_BOOKING, msg="booking must be unchanged")

    delete_booking(booking_id, get_token())

INVALID_PARTIAL_UPDATES = {
    **{f"invalid {key} {value!r}": {key: value}
       for key in ("firstname", "lastname") for value in INVALID_STRINGS},
    **{f"invalid totalprice {value!r}": {"totalprice": value} for value in INVALID_INTEGERS},
    **{f"invalid depositpaid {value!r}": {"depositpaid": value} for value in INVALID_BOOL},
    **{f"{key} {value}": {"bookingdates": {key: value}}
       for key in ("checkin", "checkout") for value in INVALID_DATES},
}

@pytest.mark.parametrize("change", INVALID_PARTIAL_UPDATES.values(), ids=INVALID_PARTIAL_UPDATES.keys())
def test_partial_update_booking_invalid_data(change):
    booking_id = create_booking(VALID_BOOKING).json()["bookingid"]
    auth = {"Cookie": f"token={get_token()}"}

    response = patch_booking(booking_id, change, auth)
    check.greater_equal(response.status_code, 400, msg="wrong data type must be rejected")

    read = get_booking(booking_id)
    check_booking(read.json())
    check.equal(read.json(), VALID_BOOKING, msg="booking must be unchanged")

    delete_booking(booking_id, get_token())

#------------------Delete Booking---------------------------------#
def test_delete_booking():
    created = create_booking(VALID_BOOKING)
    check.equal(created.status_code, 200)
    booking_id = created.json()["bookingid"]
    check.equal(get_booking(booking_id).status_code, 200, msg="Booking exists before delete")

    deleted = delete_booking(booking_id, get_token())
    check.equal(deleted.status_code, 201, msg="Booking deleted")

    check.equal(get_booking(booking_id).status_code, 404, msg="gone after delete")

@pytest.mark.parametrize("token", [None, "invalid"],
                         ids=["no token", "wrong token"])
def test_delete_booking_unauthorized(token):
    booking_id = create_booking(VALID_BOOKING).json()["bookingid"]
    response = delete_booking(booking_id, token)
    check.equal(response.status_code, 403)
    check.equal(get_booking(booking_id).status_code, 200, msg="booking must still exist")
    delete_booking(booking_id, get_token())



#Todo Reihenfolge der Tests anpassen - Doppelte Negative Tests können positive Tests ergeben
#ToDo Spec Problem, normally delete gives 200 not 201, also health check
#ToDo Spec Problem, additional needs mandatory?
#ToDo checkin/checkout auslesen anzahl, erstellen, auslesen anzahl+1, auslesen aller ob datum wirklich richtig
