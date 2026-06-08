import time
from state import state


def check_and_update(symbol, funding, threshold, burst_limit):
    now = time.time()

    if symbol not in state:
        state[symbol] = {
            "count": 0,
            "active": True,
            "last_sent": 0,
            "mute_until": 0,
            "stopped": False
        }

    s = state[symbol]

    if s["stopped"]:
        return False

    if now < s["mute_until"]:
        return False

    if funding > threshold:
        return False

    s["count"] += 1
    s["last_sent"] = now

    return True