# NorthPay Sandbox API

A small, in-memory HTTP API for creating, retrieving, and capturing payments.
It uses only the Python standard library.

## Run

Requires Python 3. Run the server with:

```sh
python app.py
```

The API listens on `http://127.0.0.1:8000`.

## Endpoints

- `POST /payments` — create a payment with a JSON body such as
  `{"amount": 12.5, "currency": "USD"}`. Returns `201` and the payment.
- `GET /payments/{id}` — retrieve a payment.
- `POST /payments/{id}/capture` — capture a created payment.

Payments start with status `created` and become `captured`. Unknown payments
return `404`; capturing an already captured payment returns `409`. Payment
data is held in memory and is lost when the server stops.

## Tests

Run the API tests with:

```sh
python -m unittest discover -s tests
```

## Deliberate starter gaps

This sandbox stores money as floating-point numbers and does not implement
idempotency keys, refunds, or an audit log. Its tests are intentionally thin.
