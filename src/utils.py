import datetime
from zoneinfo import ZoneInfo

TZ = ZoneInfo("Europe/Kyiv")

def now_local() -> datetime.datetime:
    return datetime.datetime.now(TZ)