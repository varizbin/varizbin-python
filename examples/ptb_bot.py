"""python-telegram-bot v20+ example for Varizbin Python SDK.

Install PTB in your project: pip install python-telegram-bot
Run with env vars from .env.example:
    BOT_TOKEN=... VARIZBIN_API_KEY=... VARIZBIN_API_SECRET=... python examples/ptb_bot.py
"""
from __future__ import annotations

import asyncio
import os
import sys
import time
from pathlib import Path

from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from varizbin_sdk import VarizbinClient  # noqa: E402

varizbin = VarizbinClient(
    base_url=os.getenv("VARIZBIN_BASE_URL") or "https://varizbin.ir",
    api_key=os.environ["VARIZBIN_API_KEY"],
    api_secret=os.environ["VARIZBIN_API_SECRET"],
)


async def buy(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_user.id if update.effective_user else 0
    order_id = f"inv-{int(time.time())}-{user_id}"
    res = await asyncio.to_thread(
        varizbin.create,
        {
            "order_id": order_id,
            "amount_toman": 150000,
            "customer_ref": f"tg:{user_id}",
            "description": "Order from python-telegram-bot",
        },
    )
    data = res.get("data", {})
    if update.message:
        await update.message.reply_text(
            f"Order #{order_id}\n"
            f"Payable: {data.get('payable_amount_toman')} Toman\n"
            f"Link: {data.get('payment_url')}"
        )


def main() -> None:
    app = Application.builder().token(os.environ["BOT_TOKEN"]).build()
    app.add_handler(CommandHandler("buy", buy))
    app.run_polling()


if __name__ == "__main__":
    main()
