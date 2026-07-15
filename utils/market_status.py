from datetime import datetime
from zoneinfo import ZoneInfo


def market_status_detailed():
    now_et = datetime.now(ZoneInfo("America/New_York"))
    now_ist = datetime.now(ZoneInfo("Asia/Kolkata"))

    def market_open(now, open_h, open_m, close_h, close_m):
        if now.weekday() >= 5: return False
        open_min = open_h * 60 + open_m
        close_min = close_h * 60 + close_m
        now_min = now.hour * 60 + now.minute
        return open_min <= now_min < close_min

    us_open = market_open(now_et, 9, 30, 16, 0)
    in_open = market_open(now_ist, 9, 15, 15, 30)
    return (now_et, us_open, now_ist, in_open)
