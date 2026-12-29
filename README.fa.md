# SDK رسمی Python واریزبین (`varizbin-python`)

کتابخانهٔ رسمی Python (نسخهٔ ۳.۱۰ به بالا، بدون وابستگی خارجی) برای اتصال ربات‌های تلگرام و بله به **[واریزبین](https://varizbin.ir)** و تأیید خودکار پرداخت کارت‌به‌کارت.

- پول مستقیم به کارت فروشنده واریز می‌شود (صفر کارمزد)
- امضای امن `HMAC-SHA256` به‌همراه `X-Nonce` و `X-Content-SHA256` در آپلود رسید
- پشتیبانی از **Webhook** و **Long Polling** (بدون نیاز به دامنه عمومی)
- مستندات کامل آنلاین: [https://varizbin.ir/docs](https://varizbin.ir/docs)

## شروع سریع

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
```

## اجرای ربات نمونه (تلگرام و بله)

```bash
PLATFORM=telegram BOT_TOKEN=123:ABC VARIZBIN_API_KEY=pk_test_... VARIZBIN_API_SECRET=sk_test_... python bot_example.py
```

برای پیام‌رسان بله کافی است `PLATFORM=bale` بگذارید.

## اجرای تست‌ها

```bash
python -m unittest test_sdk.py
```

## سایر SDKهای رسمی واریزبین

- PHP SDK: [varizbin/varizbin-php](https://github.com/varizbin/varizbin-php)
- Node.js SDK: [varizbin/varizbin-node](https://github.com/varizbin/varizbin-node)
- Go SDK: [varizbin/varizbin-go](https://github.com/varizbin/varizbin-go)
- C# / .NET SDK: [varizbin/varizbin-csharp](https://github.com/varizbin/varizbin-csharp)
