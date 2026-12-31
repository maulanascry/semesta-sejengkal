"""Pick today's upload slot, so the channel does not post at the same hour every day.

Each kind gets one slot per day, chosen from the date, and never the same slot two days running.
GitHub often starts scheduled runs late at busy hours (95 minutes on 15 Dec 2026), so the workflow
wakes LEAD hours before each slot's air time, renders and uploads the video as private with YouTube's
publishAt set to the air time. YouTube then makes it public at the slot's time, however late GitHub was,
unless the run starts after the air time itself, in which case the video goes public at once.

    python jadwal.py "<cron string of the trigger>"   -> prints episode / fakta / parodi / none
    python jadwal.py --publish "<cron string>"        -> prints the air time (UTC, RFC 3339) of that slot
    python jadwal.py --crons [kind]                   -> prints the cron lines for the workflow (kenapa: kenapa3d.yml, parodi: parodi3d.yml, kokgitu: kokgitu3d_tayang.yml)
    python jadwal.py --at KIND DATE                  -> prints the air time (UTC) of that kind on that WIB date
    python jadwal.py --show [days]                    -> prints the plan for the coming days (WIB)
    python jadwal.py --day "<cron string>"            -> prints the WIB date of the slot this cron wakes for
    python jadwal.py --mark "<cron string>"           -> prints the mark for unggahan.json (kind, or kind+ for a bonus)

Daily themes (from TEMA_FROM): one video a day. Monday, Wednesday and Friday Kok Gitu, Tuesday and Saturday Kenapa Ya,
Thursday Mbah Wowo (fakta), and on Sunday the format that did best with viewers (belajar.json "minggu").
When every finished Kok Gitu story has aired, its days go to Parodi, so no day stays empty. Pulau (episode) is
paused: two seasons fell from 971 to 410 views an episode. The bonus video is off while the themes run.

belajar.py, which reads how many people watched each video, writes a plan to belajar.json: the air time of each
kind for the coming days, and some days one extra (bonus) video of the format that does best. A day with no
plan uses the old pick below.

Formats named in BERHENTI are on hold and never post, so only Kok Gitu stories the owner approved go up.

A second wake-up (RETRY before air time) renders the slot again when the first run failed or never started.
Each script calls tandai() right after a successful upload, which writes the kind and slot day to
unggahan.json; the workflow skips a wake-up whose slot is already marked there, so nothing posts twice.
"""
import datetime as dt
import json
import os
import random
import sys

WIB = dt.timezone(dt.timedelta(hours=7))
LEAD = dt.timedelta(hours=3)
LATE_OK = dt.timedelta(minutes=15)  # a run may also start slightly early
RETRY = dt.timedelta(minutes=95)    # the backup wake-up, when the first run failed or GitHub skipped it
RETRY_FROM = "2026-12-18"           # first day with backup wake-ups (earlier runs did not mark their uploads)
DONE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "unggahan.json")
PLAN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "belajar.json")


def rencana(day):
    """The plan belajar.py wrote for that WIB date: {kind: "HH:MM", "bonus": {"kind": k, "air": "HH:MM"}}."""
    try:
        with open(PLAN, encoding="utf-8") as f:
            return (json.load(f).get("rencana") or {}).get(day.isoformat()) or {}
    except (OSError, ValueError):
        return {}

# WIB air times. Odd minutes keep the wake-up off GitHub's top-of-hour queue.
SLOTS = {
    "episode": ["17:21", "18:07", "18:49", "19:15", "19:43", "20:33"],
    "fakta": ["07:11", "09:27", "11:41", "12:23", "15:09", "16:03"],
    "parodi": ["12:51", "13:37", "20:57", "21:29", "21:53", "22:17"],   # 3D, in parodi3d.yml
    "kenapa": ["10:13", "10:47", "11:19", "14:21", "14:53", "16:37"],   # 3D, in kenapa3d.yml
    "kokgitu": ["17:33", "18:23", "19:11", "20:07", "21:13", "21:41"],  # 3D, in kokgitu3d_tayang.yml
}
# the 3D videos take over an hour on GitHub, so they wake earlier than the others (Parodi: parodi3d.yml)
LEADS = {"kenapa": (dt.timedelta(hours=4), dt.timedelta(hours=2)),
         "parodi": (dt.timedelta(hours=4), dt.timedelta(hours=2)),
         "kokgitu": (dt.timedelta(hours=4), dt.timedelta(hours=2))}


