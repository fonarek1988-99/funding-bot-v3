import asyncio
from weex import get_weex_funding


async def main():
    data = await get_weex_funding()

    print("Монет найдено:", len(data))

    for symbol, info in list(data.items())[:10]:
        print(symbol, info)


asyncio.run(main())