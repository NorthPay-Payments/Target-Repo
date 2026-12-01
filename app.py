import json
import math
import re
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlsplit
from uuid import uuid4


class PaymentHandler(BaseHTTPRequestHandler):
    payments = {}
    payment_path = re.compile(r"^/payments/([^/]+)$")
    capture_path = re.compile(r"^/payments/([^/]+)/capture$")

    def _send_json(self, status, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self):
        try:
            length = int(self.headers.get("Content-Length", ""))
        except ValueError:
            self._send_json(400, {"error": "invalid Content-Length"})
            return None
        if length < 0:
            self._send_json(400, {"error": "invalid Content-Length"})
            return None
        if length > 1_000_000:
            self._send_json(413, {"error": "request body too large"})
            return None
        try:
            payload = json.loads(self.rfile.read(length))
        except (json.JSONDecodeError, UnicodeDecodeError):
            self._send_json(400, {"error": "invalid JSON object"})
            return None
        if not isinstance(payload, dict):
            self._send_json(400, {"error": "invalid JSON object"})
            return None
        return payload

    def do_POST(self):
        path = urlsplit(self.path).path
        capture_match = self.capture_path.fullmatch(path)
        if capture_match:
            payment = self.payments.get(capture_match.group(1))
            if payment is None:
                self._send_json(404, {"error": "payment not found"})
            elif payment["status"] == "captured":
                self._send_json(409, {"error": "payment already captured"})
            else:
                payment["status"] = "captured"
                self._send_json(200, payment)
            return

        if path != "/payments":
            self._send_json(404, {"error": "not found"})
            return

        payload = self._read_json()
        if payload is None:
            return

        amount = payload.get("amount")
        currency = payload.get("currency")
        try:
            numeric_amount = float(amount)
        except (TypeError, ValueError, OverflowError):
            numeric_amount = float("nan")
        if (
            isinstance(amount, bool)
            or not isinstance(amount, (int, float))
            or not math.isfinite(numeric_amount)
            or numeric_amount <= 0
            or not isinstance(currency, str)
            or not re.fullmatch(r"[A-Z]{3}", currency)
        ):
            self._send_json(400, {"error": "amount and three-letter currency are required"})
            return

        payment = {
            "id": str(uuid4()),
            "amount": numeric_amount,
            "currency": currency,
            "status": "created",
        }
        self.payments[payment["id"]] = payment
        self._send_json(201, payment)

    def do_GET(self):
        payment_match = self.payment_path.fullmatch(urlsplit(self.path).path)
        if payment_match is None:
            self._send_json(404, {"error": "not found"})
            return
        payment = self.payments.get(payment_match.group(1))
        if payment is None:
            self._send_json(404, {"error": "payment not found"})
        else:
            self._send_json(200, payment)

    def log_message(self, format, *args):
        return


def create_server(host="127.0.0.1", port=8000):
    return HTTPServer((host, port), PaymentHandler)


if __name__ == "__main__":
    server = create_server()
    print(f"NorthPay Sandbox API listening on http://{server.server_address[0]}:{server.server_address[1]}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
