import time

WINDOW_SECONDS = 60
MAX_CALLS = 60

_call_times = []


def check_rate_limit() -> bool:
    now = time.time()
    while _call_times and _call_times[0] < now - WINDOW_SECONDS:
        _call_times.pop(0)
    if len(_call_times) >= MAX_CALLS:
        return False
    _call_times.append(now)
    return True
