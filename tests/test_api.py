import http.client
import json
import threading
import unittest

from app import PaymentHandler, create_server


class PaymentApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = create_server(port=0)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.port = cls.server.server_address[1]

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def setUp(self):
        PaymentHandler.payments = {}

    def request(self, method, path, payload=None):
        connection = http.client.HTTPConnection("127.0.0.1", self.port)
        body = json.dumps(payload) if payload is not None else None
        headers = {"Content-Type": "application/json"} if body else {}
        connection.request(method, path, body=body, headers=headers)
        response = connection.getresponse()
        result = json.loads(response.read())
        connection.close()
        return response.status, result

    def test_create_retrieve_and_capture_payment(self):
        status, created = self.request(
            "POST", "/payments", {"amount": 12.5, "currency": "USD"}
        )
        self.assertEqual(status, 201)
        self.assertEqual(created["amount"], 12.5)
        self.assertEqual(created["currency"], "USD")
        self.assertEqual(created["status"], "created")

        status, retrieved = self.request("GET", f"/payments/{created['id']}")
        self.assertEqual(status, 200)
        self.assertEqual(retrieved, created)

        status, captured = self.request(
            "POST", f"/payments/{created['id']}/capture"
        )
        self.assertEqual(status, 200)
        self.assertEqual(captured["status"], "captured")

    def test_missing_payment_returns_not_found(self):
        status, _ = self.request("GET", "/payments/missing")
        self.assertEqual(status, 404)

    def test_capture_is_not_repeatable(self):
        _, created = self.request(
            "POST", "/payments", {"amount": 2, "currency": "USD"}
        )
        self.request("POST", f"/payments/{created['id']}/capture")
        status, _ = self.request("POST", f"/payments/{created['id']}/capture")
        self.assertEqual(status, 409)

    def test_invalid_payment_is_rejected(self):
        status, _ = self.request(
            "POST", "/payments", {"amount": -1, "currency": "USD"}
        )
        self.assertEqual(status, 400)

    def test_unknown_route_returns_not_found(self):
        status, _ = self.request("GET", "/refunds")
        self.assertEqual(status, 404)


if __name__ == "__main__":
    unittest.main()
