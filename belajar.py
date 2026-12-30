"""Learn from the audience: how many people watched each video, and plan the coming days from that.

Runs once a day (belajar.yml, 23:37 WIB). It reads the views, likes and comments of every video the channel
posted (the YouTube token the uploads use already allows this), and writes:

  belajar.json          the numbers per video, and the plan that jadwal.py and the scripts follow:
                        "rencana"      air time of each format for the next two days, and on Sundays ("minggu")
                                       the rotating format that did best (see jadwal.TEMA); before the daily
                                       themes some days had a bonus video of the best format
                        "fakta_topik"  how often mbahwowo.py picks each topic
                        "parodi_laris" the parody titles most people watched, shown to Gemini as a hint
  LAPORAN_PENONTON.md   the same in plain words, for the owner

A video counts once it is 3 days old (its numbers then); a younger video (18 hours or more) counts with an
estimate. 4 times in 5 a format gets the air time that did best so far; the 5th time it tries the time that
was tried least, so the channel keeps learning. A day already planned never changes, so a run and its backup
always agree on the slot.

    python belajar.py            read YouTube, update belajar.json and the report
    python belajar.py --offline  only re-plan from the numbers already in belajar.json (no YouTube)
"""
import argparse
import datetime as dt
import json
import math
import os
import random
import statistics

import jadwal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "belajar.json")
REPORT = os.path.join(HERE, "LAPORAN_PENONTON.md")
WIB = jadwal.WIB
NAMA = {"episode": "Pulau", "fakta": "Mbah Wowo", "parodi": "Parodi", "kenapa": "Kenapa Ya",
        "kokgitu": "Kok Gitu"}
SUMBER = {"episode": "pulau_state.json", "fakta": "fakta_state.json", "parodi": "tetangga_state.json",
          "kenapa": "kenapa_state.json", "kokgitu": "kokgitu_state.json"}
UMUR = 72          # hours: a video's numbers at this age are its score
MUDA = 18          # hours: younger videos are not counted yet
COBA = 0.2         # share of days a format tries a less-tried air time
MIN_VIDEO = 3      # videos a format needs before its air time is planned


def log(*a):
    print(*a, flush=True)


def skor(v):
    """One number for a video: views, with a like worth 10 views and a comment worth 30."""
    return v.get("tonton", 0) + 10 * v.get("suka", 0) + 30 * v.get("komentar", 0)