def leads(kind):
    """(first wake-up, backup wake-up) before air time for this kind."""
    return LEADS.get(kind, (LEAD, RETRY))
# days whose slot was promised in advance (kind, WIB date) -> air time
FIXED = {}
# a kind posts nothing before its first day
START = {"fakta": "2026-12-16", "parodi": "2026-12-16", "kenapa": "2026-12-18"}

# formats on hold: they post nothing until each video can be looked at before it airs (the owner's choice, 31 Dec 2026).
# To resume one, take its name out of this tuple.
BERHENTI = ("episode", "fakta", "parodi", "kenapa")

# daily themes: fewer, better videos (approved by the owner on 31 Dec 2026)
TEMA_FROM = "2026-12-19"
HARIAN = ()                              # Pulau used to air every day; put "episode" back to resume it
GILIR = ("kokgitu", "kenapa", "fakta", "parodi")    # one of these a day
TEMA = {0: "kokgitu", 1: "kenapa", 2: "kokgitu", 3: "fakta", 4: "kokgitu", 5: "kenapa"}   # Monday = 0; Sunday: best


def _json(nama, kosong):
    try:
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), nama), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return kosong


def stok_kokgitu():
    """Finished Kok Gitu stories ("siap" in data/kokgitu.json) that have not aired yet."""
    used = set(_json("kokgitu_state.json", {}).get("used", []))
    return sum(1 for c in _json(os.path.join("data", "kokgitu.json"), []) if c.get("siap") and c["id"] not in used)


def tema(day):
    """The rotating format of that WIB date, or None before the themes start (then every format posts)."""
    if day.isoformat() < TEMA_FROM:
        return None
    t = TEMA.get(day.weekday()) or rencana(day).get("minggu")
    if t not in GILIR:
        t = "fakta"
    if t == "kokgitu" and not stok_kokgitu() and not done("kokgitu", day.isoformat()):
        t = "parodi"                            # no new story ready (a day already posted keeps its theme)
    return t


def tayang(kind, day):
    """True when this kind posts on that WIB date."""
    if kind in BERHENTI or day.isoformat() < START.get(kind, ""):
        return False
    t = tema(day)
    return t is None or kind in HARIAN or kind == t


def cron_of(air, lead=LEAD):
    """Cron (UTC) that wakes the workflow `lead` before a WIB air time."""
    hh, mm = map(int, air.split(":"))
    t = dt.datetime(2000, 1, 2, hh, mm, tzinfo=WIB) - lead
    t = t.astimezone(dt.timezone.utc)
    return f"{t.minute} {t.hour} * * *"


def _raw(kind, day):
    return random.Random(f"{kind}-{day.isoformat()}").randrange(len(SLOTS[kind]))


def pick(kind, day):
    fixed = FIXED.get((kind, day.isoformat()))
    if fixed:
        return SLOTS[kind].index(fixed)
    planned = rencana(day).get(kind)
    if planned in SLOTS[kind]:
        return SLOTS[kind].index(planned)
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
            first, backup = leads(kind)
            for lead in (first, backup):
                if cron_of(air, lead) != cron:
                    continue
                # the slot's day is the latest one whose wake-up time has come; runs are late, not early
                day = now.date()
                if now < _air_dt(day, air) - lead - LATE_OK:
                    day -= dt.timedelta(days=1)
                if lead == backup and day.isoformat() < RETRY_FROM:
                    return None
                return kind, i, day, _air_dt(day, air)
    return None


