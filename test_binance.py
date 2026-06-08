import asyncio
from binance import get_binance_funding


async def main():
    data = await get_binance_funding()

    print("Монет найдено:", len(data))

    for symbol, info in list(data.items())[:10]:
        print(symbol, info)


asyncio.run(main())