def load():
    try:
        with open(OUT, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def known_videos():
    """(video id, kind, ref) of every upload the state files remember."""
    out = []
    for kind, name in SUMBER.items():
        try:
            with open(os.path.join(HERE, name), encoding="utf-8") as f:
                hist = json.load(f).get("history") or []
        except (OSError, ValueError):
            continue
        for h in hist:
            if h.get("video_id"):
                out.append((h["video_id"], kind, h.get("set") or h.get("id") or h.get("episode")))
    return out


def slot_of(kind, t):
    """The air time (HH:MM) of this kind that a WIB publish time belongs to, or None."""
    best = None
    for air in jadwal.SLOTS[kind]:
        hh, mm = map(int, air.split(":"))
        a = t.replace(hour=hh, minute=mm, second=0, microsecond=0)
        d = (t - a).total_seconds() / 60
        if abs(d) <= 20:
            return air
        if -270 <= d < 0 and (best is None or d > best[0]):   # uploaded before air time, still scheduled
            best = (d, air)
    return best[1] if best else None


def fetch(data, token):
    from yt_auth import youtube_client
    yt = youtube_client(token, log=log)
    vids = data.setdefault("video", {})
    for vid, kind, ref in known_videos():
        v = vids.setdefault(vid, {"jenis": kind})
        v["jenis"], v["ref"] = kind, ref
    ids = list(vids)
    now = dt.datetime.now(dt.timezone.utc)
    for i in range(0, len(ids), 50):
        r = yt.videos().list(part="snippet,statistics,status", id=",".join(ids[i:i + 50])).execute()
        seen = set()
        for it in r.get("items", []):
            v = vids[it["id"]]
            seen.add(it["id"])
            st, sn = it.get("statistics", {}), it.get("snippet", {})
            v["judul"] = sn.get("title", "")
            v["publik"] = it.get("status", {}).get("privacyStatus") == "public"
            t = dt.datetime.strptime(sn["publishedAt"][:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=dt.timezone.utc)
            v["terbit"] = t.astimezone(WIB).strftime("%Y-%m-%dT%H:%M")
            v["jam"] = slot_of(v["jenis"], t.astimezone(WIB))
            v["umur"] = round((now - t).total_seconds() / 3600, 1)
            v["tonton"] = int(st.get("viewCount", 0))
            v["suka"] = int(st.get("likeCount", 0))
            v["komentar"] = int(st.get("commentCount", 0))
            if v["publik"] and v["umur"] >= UMUR and "nilai" not in v:
                v["nilai"] = skor(v)               # frozen: the score at about 3 days old
        for vid in ids[i:i + 50]:
            if vid not in seen:
                vids[vid]["hilang"] = True          # deleted or made private by the owner
    log("video dibaca:", len(ids))


def nilai(v):
    """log score at 3 days old, or an estimate for a younger video; None when not countable yet."""
    if v.get("hilang") or not v.get("publik"):
        return None
    if "nilai" in v:
        return math.log1p(v["nilai"])
    if v.get("umur", 0) < MUDA:
        return None
    return math.log1p(skor(v) * math.sqrt(UMUR / max(MUDA, v["umur"])))


def stats(data):
    per = {}
    for vid, v in (data.get("video") or {}).items():
        L = nilai(v)
        if L is not None:
            per.setdefault(v["jenis"], []).append((v.get("jam"), L, vid))
    return per


def best_slot(kind, rows, rnd, exclude=None):
    airs = [a for a in jadwal.SLOTS[kind] if a != exclude]
    mean = statistics.fmean(L for _, L, _ in rows)
    n = {a: 0 for a in airs}
    tot = {a: 0.0 for a in airs}
    for air, L, _ in rows:
        if air in n:
            n[air] += 1
            tot[air] += L
    shrunk = {a: (tot[a] + 2 * mean) / (n[a] + 2) for a in airs}
    if rnd.random() < COBA:
        least = min(n.values())
        return rnd.choice([a for a in airs if n[a] == least]), "coba"
    top = max(shrunk.values())
    return rnd.choice([a for a in airs if shrunk[a] >= top - 1e-9]), "terbaik"


def fakta_left():
    try:
        sets = json.load(open(os.path.join(HERE, "data", "fakta.json"), encoding="utf-8"))
        used = set(json.load(open(os.path.join(HERE, "fakta_state.json"), encoding="utf-8")).get("used", []))
        return sum(1 for s in sets if s["id"] not in used)
    except (OSError, ValueError):
        return 0


def plan(data, today):
    per = stats(data)
    ren = data.setdefault("rencana", {})
    alasan = data.setdefault("alasan", {})
    means = {k: statistics.fmean(L for _, L, _ in rows) for k, rows in per.items() if len(rows) >= MIN_VIDEO}
    total = sum(len(r) for r in per.values())
    for k in (1, 2):
        day = today + dt.timedelta(days=k)
        key = day.isoformat()
        if key in ren:
            continue                                # a planned day never changes
        p, why = {}, {}
        themed = key >= jadwal.TEMA_FROM
        if themed and day.weekday() == 6:
            got = [k for k in jadwal.GILIR if k in means]
            if got:                                 # Sunday: the rotating format viewers liked most
                p["minggu"] = max(got, key=means.get)
                why["minggu"] = "format paling ramai minggu ini"
        for kind in jadwal.SLOTS:
            if key < jadwal.START.get(kind, "") or kind not in means:
                continue
            if themed and not (kind in jadwal.HARIAN or kind == (p.get("minggu") or jadwal.tema(day))):
                continue
            rnd = random.Random(f"belajar-{kind}-{key}")
            p[kind], why[kind] = best_slot(kind, per[kind], rnd)
        if means and total >= 8 and not themed:
            overall = statistics.fmean(L for rows in per.values() for _, L, _ in rows)
            top = max(means, key=means.get)
            ok = top in jadwal.BONUS_KINDS and (top != "fakta" or fakta_left() >= 3)
            if ok and means[top] - overall >= math.log(1.3):
                main = p.get(top) or jadwal.SLOTS[top][jadwal.pick(top, day)]
                air, _ = best_slot(top, per[top], random.Random(f"bonus-{key}"), exclude=main)
                p["bonus"] = {"kind": top, "air": air}
                why["bonus"] = "format paling ramai"
        if p:
            ren[key] = p
            alasan[key] = why
    for d in sorted(ren)[:-14]:                     # keep two weeks
        ren.pop(d, None)
        alasan.pop(d, None)

    # Mbah Wowo topics: weight by how the topic did against the format's average
    topik = {}
    try:
        sets = {s["id"]: s.get("topik") for s in json.load(open(os.path.join(HERE, "data", "fakta.json"),
                                                                   encoding="utf-8"))}
    except (OSError, ValueError):
        sets = {}
    vids = data.get("video") or {}
    for _, L, vid in per.get("fakta", []):
        t = sets.get(vids[vid].get("ref"))
        if t:
            topik.setdefault(t, []).append(L)
    if "fakta" in means:
        data["fakta_topik"] = {t: round(min(3.0, max(0.4, math.exp((statistics.fmean(ls) - means["fakta"])
                                                                    * len(ls) / (len(ls) + 2)))), 2)
                               for t, ls in topik.items()}
    laris = sorted(per.get("parodi", []), key=lambda r: -r[1])[:3]
    data["parodi_laris"] = [vids[vid].get("judul", "") for _, _, vid in laris if vids[vid].get("judul")]


def report(data, today):
    vids = data.get("video") or {}
    per = stats(data)
    now = dt.datetime.now(WIB).strftime("%d %b %Y %H:%M WIB")
    L = [f"# Laporan penonton Semesta Sejengkal", "", f"Diperbarui {now}. Dibuat otomatis oleh belajar.py.", "",
         "Angka 3 hari = skor video saat umurnya 3 hari (tonton + 10 per like + 30 per komentar). Video yang "
         "lebih muda pakai perkiraan.", "", "## Per format", "",
         "| Format | Video dihitung | Skor tengah 3 hari | Jam tayang terbaik |", "|---|---|---|---|"]
    for kind in jadwal.SLOTS:
        rows = per.get(kind, [])
        if not rows:
            L.append(f"| {NAMA[kind]} | 0 | - | belum ada data |")
            continue
        med = round(math.expm1(statistics.median(r[1] for r in rows)))
        jam = {}
        for air, x, _ in rows:
            if air:
                jam.setdefault(air, []).append(x)
        best = max(jam, key=lambda a: statistics.fmean(jam[a])) if jam else "-"
        L.append(f"| {NAMA[kind]} | {len(rows)} | {med} | {best} WIB |")
    L += ["", "## 10 video teratas", "", "| Judul | Format | Tonton | Like | Komentar |", "|---|---|---|---|---|"]
    top = sorted((v for v in vids.values() if v.get("publik") and not v.get("hilang")),
                 key=lambda v: -skor(v))[:10]
    for v in top:
        j = v.get("judul", "").replace("|", "/")
        L.append(f"| {j} | {NAMA.get(v['jenis'], v['jenis'])} | {v.get('tonton', 0)} | {v.get('suka', 0)} | "
                 f"{v.get('komentar', 0)} |")
    L += ["", "## Rencana jam tayang", ""]
    for k in range(0, 3):
        day = today + dt.timedelta(days=k)
        p = (data.get("rencana") or {}).get(day.isoformat()) or {}
        why = (data.get("alasan") or {}).get(day.isoformat()) or {}
        parts = []
        for kind in jadwal.SLOTS:
            if not jadwal.tayang(kind, day):
                continue
            air = jadwal.SLOTS[kind][jadwal.pick(kind, day)]
            tag = {"terbaik": "jam terbaik", "coba": "coba jam baru"}.get(why.get(kind), "acak, data belum cukup")
            parts.append(f"{NAMA[kind]} {air} ({tag})")
        b = p.get("bonus")
        if b and not jadwal.tema(day):
            parts.append(f"bonus {NAMA[b['kind']]} {b['air']}")
        HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
        L.append(f"- {HARI[day.weekday()]} {day.strftime('%d %b')}: " + ", ".join(parts))
    if data.get("fakta_topik"):
        L += ["", "## Topik Mbah Wowo", "", "Bobot lebih dari 1 artinya topik itu lebih sering dipilih.", ""]
        for t, w in sorted(data["fakta_topik"].items(), key=lambda x: -x[1]):
            L.append(f"- {t}: {w}")
    with open(REPORT, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true")
    args = ap.parse_args()
    data = load()
    token = os.environ.get("YOUTUBE_TOKEN_JSON_SEMESTA", "").strip()
    if not args.offline:
        if not token:
            log("(info) Secret YOUTUBE_TOKEN_JSON_SEMESTA belum diisi, hanya merencanakan dari data lama.")
        else:
            fetch(data, token)
    today = dt.datetime.now(WIB).date()
    plan(data, today)
    data["diperbarui"] = dt.datetime.now(WIB).strftime("%Y-%m-%dT%H:%M")
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    report(data, today)
    log(open(REPORT, encoding="utf-8").read())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
