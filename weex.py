import aiohttp

WEEX_URL = "https://api-contract.weex.com/capi/v2/market/currentFundRate"


async def get_weex_funding():
    async with aiohttp.ClientSession() as session:
        async with session.get(WEEX_URL) as r:
            data = await r.json()

    result = {}

    if isinstance(data, dict):
        items = data.get("data", [])
    elif isinstance(data, list):
        items = data
    else:
        items = []

    for item in items:
        try:
            symbol = item["symbol"].upper()

            result[symbol] = {
                "fundingRate": float(item["fundingRate"]) * 100,
                "interval": int(item["collectCycle"]) // 60
            }

        except Exception:
            pass

    return result