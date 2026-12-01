# Initial_Repo
Small starter repository, the NorthPay Sandbox API. It exposes three endpoints (POST /payments, GET /payments/{id}, POST /payments/{id}/capture) and has deliberate gaps: money stored as floating-point numbers, no idempotency keys, no refunds, no audit log, and thin tests. The agents buildt work on this repository.
