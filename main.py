from datetime import datetime
from zoneinfo import ZoneInfo
import asyncio

from aiogram import Bot, Dispatcher
from aiogram.types import (
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    CallbackQuery
)

from config import (
    BOT_TOKEN,
    THRESHOLD,
    SCAN_INTERVAL,
    ADMIN_IDS,
    ALERT_TIMES,
    ALERT_DURATION
)

from binance import get_binance_funding
from weex import get_weex_funding

from scanner import check_and_update
from state import state, mute, stop


bot = Bot(BOT_TOKEN)
dp = Dispatcher()
def alert_window_active():
    now = datetime.now(
        ZoneInfo("Europe/Kyiv")
    )

    current_minutes = now.hour * 60 + now.minute

    for t in ALERT_TIMES:

        h, m = map(int, t.split(":"))

        start = h * 60 + m
        end = start + ALERT_DURATION

        if start <= current_minutes < end:
            return True

    return False

def keyboard(symbol):
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="✅ Взял сигнал",
                    callback_data=f"take:{symbol}"
                )
            ],
            [
                InlineKeyboardButton(
                    text="🔕 Мут 6ч",
                    callback_data=f"mute:{symbol}"
                )
            ],
            [
                InlineKeyboardButton(
                    text="⛔ Стоп",
                    callback_data=f"stop:{symbol}"
                )
            ]
        ]
    )


async def send_alert(symbol, funding, exchange):

    count = state[symbol]["count"]

    text = (
        f"🚨 FUNDING ALERT\n\n"
        f"Биржа: {exchange}\n"
        f"Монета: {symbol}\n"
        f"Funding: {funding:.4f}%\n"
        f"Сигнал №{count}"
    )

    for admin in ADMIN_IDS:
        try:
            await bot.send_message(
                admin,
                text,
                reply_markup=keyboard(symbol)
            )
        except Exception as e:
            print("Send error:", e)


@dp.callback_query()
async def callback_handler(call: CallbackQuery):

    data = call.data
    symbol = data.split(":")[1]

    if data.startswith("take"):
        state[symbol]["active"] = False

        await call.message.edit_text(
            call.message.text + "\n\n✅ Сигнал взят"
        )

    elif data.startswith("mute"):
        mute(symbol, 6)

        await call.message.edit_text(
            call.message.text + "\n\n🔕 Мут на 6 часов"
        )

    elif data.startswith("stop"):
        stop(symbol)

        await call.message.edit_text(
            call.message.text + "\n\n⛔ Остановлено"
        )

    await call.answer()


async def loop():

    while True:

        try:

            print("Проверка funding...")
            print(datetime.now(ZoneInfo("Europe/Kyiv")))
            if not alert_window_active():
                print("Не время для сигналов")
                await asyncio.sleep(SCAN_INTERVAL)
                continue
            binance = await get_binance_funding()
            weex = await get_weex_funding()

            for symbol, info in binance.items():

                funding = info["fundingRate"]

                if funding <= THRESHOLD:

                    ok = check_and_update(
                        symbol,
                        funding,
                        THRESHOLD,
                        30
                    )

                    if ok:
                        await send_alert(
                            symbol,
                            funding,
                            "BINANCE"
                        )

            for symbol, info in weex.items():

                funding = info["fundingRate"]

                if funding <= THRESHOLD:

                    ok = check_and_update(
                        symbol,
                        funding,
                        THRESHOLD,
                        30
                    )

                    if ok:
                        await send_alert(
                            symbol,
                            funding,
                            "WEEX"
                        )

        except Exception as e:
            print("Loop error:", e)

        await asyncio.sleep(SCAN_INTERVAL)


async def main():

    asyncio.create_task(loop())

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())