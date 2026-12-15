"""Pick today's upload slot, so the channel does not post at the same hour every day.

Each kind gets one slot per day, chosen from the date, and never the same slot two days running.
GitHub often starts scheduled runs late at busy hours (95 minutes on 15 Dec 2026), so the workflow
wakes LEAD hours before each slot's air time, renders and uploads the video as private with YouTube's
publishAt set to the air time. YouTube then makes it public at the slot's time, however late GitHub was,
unless the run starts after the air time itself, in which case the video goes public at once.

    python jadwal.py "<cron string of the trigger>"   -> prints episode / fakta / parodi / none
    python jadwal.py --publish "<cron string>"        -> prints the air time (UTC, RFC 3339) of that slot
    python jadwal.py --crons                          -> prints the cron lines for the workflow
    python jadwal.py --show [days]                    -> prints the plan for the coming days (WIB)
"""
import datetime as dt
import os
import random
import sys

WIB = dt.timezone(dt.timedelta(hours=7))
LEAD = dt.timedelta(hours=3)
LATE_OK = dt.timedelta(minutes=15)  # a run may also start slightly early

# WIB air times. Odd minutes keep the wake-up off GitHub's top-of-hour queue.
SLOTS = {
    "episode": ["17:21", "18:07", "18:49", "19:15", "19:43", "20:33"],
    "fakta": ["07:11", "09:27", "11:41", "12:23", "15:09", "16:03"],
    "parodi": ["12:51", "13:37", "20:57", "21:29", "21:53", "22:17"],
}
# days whose slot was promised in advance (kind, WIB date) -> air time
FIXED = {}
# a kind posts nothing before its first day
START = {"fakta": "2026-12-16", "parodi": "2026-12-16"}


def cron_of(air):
    """Cron (UTC) that wakes the workflow LEAD before a WIB air time."""
    hh, mm = map(int, air.split(":"))
    t = dt.datetime(2000, 1, 2, hh, mm, tzinfo=WIB) - LEAD
    t = t.astimezone(dt.timezone.utc)
    return f"{t.minute} {t.hour} * * *"


def _raw(kind, day):
    return random.Random(f"{kind}-{day.isoformat()}").randrange(len(SLOTS[kind]))


def pick(kind, day):
    fixed = FIXED.get((kind, day.isoformat()))
    if fixed:
        return SLOTS[kind].index(fixed)
    n, i = len(SLOTS[kind]), _raw(kind, day)
    prev = _raw(kind, day - dt.timedelta(days=1))
    if i == prev:
        i = (i + 1 + random.Random(f"{kind}-{day}-b").randrange(n - 1)) % n
    return i


def _air_dt(day, air):
    hh, mm = map(int, air.split(":"))
    return dt.datetime(day.year, day.month, day.day, hh, mm, tzinfo=WIB)


def _slot(cron, now=None):
    """(kind, index, day, air datetime) of the slot this cron wakes for, or None."""
    now = (now or dt.datetime.now(dt.timezone.utc)).astimezone(WIB)
    for kind, airs in SLOTS.items():
        for i, air in enumerate(airs):
            if cron_of(air) != cron:
                continue
            # the slot's day is the latest one whose wake-up time has come; runs are late, not early
            day = now.date()
            if now < _air_dt(day, air) - LEAD - LATE_OK:
                day -= dt.timedelta(days=1)
            return kind, i, day, _air_dt(day, air)
    return None


def kind_for(cron, now=None):
    s = _slot(cron, now)
    if not s:
        return "none"
    kind, i, day, _ = s
    if day.isoformat() < START.get(kind, ""):
        return "none"
    return kind if i == pick(kind, day) else "none"


def publish_at(cron, now=None):
    s = _slot(cron, now)
    return s[3].astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ") if s else ""


def status(privacy):
    """YouTube status for an upload: private until PUBLISH_AT when that is still ahead, else `privacy`."""
    st = {"privacyStatus": privacy, "selfDeclaredMadeForKids": False}
    when = os.environ.get("PUBLISH_AT", "").strip()
    if when and privacy == "public":
        t = dt.datetime.strptime(when, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
        if t > dt.datetime.now(dt.timezone.utc) + dt.timedelta(minutes=2):
            st.update(privacyStatus="private", publishAt=when)
            print("Tayang otomatis pada", t.astimezone(WIB).strftime("%d %b %H:%M WIB"))
    return st


if __name__ == "__main__":
    if sys.argv[1:2] == ["--show"]:
        today = dt.datetime.now(WIB).date()
        for k in range(int(sys.argv[2]) if len(sys.argv) > 2 else 7):
            d = today + dt.timedelta(days=k)
            print(d.isoformat(), " ".join(f"{kind} {SLOTS[kind][pick(kind, d)]}" for kind in SLOTS
                                          if d.isoformat() >= START.get(kind, "")))
    elif sys.argv[1:2] == ["--crons"]:
        for kind, airs in SLOTS.items():
            for air in airs:
                print(f"    - cron: '{cron_of(air)}'   # {kind} {air} WIB")
    elif sys.argv[1:2] == ["--publish"]:
        print(publish_at(sys.argv[2].strip()))
    else:
        print(kind_for(sys.argv[1].strip()))