BONUS_KINDS = ("fakta", "parodi")    # formats that may get a second video a day


def _bonus(kind, i, day):
    if tema(day):
        return False                      # no bonus video while the daily themes run
    b = rencana(day).get("bonus") or {}
    return (kind in BONUS_KINDS and b.get("kind") == kind and b.get("air") in SLOTS[kind]
            and SLOTS[kind].index(b["air"]) == i and i != pick(kind, day))


def kind_for(cron, now=None):
    s = _slot(cron, now)
    if not s:
        return "none"
    kind, i, day, _ = s
    if not tayang(kind, day):
        return "none"
    return kind if i == pick(kind, day) or _bonus(kind, i, day) else "none"


def mark_for(cron, now=None):
    """What unggahan.json records for this slot: the kind, or kind+ for the day's bonus video."""
    s = _slot(cron, now)
    if not s:
        return ""
    kind, i, day, _ = s
    return kind + "+" if _bonus(kind, i, day) else kind


def publish_at(cron, now=None):
    s = _slot(cron, now)
    return s[3].astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ") if s else ""


def slot_day(cron, now=None):
    s = _slot(cron, now)
    return s[2].isoformat() if s else ""


def done(kind, day):
    """True when this kind's video for that WIB day is already uploaded."""
    try:
        with open(DONE, encoding="utf-8") as f:
            return json.load(f).get(kind) == day
    except (OSError, ValueError):
        return False


def tandai(kind):
    """Mark today's slot of this kind as uploaded (SLOT_DAY comes from the workflow; else today in WIB)."""
    day = os.environ.get("SLOT_DAY") or dt.datetime.now(WIB).date().isoformat()
    kind = os.environ.get("SLOT_MARK") or kind
    try:
        with open(DONE, encoding="utf-8") as f:
            marks = json.load(f)
    except (OSError, ValueError):
        marks = {}
    marks[kind] = day
    with open(DONE, "w", encoding="utf-8") as f:
        json.dump(marks, f, indent=1)
    print("tercatat sudah diunggah:", kind, day, flush=True)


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
            b = rencana(d).get("bonus") or {}
            print(d.isoformat(), d.strftime("%a"), " ".join(f"{kind} {SLOTS[kind][pick(kind, d)]}" for kind in SLOTS
                                                            if tayang(kind, d)),
                  f"bonus {b['kind']} {b['air']}" if b.get("kind") and not tema(d) else "")
    elif sys.argv[1:2] == ["--crons"]:
        only = sys.argv[2:3]
        for b, note in ((0, ""), (1, ", cadangan")):
            for kind, airs in SLOTS.items():
                if only and kind not in only or not only and kind in LEADS:
                    continue
                for air in airs:
                    print(f"    - cron: '{cron_of(air, leads(kind)[b])}'   # {kind} {air} WIB{note}")
    elif sys.argv[1:2] == ["--at"]:          # --at KIND 2027-01-01 -> air time (UTC) of that day's slot; empty when past
        d = dt.date.fromisoformat(sys.argv[3])
        at = _air_dt(d, SLOTS[sys.argv[2]][pick(sys.argv[2], d)])
        if at > dt.datetime.now(dt.timezone.utc):
            print(at.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
    elif sys.argv[1:2] == ["--mark"]:
        print(mark_for(sys.argv[2].strip()))
    elif sys.argv[1:2] == ["--day"]:
        print(slot_day(sys.argv[2].strip()))
    elif sys.argv[1:2] == ["--done"]:
        print("1" if done(sys.argv[2], sys.argv[3]) else "0")
    elif sys.argv[1:2] == ["--publish"]:
        print(publish_at(sys.argv[2].strip()))
    else:
        print(kind_for(sys.argv[1].strip()))
