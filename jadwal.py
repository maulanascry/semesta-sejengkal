"""Pick today's upload slot, so the channel does not post at the same hour every day.

The workflow wakes at every slot below. This script answers which kind of video (if any) belongs to the slot
that woke it: each kind gets one slot per day, chosen from the date, and never the same slot two days running.

    python jadwal.py "<cron string of the trigger>"   -> prints episode / fakta / parodi / none
    python jadwal.py --show [days]                    -> prints the plan for the coming days (WIB)
"""
import datetime as dt
import random
import sys

WIB = dt.timezone(dt.timedelta(hours=7))

# cron (UTC) -> WIB time shown in the plan. Odd minutes avoid GitHub's top-of-hour queue.
SLOTS = {
    "episode": [("21 10 * * *", "17:21"), ("7 11 * * *", "18:07"), ("49 11 * * *", "18:49"),
                ("15 12 * * *", "19:15"), ("43 12 * * *", "19:43"), ("33 13 * * *", "20:33")],
    "fakta": [("11 0 * * *", "07:11"), ("27 2 * * *", "09:27"), ("41 4 * * *", "11:41"),
              ("23 5 * * *", "12:23"), ("9 8 * * *", "15:09"), ("3 9 * * *", "16:03")],
    "parodi": [("51 5 * * *", "12:51"), ("37 6 * * *", "13:37"), ("57 13 * * *", "20:57"),
               ("29 14 * * *", "21:29"), ("53 14 * * *", "21:53"), ("17 15 * * *", "22:17")],
}
# days whose slot was promised in advance
FIXED = {("episode", "2026-12-15"): "15 12 * * *"}
# a kind posts nothing before its first day
START = {"fakta": "2026-12-16", "parodi": "2026-12-16"}


def _raw(kind, day):
    return random.Random(f"{kind}-{day.isoformat()}").randrange(len(SLOTS[kind]))


def pick(kind, day):
    fixed = FIXED.get((kind, day.isoformat()))
    if fixed:
        return [c for c, _ in SLOTS[kind]].index(fixed)
    n, i = len(SLOTS[kind]), _raw(kind, day)
    prev = _raw(kind, day - dt.timedelta(days=1))
    if i == prev:
        i = (i + 1 + random.Random(f"{kind}-{day}-b").randrange(n - 1)) % n
    return i


def kind_for(cron, now=None):
    now = now or dt.datetime.now(dt.timezone.utc)
    for kind, slots in SLOTS.items():
        crons = [c for c, _ in slots]
        if cron in crons:
            # GitHub often starts scheduled runs late (sometimes hours); a run that lands after
            # midnight WIB still belongs to the day its slot was on.
            local = now.astimezone(WIB)
            day = local.date()
            hh, mm = map(int, dict(slots)[cron].split(":"))
            if local < dt.datetime(day.year, day.month, day.day, hh, mm, tzinfo=WIB) - dt.timedelta(minutes=15):
                day -= dt.timedelta(days=1)
            if day.isoformat() < START.get(kind, ""):
                return "none"
            return kind if crons.index(cron) == pick(kind, day) else "none"
    return "none"


if __name__ == "__main__":
    if sys.argv[1:2] == ["--show"]:
        today = dt.datetime.now(WIB).date()
        for k in range(int(sys.argv[2]) if len(sys.argv) > 2 else 7):
            d = today + dt.timedelta(days=k)
            print(d.isoformat(), " ".join(f"{kind} {SLOTS[kind][pick(kind, d)][1]}" for kind in SLOTS))
    else:
        print(kind_for(sys.argv[1].strip()))
