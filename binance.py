import aiohttp

URL = "https://fapi.binance.com/fapi/v1/premiumIndex"


async def get_binance_funding():
    async with aiohttp.ClientSession() as session:
        async with session.get(URL) as r:
            data = await r.json()

    result = {}

    for item in data:
        try:
            result[item["symbol"]] = {
                "fundingRate": float(item["lastFundingRate"]) * 100,
                "interval": 8
            }
        except:
            pass

    return result