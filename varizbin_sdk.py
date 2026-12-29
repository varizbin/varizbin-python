"""Official Python SDK for Varizbin (zero external dependencies, Python 3.10+).

Automated card-to-card payment verification for Telegram and Bale bots.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from typing import Any, Dict, Optional, Union


class VarizbinClient:
    def __init__(self, base_url: str, api_key: str, api_secret: str, timeout: int = 15) -> None:
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.api_secret = api_secret
        self.timeout = timeout

    def _sign(self, method: str, path_with_query: str, timestamp: str, nonce: str, raw_body_or_hash: str = "") -> str:
        canonical = f"{method.upper()}\n{path_with_query}\n{timestamp}\n{nonce}\n{raw_body_or_hash}"
        return hmac.new(
            self.api_secret.encode("utf-8"),
            canonical.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()

    def _parse_response(self, raw: str, status: int) -> Dict[str, Any]:
        try:
            parsed = json.loads(raw) if raw else {}
            if not isinstance(parsed, dict):
                parsed = {"ok": False, "error": {"code": "INVALID_JSON", "message": raw or f"HTTP {status}"}}
        except Exception:
            parsed = {"ok": False, "error": {"code": "INVALID_JSON", "message": raw or f"HTTP {status}"}}
        parsed["_http_status"] = status
        return parsed

    def _request(self, method: str, path_with_query: str, body: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        upper = method.upper()
        raw_body = json.dumps(body, ensure_ascii=False, separators=(",", ":")) if body is not None and upper != "GET" else ""
        ts = str(int(time.time()))
        nonce = os.urandom(12).hex()
        sig = self._sign(upper, path_with_query, ts, nonce, raw_body)

        headers = {
            "Accept": "application/json",
            "X-API-Key": self.api_key,
            "X-Timestamp": ts,
            "X-Nonce": nonce,
            "X-Signature": sig,
        }
        data_bytes = None
        if raw_body:
            headers["Content-Type"] = "application/json; charset=utf-8"
            data_bytes = raw_body.encode("utf-8")

        req = urllib.request.Request(
            f"{self.base_url}{path_with_query}",
            data=data_bytes,
            headers=headers,
            method=upper,
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                return self._parse_response(resp.read().decode("utf-8", errors="replace"), resp.status)
        except urllib.error.HTTPError as e:
            return self._parse_response(e.read().decode("utf-8", errors="replace"), e.code)

    def create(self, params: Dict[str, Any]) -> Dict[str, Any]:
        return self._request("POST", "/api/v1/orders", params)

    def get(self, order_id: str, by_merchant_id: bool = False) -> Dict[str, Any]:
        q = "?by=merchant" if by_merchant_id else ""
        return self._request("GET", f"/api/v1/orders/{urllib.parse.quote(order_id, safe='')}{q}")

    def claim(self, order_id: str, receipt_file_path: Optional[str] = None, by_merchant_id: bool = False) -> Dict[str, Any]:
        q = "?by=merchant" if by_merchant_id else ""
        path_with_query = f"/api/v1/orders/{urllib.parse.quote(order_id, safe='')}/claim{q}"
        if not receipt_file_path:
            return self._request("POST", path_with_query, {})

        boundary = f"----Varizbin{uuid.uuid4().hex}"
        filename = os.path.basename(receipt_file_path).replace('"', "").replace("\r", "").replace("\n", "") or "receipt.bin"
        with open(receipt_file_path, "rb") as f:
            file_bytes = f.read()

        body = (
            f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="receipt"; filename="{filename}"\r\n'
            f"Content-Type: application/octet-stream\r\n\r\n"
        ).encode("utf-8") + file_bytes + f"\r\n--{boundary}--\r\n".encode("utf-8")

        ts = str(int(time.time()))
        nonce = os.urandom(12).hex()
        body_hash = hashlib.sha256(file_bytes).hexdigest()
        sig = self._sign("POST", path_with_query, ts, nonce, body_hash)
        req = urllib.request.Request(
            f"{self.base_url}{path_with_query}",
            data=body,
            headers={
                "Accept": "application/json",
                "Content-Type": f"multipart/form-data; boundary={boundary}",
                "X-API-Key": self.api_key,
                "X-Timestamp": ts,
                "X-Nonce": nonce,
                "X-Content-SHA256": body_hash,
                "X-Signature": sig,
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=max(30, self.timeout)) as resp:
                return self._parse_response(resp.read().decode("utf-8", errors="replace"), resp.status)
        except urllib.error.HTTPError as e:
            return self._parse_response(e.read().decode("utf-8", errors="replace"), e.code)

    def cancel(self, order_id: str, by_merchant_id: bool = False) -> Dict[str, Any]:
        q = "?by=merchant" if by_merchant_id else ""
        return self._request("POST", f"/api/v1/orders/{urllib.parse.quote(order_id, safe='')}/cancel{q}", {})

    def simulate_pay(self, order_id: str, by_merchant_id: bool = False) -> Dict[str, Any]:
        q = "?by=merchant" if by_merchant_id else ""
        return self._request("POST", f"/api/v1/orders/{urllib.parse.quote(order_id, safe='')}/simulate-pay{q}", {})

    def verify_webhook(self, raw_body: Union[str, bytes], headers: Dict[str, Any], max_age_seconds: int = 300) -> bool:
        body_bytes = raw_body if isinstance(raw_body, bytes) else str(raw_body).encode("utf-8")
        norm = {str(k).lower(): str(v).strip() for k, v in headers.items()}
        ts = norm.get("x-varizbin-timestamp", "")
        sig = norm.get("x-varizbin-signature", "").lower()
        if not (ts.isascii() and ts.isdigit()) or len(sig) != 64:
            return False
        if not all(c in "0123456789abcdef" for c in sig):
            return False
        if abs(int(time.time()) - int(ts)) > max_age_seconds:
            return False
        expected = hmac.new(
            self.api_secret.encode("utf-8"),
            f"{ts}.".encode("utf-8") + body_bytes,
            hashlib.sha256,
        ).hexdigest()
        return hmac.compare_digest(expected, sig)


__all__ = ["VarizbinClient"]
