"""Test data shared by the test files."""
from datetime import datetime, timedelta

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

#------------------Date filter---------------------------------#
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

#------------------Update---------------------------------#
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
    "cookie token": lambda token: {"Cookie": f"token={token}"},
    "basic auth": lambda token: {"Authorization": "Basic YWRtaW46cGFzc3dvcmQxMjM="},
}

#------------------Partial update---------------------------------#
# one change per parameter, each sends only that parameter (values from UPDATED_BOOKING).
# The dates stay valid on their own against VALID_BOOKING (2025-01-01 to 2026-01-01)
# and also when applied one after the other.
PARTIAL_UPDATES = {
    "firstname": {"firstname": UPDATED_BOOKING["firstname"]},
    "lastname": {"lastname": UPDATED_BOOKING["lastname"]},
    "totalprice": {"totalprice": UPDATED_BOOKING["totalprice"]},
    "depositpaid": {"depositpaid": UPDATED_BOOKING["depositpaid"]},
    "checkin": {"bookingdates": {"checkin": "2025-06-01"}},
    "checkout": {"bookingdates": {"checkout": "2026-06-01"}},
    "additionalneeds": {"additionalneeds": UPDATED_BOOKING["additionalneeds"]},
}

INVALID_PARTIAL_UPDATES = {
    **{f"invalid {key} {value!r}": {key: value}
       for key in ("firstname", "lastname") for value in INVALID_STRINGS},
    **{f"invalid totalprice {value!r}": {"totalprice": value} for value in INVALID_INTEGERS},
    **{f"invalid depositpaid {value!r}": {"depositpaid": value} for value in INVALID_BOOL},
    **{f"{key} {value}": {"bookingdates": {key: value}}
       for key in ("checkin", "checkout") for value in INVALID_DATES},
}
