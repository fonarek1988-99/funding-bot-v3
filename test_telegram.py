import asyncio
from aiogram import Bot

BOT_TOKEN = "8643409204:AAHVLHupkKv5-0r_BAe3y2eaxDiHVimjWqY"
CHAT_ID = 422327043  # твой id

async def main():
    bot = Bot(BOT_TOKEN)

    await bot.send_message(
        CHAT_ID,
        "🚀 Funding Bot v3 успешно подключен"
    )

    print("Сообщение отправлено")

asyncio.run(main())