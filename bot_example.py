"""ربات نمونهٔ کامل Python واریزبین (Varizbin) برای تلگرام و بله (Long Polling بدون نیاز به دامنه عمومی)."""
from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request

from varizbin_sdk import VarizbinClient

PLATFORM = os.getenv("PLATFORM", "telegram")  # telegram | bale
BOT_TOKEN = os.getenv("BOT_TOKEN", "")
API_BASE = "https://tapi.bale.ai" if PLATFORM == "bale" else "https://api.telegram.org"

varizbin = VarizbinClient(
    base_url=os.getenv("VARIZBIN_BASE_URL") or "https://varizbin.ir",
    api_key=os.getenv("VARIZBIN_API_KEY") or "",
    api_secret=os.getenv("VARIZBIN_API_SECRET") or "",
)

delivered: set[str] = set()


def bot_call(method: str, payload: dict) -> dict:
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        f"{API_BASE}/bot{BOT_TOKEN}/{method}",
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=35) as resp:
            return json.loads(resp.read().decode("utf-8", errors="replace"))
    except urllib.error.HTTPError as e:
        try:
            return json.loads(e.read().decode("utf-8", errors="replace"))
        except Exception:
            return {"ok": False, "error_code": e.code}


def main() -> None:
    if not BOT_TOKEN:
        raise SystemExit("لطفاً متغیر BOT_TOKEN را تنظیم کنید.")
    offset = 0
    print(f"ربات نمونه Python واریزبین ({PLATFORM}) فعال شد.")
    while True:
        try:
            updates = bot_call("getUpdates", {"offset": offset, "timeout": 25})
            if not updates.get("ok"):
                time.sleep(3)
                continue
            for u in updates.get("result", []):
                offset = u["update_id"] + 1
                if "message" in u:
                    chat_id = (u["message"].get("chat") or {}).get("id")
                    if chat_id is None:
                        continue
                    text = (u["message"].get("text") or "").strip()
                    if text in ("/start", "/buy"):
                        res = varizbin.create({
                            "order_id": f"py-{chat_id}-{int(time.time())}",
                            "amount_toman": 90000,
                            "customer_ref": f"{PLATFORM}:{chat_id}",
                            "description": "خرید محصول نمونه (Python)",
                        })
                        if res.get("ok"):
                            d = res["data"]
                            bot_call("sendMessage", {
                                "chat_id": chat_id,
                                "text": (
                                    f"💳 فاکتور ایجاد شد\n"
                                    f"مبلغ دقیق: {d['payable_amount_toman']:,} تومان\n"
                                    f"کارت: {d['card']['number']}\n"
                                    f"به نام: {d['card']['holder_name']}\n"
                                    f"صفحه پرداخت: {d['payment_url']}"
                                ),
                                "reply_markup": {
                                    "inline_keyboard": [
                                        [{"text": "🔄 بررسی پرداخت", "callback_data": f"check:{d['id']}"}],
                                        [{"text": "✅ واریز کردم", "callback_data": f"claim:{d['id']}"}],
                                        [{"text": "❌ لغو", "callback_data": f"cancel:{d['id']}"}],
                                    ]
                                },
                            })
                        else:
                            err = (res.get("error") or {}).get("message", "نامشخص")
                            bot_call("sendMessage", {"chat_id": chat_id, "text": f"خطا: {err}"})
                elif "callback_query" in u:
                    cb = u["callback_query"]
                    try:
                        bot_call("answerCallbackQuery", {"callback_query_id": cb["id"]})
                    except Exception:
                        pass
                    chat_id = ((cb.get("message") or {}).get("chat") or {}).get("id")
                    raw_cb = cb.get("data") or ""
                    if chat_id is None or ":" not in raw_cb:
                        continue
                    action, oid = raw_cb.split(":", 1)
                    if not oid:
                        continue
                    if action == "check":
                        st = varizbin.get(oid)
                        if not st.get("ok"):
                            err = (st.get("error") or {}).get("message", "خطا در بررسی وضعیت")
                            bot_call("sendMessage", {"chat_id": chat_id, "text": f"خطا: {err}"})
                        elif st["data"]["status"] == "paid" and oid not in delivered:
                            delivered.add(oid)
                            bot_call("sendMessage", {"chat_id": chat_id, "text": f"✅ پرداخت تأیید شد! سفارش {st['data']['order_id']} تحویل شد."})
                        else:
                            bot_call("sendMessage", {"chat_id": chat_id, "text": f"وضعیت فعلی: {(st.get('data') or {}).get('status', 'نامشخص')}"})
                    elif action == "claim":
                        cl = varizbin.claim(oid)
                        bot_call("sendMessage", {"chat_id": chat_id, "text": "⏳ درخواست بررسی ثبت شد." if cl.get("ok") else f"خطا: {(cl.get('error') or {}).get('message', 'امکان ثبت وجود ندارد')}"})
                    elif action == "cancel":
                        cn = varizbin.cancel(oid)
                        bot_call("sendMessage", {"chat_id": chat_id, "text": "سفارش لغو شد." if cn.get("ok") else "امکان لغو وجود ندارد."})
        except Exception as exc:
            print("Loop error:", exc)
            time.sleep(3)


if __name__ == "__main__":
    main()
