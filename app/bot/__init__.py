from aiogram import Bot, Dispatcher
from aiogram.filters import Command
from aiogram.types import Message, WebAppInfo
from app.config import settings

bot = Bot(token=settings.BOT_TOKEN)
dp = Dispatcher()


@dp.message(Command("start"))
async def cmd_start(message: Message):
    webapp_url = f"{settings.BASE_WEBAPP_URL}/webapp"
    keyboard = {
        "inline_keyboard": [
            [{"text": "🛍️ Open Shop", "web_app": {"url": webapp_url}}]
        ]
    }
    await message.answer(
        "Welcome to our shop! Click the button below to browse our products.",
        reply_markup=keyboard,
    )


@dp.message(Command("help"))
async def cmd_help(message: Message):
    await message.answer(
        "Use /start to open the shop.\n"
        "You can browse products, add them to cart, and place orders."
    )


async def notify_status_change(bot: Bot, chat_id: int, order_id: int, new_status: str):
    """Send notification about order status change."""
    try:
        await bot.send_message(
            chat_id=chat_id,
            text=f"📦 Order #{order_id} status updated: {new_status}"
        )
    except Exception:
        pass  # Bot might not have access to chat


async def start_bot():
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


async def stop_bot():
    await bot.session.close()
