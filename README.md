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
- The `checkin` filter behaves like `>` instead of the documented `>=`.
- The `checkout` filter on its own is ignored and returns all bookings.

The server is shared by everyone using it, so results can change between runs.
