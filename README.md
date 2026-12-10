# Test_API

API tests for [Restful-Booker](https://restful-booker.herokuapp.com/), a public practice API for learning API testing.
Written in Python with pytest.

## What is tested

| Endpoint | Tests |
|---|---|
| `GET /ping` | health check |
| `POST /auth` | valid login, wrong / missing credentials |
| `GET /booking` | all ids, filter by name, filter by checkin / checkout date |
| `GET /booking/:id` | read a booking, data types of every field |
| `POST /booking` | valid booking, invalid data types, invalid date formats, checkout before checkin |
| `PUT /booking/:id` | full update with cookie token and basic auth, unauthorized |
| `PATCH /booking/:id` | update every field one by one, auth, unauthorized, invalid data types |
| `DELETE /booking/:id` | delete, unauthorized |

`pytest-check` is used so that one test reports all failed checks instead of stopping at the first one.

## Setup

Requires [uv](https://docs.astral.sh/uv/).

```
uv sync
```

## Run the tests

```
uv run pytest
```

An HTML report is written to `reports/report.html`.

## Findings

Restful-Booker contains intentional bugs. Failing tests document behaviour that differs from the spec or from common REST practice:

- `POST /auth` with wrong credentials returns `200` with `{"reason": "Bad credentials"}` instead of `401`.
- `DELETE /booking/:id` and `GET /ping` return `201` (as defined in the spec). The HTTP response should be `200` / `204`.
- Invalid data (wrong types, wrong date formats, checkout before checkin) is accepted with `200`; some date formats are stored as `0NaN-aN-aN`.
- `PATCH /booking/:id` with only one date (e.g. `{"bookingdates": {"checkin": "2025-06-01"}}`) wipes the other date: it is stored as `0NaN-aN-aN`.
- The `checkin` filter behaves like `>` instead of the documented `>=`.
- The `checkin` filter also returns bookings whose checkin is `0NaN-aN-aN` (an invalid date stored by another user), whatever the filter date.
- The `checkout` filter works the wrong way round: it returns bookings with checkout `<=` the filter date instead of `>=`. Since most bookings check out before the test date, it looks as if the filter were ignored.

The server is shared by everyone using it, so results can change between runs.
Other users' bookings can show up in filter results, or be changed or deleted while a test reads them.
The `token` fixture gets a new token for every test, because the server sometimes stops accepting
a token during a run, and the tests using it then fail with `403`.
