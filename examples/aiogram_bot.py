"""aiogram v3 example for Varizbin Python SDK.

Install aiogram in your project: pip install aiogram
Run with env vars from .env.example:
    BOT_TOKEN=... VARIZBIN_API_KEY=... VARIZBIN_API_SECRET=... python examples/aiogram_bot.py
"""
from __future__ import annotations

import asyncio
import os
import sys
import time
from pathlib import Path

from aiogram import Bot, Dispatcher
from aiogram.filters import Command
from aiogram.types import Message

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from varizbin_sdk import VarizbinClient  # noqa: E402

varizbin = VarizbinClient(
    base_url=os.getenv("VARIZBIN_BASE_URL") or "https://varizbin.ir",
    api_key=os.environ["VARIZBIN_API_KEY"],
    api_secret=os.environ["VARIZBIN_API_SECRET"],
)
dp = Dispatcher()


@dp.message(Command("buy"))
async def buy_handler(message: Message) -> None:
    user_id = message.from_user.id if message.from_user else 0
    order_id = f"inv-{int(time.time())}-{user_id}"
    res = await asyncio.to_thread(
        varizbin.create,
        {
            "order_id": order_id,
            "amount_toman": 150000,
            "customer_ref": f"tg:{user_id}",
            "description": "Order from aiogram bot",
        },
    )
    data = res.get("data", {})
    await message.answer(
        f"Order #{order_id}\n"
        f"Payable: {data.get('payable_amount_toman')} Toman\n"
        f"Link: {data.get('payment_url')}"
    )


async def main() -> None:
    bot = Bot(token=os.environ["BOT_TOKEN"])
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
