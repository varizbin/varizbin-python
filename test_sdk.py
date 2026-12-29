"""Offline unit tests for the Varizbin Python SDK."""
from __future__ import annotations

import hashlib
import hmac
import time
import unittest

from varizbin_sdk import VarizbinClient


class VarizbinSdkTest(unittest.TestCase):
    def setUp(self) -> None:
        self.secret = "test_secret_key_for_unit_tests_only"
        self.client = VarizbinClient("https://varizbin.ir", "pk_test_demo", self.secret)

    def test_canonical_signature(self) -> None:
        expected = hmac.new(
            self.secret.encode("utf-8"),
            b'POST\n/api/v1/orders\n1700000000\nabc123def456\n{"a":1}',
            hashlib.sha256,
        ).hexdigest()
        actual = self.client._sign("post", "/api/v1/orders", "1700000000", "abc123def456", '{"a":1}')
        self.assertEqual(actual, expected)

    def test_valid_webhook_headers(self) -> None:
        now = str(int(time.time()))
        raw = '{"event":"order.paid","event_id":"evt_1","order":{"id":"ord_1","delivered_once":true}}'
        sig = hmac.new(self.secret.encode("utf-8"), f"{now}.{raw}".encode("utf-8"), hashlib.sha256).hexdigest()

        self.assertTrue(self.client.verify_webhook(raw, {"X-Varizbin-Timestamp": now, "X-Varizbin-Signature": sig}))
        self.assertTrue(self.client.verify_webhook(raw.encode("utf-8"), {"x-varizbin-timestamp": now, "x-varizbin-signature": sig.upper()}))
        self.assertFalse(self.client.verify_webhook(raw.encode("utf-8"), {"x-unknown-timestamp": now, "x-unknown-signature": sig}))

    def test_reject_invalid_webhooks(self) -> None:
        now = str(int(time.time()))
        raw = '{"event":"order.paid","event_id":"evt_1"}'
        sig = hmac.new(self.secret.encode("utf-8"), f"{now}.{raw}".encode("utf-8"), hashlib.sha256).hexdigest()

        self.assertFalse(self.client.verify_webhook(raw + " ", {"X-Varizbin-Timestamp": now, "X-Varizbin-Signature": sig}))

        old_ts = str(int(time.time()) - 600)
        old_sig = hmac.new(self.secret.encode("utf-8"), f"{old_ts}.{raw}".encode("utf-8"), hashlib.sha256).hexdigest()
        self.assertFalse(self.client.verify_webhook(raw, {"X-Varizbin-Timestamp": old_ts, "X-Varizbin-Signature": old_sig}))

        self.assertFalse(self.client.verify_webhook(raw, {"X-Varizbin-Timestamp": "invalid", "X-Varizbin-Signature": sig}))
        self.assertFalse(self.client.verify_webhook(raw, {"X-Varizbin-Timestamp": now, "X-Varizbin-Signature": "deadbeef"}))


if __name__ == "__main__":
    unittest.main()
