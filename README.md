# Varizbin Python SDK

[![CI](https://github.com/varizbin/varizbin-python/actions/workflows/ci.yml/badge.svg)](https://github.com/varizbin/varizbin-python/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-black.svg)](LICENSE)

Official, zero-dependency Python 3.10+ SDK for **[Varizbin (واریزبین)](https://varizbin.ir)** — automated card-to-card payment verification for Telegram and Bale bots.

- Direct deposit to seller bank card (zero commission, non-custodial)
- HMAC-SHA256 request signing with mandatory `X-Nonce` and `X-Content-SHA256` on receipt uploads
- Supports both **Webhook** (`X-Varizbin-Signature`) and **Long Polling** (`GET /api/v1/orders/{id}`)
- Full documentation: [https://varizbin.ir/docs](https://varizbin.ir/docs)
- Persian guide: [README.fa.md](README.fa.md)

## Quick Start

```python
import os
from varizbin_sdk import VarizbinClient

client = VarizbinClient(
    base_url="https://varizbin.ir",
    api_key=os.environ["VARIZBIN_API_KEY"],
    api_secret=os.environ["VARIZBIN_API_SECRET"],
)

order = client.create({
    "order_id": "inv-1001",
    "amount_toman": 150000,
    "customer_ref": "tg:123456789",
})

print(order["data"]["payable_amount_toman"])
```

## Included Files

- `varizbin_sdk.py` — Primary client (`create`, `get`, `claim`, `cancel`, `simulate_pay`, `verify_webhook`)
- `bot_example.py` — Complete Telegram & Bale long-polling bot example
- `webhook_example.py` — Signed webhook receiver example (`http.server`)
- `examples/aiogram_bot.py` — aiogram v3 Telegram bot framework example
- `examples/ptb_bot.py` — python-telegram-bot v20+ example
- `.env.example` — Environment variable template (never commit real secrets)
- `test_sdk.py` — Offline unit tests (`unittest`)

## Run Tests

```bash
python -m unittest test_sdk.py
```

## Links

- Website: [https://varizbin.ir](https://varizbin.ir)
- API Docs: [https://varizbin.ir/docs](https://varizbin.ir/docs)
- Guides: [https://varizbin.ir/guides](https://varizbin.ir/guides)
- PHP SDK: [varizbin/varizbin-php](https://github.com/varizbin/varizbin-php)
- Node.js SDK: [varizbin/varizbin-node](https://github.com/varizbin/varizbin-node)
- Go SDK: [varizbin/varizbin-go](https://github.com/varizbin/varizbin-go)
- C# SDK: [varizbin/varizbin-csharp](https://github.com/varizbin/varizbin-csharp)
