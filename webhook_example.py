"""Example Varizbin signed webhook receiver in Python (zero external dependencies).

Run:
    VARIZBIN_API_SECRET=sk_test_... PORT=8080 python webhook_example.py
"""
from __future__ import annotations

import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer

from varizbin_sdk import VarizbinClient

client = VarizbinClient(
    base_url=os.getenv("VARIZBIN_BASE_URL") or "https://varizbin.ir",
    api_key=os.getenv("VARIZBIN_API_KEY") or "",
    api_secret=os.getenv("VARIZBIN_API_SECRET") or "",
)


class WebhookHandler(BaseHTTPRequestHandler):
    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length", "0"))
        raw_body = self.rfile.read(length)
        headers = {k: v for k, v in self.headers.items()}
        if not client.verify_webhook(raw_body, headers):
            self.send_response(401)
            self.end_headers()
            self.wfile.write(b"Invalid signature")
            return

        payload = json.loads(raw_body.decode("utf-8"))
        event = payload.get("event", "")
        event_id = payload.get("event_id", "")
        order = payload.get("order") or {}

        # Always persist event_id and order.id in your database to guarantee one-time delivery!
        if event == "order.paid" and order.get("delivered_once"):
            print(f"Delivered order {order.get('order_id')} (event {event_id})")

        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"ok")


if __name__ == "__main__":
    port = int(os.getenv("PORT", "8080"))
    print(f"Varizbin webhook receiver listening on http://127.0.0.1:{port}")
    HTTPServer(("127.0.0.1", port), WebhookHandler).serve_forever()
