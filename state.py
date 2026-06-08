import time

state = {}


def mute(symbol, hours):
    if symbol not in state:
        state[symbol] = {}

    state[symbol]["mute_until"] = time.time() + hours * 3600


def stop(symbol):
    if symbol not in state:
        state[symbol] = {}

    state[symbol]["stopped"] = True