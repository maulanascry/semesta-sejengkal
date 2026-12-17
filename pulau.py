"""Semesta Sejengkal: one episode = run the island simulation, tell what happened, render a Short.

  python pulau.py --new-season --no-upload --silent     # sample episode without voice or upload
  python pulau.py                                       # next episode; viewers' top comment picks the event

The narration only retells the simulation log. Gemini (optional, GEMINI_API_KEY) may polish the
wording but is told not to add events; without a key the built-in Indonesian templates are used.
"""
import argparse
import json
import os
import random
import sys

import pulau_sim as ps
import jadwal
import pembuka
import promosi
import pulau_render as pr

HERE = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(HERE, "pulau_state.json")
WORK = os.path.join(HERE, "pulau_work")

PRIORITY = ["guard", "first_trade", "canal_start", "leader", "theft_caught", "canal_protest", "death",
            "canal_done", "crisis", "chased", "event", "tension", "rain"]
FILLER = {"rain", "tension", "chased"}   # only used when nothing better happened
VOTE = {"banjir": ("🌊", "Banjir besar"), "kemarau": ("☀️", "Kemarau panjang"), "pendatang": ("⛵", "Pendatang baru"),
        "badai": ("⛈️", "Badai di laut"), "panen_raya": ("🌾", "Panen raya")}


def log(*a):
    print(*a, flush=True)


def _n(st, i):
    return ps.name_of(st, i) if i is not None else "Seseorang"


def beat_text(st, e):
    w = e.get("who") or []
    a = _n(st, w[0]) if w else "Seseorang"
    b = _n(st, w[1]) if len(w) > 1 else ""
    k = ps.KAMPUNG.get(e.get("k") or "", {}).get("label", "")
    d = e["day"]
    T = {
        "guard": (f"Hari ke-{d}. Orang Pantai mulai gerah airnya diambil terus. {a} berdiri menjaga mata air.",
                  "Mata air dijaga!", "✋"),
        "chased": ("Orang Sawah yang datang diusir pulang, embernya kosong.", "Diusir!", "💢"),
        "first_trade": (f"Hari ke-{d}. {a} dari Sawah dan {b} dari Pantai melakukan barter pertama. Beras ditukar air.",
                        "Barter pertama", "🤝"),
        "leader": (f"Hari ke-{d}. Semua orang mulai mendengarkan {a}. {k} sekarang punya pemimpin.",
                   f"{a} jadi pemimpin", "👑"),
        "canal_start": (f"{a}, pemimpin Kampung Sawah, punya ide nekat: menggali saluran dari mata air ke sawah.",
                        "Gali saluran!", "⛏️"),
        "theft_caught": (f"Hari ke-{d}. {a} ketahuan mencuri air milik {b}.", "Ketahuan mencuri!", "🤫"),
        "canal_protest": ("Orang Pantai protes. Kalau saluran itu jadi, mata air mereka bakal terbagi.",
                          "Pantai protes", "💢"),
        "death": (f"Hari ke-{d}. {a} tidak kuat lagi. Seluruh kampung berduka.", "Kehilangan pertama", "🕯️"),
        "canal_done": (f"Hari ke-{d}. Saluran selesai, air mengalir sampai ke sawah!", "Air mengalir!", "💧"),
        "crisis": (f"Hari ke-{d}. {a} mulai jatuh sakit karena kurang air.", "Mulai sakit", "🤒"),
        "event": (f"Hari ke-{d}. {e.get('text', '')}.", e.get("text", ""), "⚡"),
        "tension": (f"Hari ke-{d}. Hubungan dua kampung mulai panas.", "Mulai panas", "😤"),
        "rain": (f"Hari ke-{d}. Hujan pertama turun. Sawah bisa minum sebentar.", "Hujan!", "🌧️"),
    }
    return T.get(e["type"], (f"Hari ke-{d}.", "", None))


def pick_beats(st, record, n=4):
    firsts = {}
    for e in record["log"]:
        if e["type"] in PRIORITY and e["type"] not in firsts:
            firsts[e["type"]] = e
    main = [e for e in firsts.values() if e["type"] not in FILLER]
    if len(main) < 3:
        main = list(firsts.values())
    # one beat per day; a same-day "chased" rides along with the beat it belongs to
    beats = {}
    for e in sorted(main, key=lambda e: e["day"]):
        beats.setdefault(e["day"], []).append(e)
    ch = firsts.get("chased")
    if ch and ch not in main and ch["day"] in beats:
        beats[ch["day"]].append(ch)
    groups = [sorted(g, key=lambda e: PRIORITY.index(e["type"])) for g in beats.values()]
    groups.sort(key=lambda g: PRIORITY.index(g[0]["type"]))
    return sorted(groups[:n], key=lambda g: g[0]["day"])


def build_scenes(st, record, vote_keys):
    ep = record["episode"]
    d0 = record["days"][0]["day"]
    d1 = record["days"][-1]["day"]
    label = f"Semesta Sejengkal · Episode {ep}"
    pop = sum(1 for a in st["agents"] if a["alive"])
    scenes = []
    if ep == 1:
        scenes.append({"type": "hook", "cam": "wide", "days": (d0, d0), "label": label,
                       "title": f"{len(st['agents'])} orang, 1 pulau", "pill": "Siapa yang bertahan?",
                       "narration": f"{len(st['agents'])} orang, dua kampung, satu pulau kecil. Tanpa naskah, "
                                    "semua yang terjadi murni simulasi.", "push": True})
        scenes.append({"type": "station", "cam": "sawah", "days": (d0, d0), "label": label, "title": "Kampung Sawah",
                       "pill": "Subur, tapi tanpa air", "zoom": 1.0,
                       "narration": "Kampung Sawah punya padi melimpah, tapi tidak punya sumber air."})
        scenes.append({"type": "station", "cam": "pantai", "days": (d0, d0 + 1), "label": label,
                       "title": "Kampung Pantai", "pill": "Tandus, tapi punya air", "zoom": 1.0,
                       "narration": "Kampung Pantai tanahnya tandus, tapi punya mata air dan laut penuh ikan."})
    else:
        scenes.append({"type": "hook", "cam": "wide", "days": (d0, d0), "label": label, "title": f"Hari ke-{d0}",
                       "pill": "Lanjutan", "push": True,
                       "narration": f"Semesta Sejengkal, hari ke-{d0}. Masih ada {pop} orang di pulau ini."})
    prev = d0 + 1
    for group in pick_beats(st, record):
        e = group[0]
        text, pill, icon = beat_text(st, e)
        types = [x["type"] for x in group]
        if "leader" in types and "canal_start" in types:
            lead = group[types.index("leader")]
            text = (beat_text(st, lead)[0] + " Lalu " + _n(st, (e.get("who") or [None])[0]) +
                    " punya ide nekat: menggali saluran dari mata air ke sawah.")
            group = [x for x in group if x["type"] not in ("leader", "canal_start")]
            group.insert(0, e)
        for x in group[1:]:
            extra = beat_text(st, x)[0]
            text += " " + (extra.split(". ", 1)[1] if extra.startswith("Hari ke-") else extra)
        who = [w for x in group for w in (x.get("who") or []) if w is not None]
        at = e.get("at") or ps.MARKET
        scenes.append({"type": "station", "cam": "at", "at": tuple(at), "zoom": 1.05, "days": (min(prev, e["day"]), e["day"]),
                       "label": label, "title": f"Hari ke-{e['day']}", "pill": pill, "icon": icon, "who": who,
                       "narration": text, "event": e["type"]})
        prev = e["day"]
    snap = record["days"][-1]["snap"]
    if snap.get("canal") is not None and snap["canal"] < 1:
        end = (f"Hari ke-{d1}. Saluran baru {max(1, round(snap['canal'] * 100))} persen. Kalau selesai, mata air "
               "Pantai terbagi dua. Mereka akan berbagi, atau berebut?")
    elif snap["tension"] > 20:
        end = f"Hari ke-{d1}. Dua kampung makin panas. Barter jalan terus, tapi sampai kapan?"
    else:
        end = f"Hari ke-{d1}. Pulau ini masih tenang. Terlalu tenang."
    end += " Kejadian berikutnya, kalian yang pilih di komentar!"
    scenes.append({"type": "reveal", "cam": "mid", "days": (d1, d1), "label": label, "title": f"Hari ke-{d1}",
                   "pill": "Kalian yang tentukan", "narration": end, "vote": [VOTE[k] for k in vote_keys]})
    return scenes


# ----------------------------------------------------------------------------- story: one hero, rising conflict
def _first_of(log, typ, cond=lambda e: True, after=0):
    return next((e for e in log if e["type"] == typ and e["day"] >= after and cond(e)), None)


def pick_hero(st, record):
    """The Sawah villager the season follows: chased early, and ideally fought back."""
    if st.get("hero") is not None and st["agents"][st["hero"]]["alive"]:
        return st["hero"]
    log = record["log"]
    first_chase = {}
    for e in log:
        if e["type"] == "chased" and e["who"][0] not in first_chase:
            first_chase[e["who"][0]] = e["day"]
    fought = {e["who"][0]: e["day"] for e in log if e["type"] == "fight"}
    lead = st["leader"]["sawah"]
    cands = [a for a in st["agents"] if a["k"] == "sawah" and a["alive"] and a["id"] != lead]
    if not cands:
        return None
    def score(a):
        s = 0
        if a["id"] in first_chase:
            s += 40 - first_chase[a["id"]]
        if a["id"] in fought:
            s += 30
        return s + a["fetches"] + a["thefts"] * 3
    hero = max(cands, key=score)["id"]
    st["hero"] = hero
    return hero


def first_trip(record, hero):
    for d in record["days"]:
        act = d["acts"].get(str(hero))
        if act and act[0] in ("jalan_jauh", "diusir"):
            return d["day"]
    return None


_ANGKA = ["nol", "satu", "dua", "tiga", "empat", "lima", "enam", "tujuh", "delapan", "sembilan", "sepuluh"]


def _kata(n):
    return _ANGKA[n] if 0 <= n < len(_ANGKA) else str(n)


def _when(gap):
    """How long since the previous beat, said the way people talk."""
    if gap <= 0:
        return "Di hari yang sama,"
    if gap == 1:
        return "Besoknya,"
    if gap <= 3:
        return f"{_kata(gap).capitalize()} hari kemudian,"
    if gap <= 5:
        return "Beberapa hari kemudian,"
    if gap <= 10:
        return "Seminggu kemudian,"
    return "Dua minggu kemudian,"


def _porsi(x):
    p = x * 100
    if p < 15:
        return "jalan sedikit"
    for v, w in ((25, "seperempat jalan"), (33, "sepertiga jalan"), (50, "setengah jalan"), (75, "tiga perempat jalan")):
        if abs(p - v) <= 5:
            return w
    return f"{round(p)} persen"


SEASON_LEN = 6        # episodes per season; then a new island with new people

EVENT_SCENE = {
    "banjir": ("sawah", True, "🌊", "Hujan turun berhari-hari. Sawah kerendam, padinya banyak yang rusak. Tapi lucunya, "
                                   "Kampung Sawah akhirnya punya air sendiri."),
    "kemarau": ("spring", False, "☀️", "Hujan nggak turun-turun. Mata airnya menyusut, tinggal setengah. Sekarang Pantai "
                                      "juga mulai ngirit."),
    "pendatang": ("pantai", False, "⛵", "Lima orang asing terdampar di pantai. Kampung Pantai nampung mereka. Tambah lima "
                                       "mulut, airnya tetap segitu."),
    "badai": ("pantai", True, "⛈️", "Badai datang dari laut. Perahu nggak bisa keluar, ikan makin susah. Sekarang Pantai "
                                   "yang butuh beras Sawah."),
    "panen_raya": ("sawah", False, "🌾", "Panen raya! Beras Sawah numpuk dua kali lipat. Masalahnya, beras sebanyak ini "
                                        "nggak bisa diminum."),
}


def season_label(st, ep):
    n = st.get("season_no", 1)
    return f"Semesta Sejengkal · Musim {n} · Episode {ep}" if n > 1 else f"Semesta Sejengkal · Episode {ep}"


def _canal_mid(st):
    path = st.get("canal_path") or [ps.SPRING]
    return path[len(path) // 2]


def build_sequel(st, record, vote_keys, event=None, voted=False):
    """Episode 2 onward: what the viewers picked, then the strongest moments of the month."""
    log = record["log"]
    ep = record["episode"]
    d0, d1 = record["days"][0]["day"], record["days"][-1]["day"]
    label = season_label(st, ep)
    N = _n
    hero = pick_hero(st, record)
    H = N(st, hero) if hero is not None else None
    main = {i for i in (hero, st.get("guard_id"), st["leader"]["sawah"], st["leader"]["pantai"]) if i is not None}
    met = set(main)

    def who(i):
        """A name, with the kampung the first time a new face appears."""
        if i is None:
            return "Seseorang"
        nm = N(st, i)
        if i in met:
            return nm
        met.add(i)
        return f"{nm} dari {ps.KAMPUNG[st['agents'][i]['k']]['label']}"

    scenes = []
    if event:
        lab = VOTE[event][1]
        hook = (f"Episode lalu kalian pilih {lab.lower()}. Dan beneran kami jalankan di pulau ini." if voted else
                f"Episode lalu belum ada yang milih, jadi pulaunya kami biarin jalan sendiri. Yang keluar: {lab.lower()}.")
        title, pill = f"Kalian pilih: {lab}" if voted else lab, f"Episode {ep}"
    else:
        hook = f"Balik lagi ke Semesta Sejengkal. Di pulau ini sekarang udah hari ke-{d0}, dan ceritanya belum selesai."
        title, pill = f"Hari ke-{d0}", "Lanjutan"
    scenes.append({"type": "hook", "cam": "wide", "days": (d0, d0), "label": label, "title": title, "pill": pill,
                   "push": True, "narration": hook})
    if event in EVENT_SCENE:
        place, wet, icon, text = EVENT_SCENE[event]
        at = ps.SPRING if place == "spring" else ps.KAMPUNG[place]["home"]
        scenes.append({"type": "station", "cam": "at", "at": tuple(at), "zoom": 0.95 if place != "spring" else 1.05,
                       "days": (d0, min(d1, d0 + 3)), "label": label, "title": f"Hari ke-{d0}",
                       "pill": VOTE[event][1], "narration": text, "rain": wet, "icon": icon})

    def beat(e, title, pill, text, icon, **kw):
        at = kw.pop("at", None) or e.get("at") or ps.SPRING
        sc = {"type": kw.pop("type", "station"), "cam": "at", "at": tuple(round(v) for v in at), "zoom": kw.pop("zoom", 1.15),
              "label": label, "title": f"Hari ke-{e['day']}", "pill": pill, "narration": text, "who": e.get("who") or [],
              "icon": icon, "_day": e["day"], "_score": e.get("score", 5)}
        sc.update(kw)
        return sc

    cands = []
    used = set()
    seen = {}

    def used_n(key):
        n = seen.get(key, 0)
        seen[key] = n + 1
        return n
    G = N(st, st.get("guard_id")) if st.get("guard_id") is not None else None
    for e in log:
        t, w = e["type"], e.get("who") or []
        if t == "fight" and len(w) == 2 and used_n("fight") < 2:
            a, b = w
            at_canal = tuple(e.get("at") or ps.SPRING) != tuple(ps.SPRING)
            if at_canal:
                txt = f"{who(b)} nggak terima salurannya dibuka lagi. {who(a)} juga nggak mau mundur. Mereka ribut di pinggir saluran."
            elif a == hero:
                txt = f"{H} diusir lagi, dan kali ini dia nggak diam. Dia ribut sama {N(st, b)} di depan mata air."
            else:
                txt = f"{who(a)} udah capek diusir terus. Dia ribut sama {who(b)}, tepat di depan mata air."
            cands.append(beat(e, None, f"{N(st, a)} melawan!", txt, "💢", type="compare", zoom=1.3,
                              at=e.get("at") or ps.SPRING))
        elif t == "leader" and w:
            k = ps.KAMPUNG[e["k"]]["label"]
            cands.append(beat(e, None, "Pemimpin baru", f"Di {k}, warga mulai dengerin {N(st, w[0])}. Sekarang dia "
                              "yang mimpin.", "👑", zoom=1.05))
        elif t == "leader_dead" and w:
            k = ps.KAMPUNG[e["k"]]["label"]
            cands.append(beat(e, None, "Kehilangan pemimpin", f"{N(st, w[0])}, pemimpin {k}, udah nggak ada. "
                              "Kampungnya kehilangan pegangan.", "🕯️"))
        elif t == "theft_caught" and len(w) == 2 and e.get("what") == "beras" and "rice" not in used:
            used.add("rice")
            cands.append(beat(e, None, "Gantian mencuri!", f"Sekarang kebalikannya. Laut lagi nggak ada ikan, dan "
                              f"{who(w[0])} kelaparan. Dia nyolong beras punya {who(w[1])}... dan ketahuan.", "🍚",
                              zoom=1.2))
        elif t == "canal_blocked" and w and used_n("block") < 1:
            cands.append(beat(e, None, "Saluran ditutup!", f"Orang Pantai lihat mata air mereka makin surut. Malam-malam "
                              f"{who(w[0])} nutup saluran itu pakai batu dan tanah. Air ke Sawah berhenti.", "🪨",
                              zoom=1.05, at=_canal_mid(st)))
        elif t == "canal_opened" and w and used_n("open") < 1:
            cands.append(beat(e, None, "Dibongkar lagi", f"Sawah nggak tinggal diam. {who(w[0])} ngajak warga bongkar "
                              "tumpukan batunya. Airnya ngalir lagi.", "⛏️", zoom=1.05))
        elif t == "secret_help" and len(w) == 2 and used_n("help") < 1:
            cands.append(beat(e, None, "Diam-diam nolong", f"Tapi ada yang beda. {who(w[0])} lihat {who(w[1])} pulang "
                              "dengan ember kosong. Diam-diam dia kasih air dari embernya sendiri.", "🤝", zoom=1.25,
                              at=ps.SPRING))
        elif t == "friends" and len(w) == 2 and used_n("friends") < 1:
            cands.append(beat(e, None, "Beda kampung, berteman", f"Yang nggak disangka: {N(st, w[0])} dari {ps.KAMPUNG[st['agents'][w[0]]['k']]['label']} "
                              f"dan {N(st, w[1])} dari {ps.KAMPUNG[st['agents'][w[1]]['k']]['label']} "
                              "sekarang sahabatan. Padahal kampung mereka lagi musuhan.", "🫂", zoom=1.2,
                              at=ps.MARKET))
        elif t == "theft_caught" and len(w) == 2 and "theft" not in used:
            used.add("theft")
            cands.append(beat(e, None, "Ketahuan mencuri!", f"{who(w[0])} udah haus banget. Diam-diam dia ambil air "
                              f"punya {who(w[1])}... dan ketahuan.", "🤫", zoom=1.2))
        elif t == "canal_protest":
            cands.append(beat(e, None, "Pantai protes", "Orang Pantai mulai sadar. Kalau saluran itu jadi, mata air "
                              "mereka harus dibagi.", "💢", zoom=1.0, at=ps.SPRING))
        elif t == "canal_done":
            cands.append(beat(e, None, "Saluran tembus!", "Akhirnya! Salurannya tembus. Air pertama mengalir sampai "
                              "ke Kampung Sawah.", "💧", zoom=0.95, at=ps.KAMPUNG["sawah"]["home"]))
        elif t == "canal_start" and w:
            cands.append(beat(e, None, "Gali saluran!", f"{who(w[0])} nggak terima. Katanya, kalau nggak boleh ambil, "
                              "ya kita alirkan sendiri. Warga Sawah mulai gali saluran ke mata air.", "⛏️", zoom=1.0,
                              at=ps.KAMPUNG["sawah"]["home"]))
        elif t == "guard" and w:
            cands.append(beat(e, None, "Mata air dijaga!", f"Orang Pantai mulai kesel, airnya diambilin terus. "
                              f"Akhirnya {N(st, w[0])} turun tangan jagain mata air.", "✋", zoom=1.2, at=ps.SPRING))
        elif t == "death" and w and used_n("death") < 1:
            more = sum(1 for x in log if x["type"] == "death") - 1
            txt = f"{who(w[0])} udah nggak kuat lagi. Seluruh pulau berduka."
            if more == 1:
                txt += " Dan dia bukan satu-satunya. Satu orang lagi menyusul."
            elif more > 1:
                txt += f" Dan dia bukan satu-satunya. Bulan ini {_kata(more)} orang lagi ikut pergi."
            cands.append(beat(e, None, "Kehilangan", txt, "🕯️", zoom=1.1))
        elif t == "crisis" and w and used_n("crisis") < 1:
            k = ps.KAMPUNG[e["k"]]["label"]
            cands.append(beat(e, None, "Mulai sakit", f"Di {k}, {N(st, w[0])} mulai jatuh sakit. Kurang air, kurang "
                              "makan.", "🤒", zoom=1.1))
        elif t == "birth" and len(w) == 3 and used_n("birth") < 1:
            m, f, b = (st["agents"][x] for x in w)
            kind = "perempuan" if b.get("g") == "p" else "laki-laki"
            more = sum(1 for x in log if x["type"] == "birth") - 1
            txt = (f"Kabar bahagia dari {ps.KAMPUNG[m['k']]['label']}! {m['name']} dan {f['name']} punya bayi {kind}, "
                   f"namanya {b['name']}.")
            txt += (f" Bulan ini {_kata(more)} bayi lain juga lahir. Pulau ini makin ramai." if more >= 1 else
                    " Warga pulau sekarang bertambah satu.")
            cands.append(beat(e, None, "Bayi lahir!", txt, "👶", zoom=1.25, who=[m["id"], f["id"]]))
        elif t == "pregnant" and len(w) == 2 and e.get("score", 0) >= 7 and used_n("pregnant") < 1:
            cands.append(beat(e, None, "Kabar baik", f"Di tengah semua ini, ada kabar baik. {N(st, w[0])}, istrinya "
                              f"{N(st, w[1])}, lagi hamil.", "🤰", zoom=1.25))
        elif t in ("first_trade", "price_up") and "trade" not in used:
            used.add("trade")
            txt = ("Untuk pertama kalinya, Sawah dan Pantai tukar barang di pasar. Beras ditukar air."
                   if t == "first_trade" else "Harga air naik. Tiga karung beras cuma dapat dua ember.")
            cands.append(beat(e, None, "Dagang di pasar", txt, "🤝", zoom=1.1, at=ps.MARKET))
    if len(cands) < 3 and hero is not None:
        ch = _first_of(log, "chased", lambda e: e["who"][0] == hero)
        if ch:
            cands.append(beat(ch, None, "Diusir lagi", f"{H} datang lagi bawa ember... dan diusir lagi. Pulang nggak "
                              "bawa apa-apa.", "💢", zoom=1.15, at=ps.SPRING, follow=hero, sad=True))
    # keep the strongest five, then tell them in the order they happened
    keep = sorted(cands, key=lambda sc: (-sc["_score"], sc["_day"]))[:5]
    beats = sorted(keep, key=lambda sc: sc["_day"])
    last = scenes[-1]["days"][1]
    for sc in beats:
        sc["days"] = (min(last, sc["_day"]), sc["_day"])
        gap = sc["_day"] - last
        first = sc["narration"].split()[0]
        if gap > 1 and first not in ("Akhirnya", "Untuk", "Tapi", "Sekarang", "Yang", "Kabar"):
            low = first in ("Orang", "Di", "Harga", "Air")
            sc["narration"] = _when(gap) + " " + (sc["narration"][0].lower() + sc["narration"][1:] if low
                                                  else sc["narration"])
        last = sc["_day"]
        if not sc["who"]:
            sc.pop("who")
    scenes += beats
    snap = record["days"][-1]["snap"]
    done = any(e["type"] == "canal_done" for e in log)
    span = d1 - d0 + 1
    gone = "Sebulan berlalu." if span >= 26 else f"{_kata(span).capitalize()} hari berlalu."
    final = ep >= SEASON_LEN
    if snap.get("blocked"):
        end = f"{gone} Salurannya lagi ditutup, dan Sawah udah mulai haus lagi."
    elif done or snap.get("canal") == 1:
        end = f"{gone} Air udah ngalir ke Sawah. Tapi mata airnya tetap di tanah Pantai."
    elif snap.get("canal") is not None and snap["canal"] < 1:
        end = f"{gone} Salurannya udah {_porsi(snap['canal'])}, dan Pantai jelas nggak bakal diam."
    else:
        end = f"{gone} " + (f"{H} masih bertahan. Tapi sampai kapan?" if H else "Pulau ini masih bertahan.")
    if final:
        end += " Dan musim ini selesai di sini. Episode berikutnya: pulau baru, orang baru, cerita baru."
        st["season_over"] = True
        scenes.append({"type": "reveal", "cam": "mid", "days": (d1, d1), "label": label, "title": f"Hari ke-{d1}",
                       "pill": "Akhir musim", "narration": end})
    else:
        end += mbah_line(ep)
        end += " Menurut kalian, habis ini kejadian apa? Pilih di komentar, nanti beneran kami jalankan di simulasinya."
        scenes.append({"type": "reveal", "cam": "mid", "days": (d1, d1), "label": label, "title": f"Hari ke-{d1}",
                       "pill": "Kalian yang tentukan", "narration": end, "vote": [VOTE[k] for k in vote_keys],
                       "mbah": bool(mbah_line(ep))})
    return scenes


MBAH = ["Dari pendoponya, Mbah Wowo, sesepuh pulau, cuma geleng-geleng. Wowo, klowor.",
        "Mbah Wowo, sesepuh pulau, nonton semua ini dari pendopo sambil ngelus jenggot. Wowo, jebrot.",
        "Sementara itu Mbah Wowo, sesepuh pulau, cuma komentar satu kata dari pendoponya: pletok."]


def mbah_line(ep):
    """Mbah Wowo, the elder from the Kata Mbah Wowo shorts, comments on every other episode."""
    return f" {MBAH[(ep // 2) % len(MBAH)]}" if ep % 2 == 0 else ""



def build_story(st, record, vote_keys, event=None, voted=False):
    log = record["log"]
    ep = record["episode"]
    if ep > 1:
        return build_sequel(st, record, vote_keys, event, voted)
    d0, d1 = record["days"][0]["day"], record["days"][-1]["day"]
    label = season_label(st, ep)
    N = _n
    hero = pick_hero(st, record)
    H = N(st, hero)
    guard_e = _first_of(log, "guard")
    G = N(st, guard_e["who"][0]) if guard_e else None
    gid = guard_e["who"][0] if guard_e else None
    scenes = []

    def add(cam, days, title, pill, text, **kw):
        scenes.append(dict({"type": "station", "cam": cam, "days": days, "label": label, "title": title,
                            "pill": pill, "narration": text, "_day": days[1]}, **kw))

    total = len(st["agents"])
    if ep == 1:
        scenes.append({"type": "hook", "cam": "wide", "days": (d0, d0), "label": label,
                       "title": f"{total} orang, 1 mata air", "pill": "Siapa yang bertahan?", "push": True,
                       "narration": f"Kami taruh {total} orang di satu pulau. Dua kampung, tapi cuma ada satu "
                                    "mata air. Semua yang kalian lihat ini nggak ada naskahnya, murni simulasi."})
        add("sawah", (d0, d0), "Kampung Sawah", "Subur, tapi tanpa air",
            "Ini Kampung Sawah. Berasnya banyak banget, tapi air? Nggak ada sama sekali.", zoom=0.95)
        add("pantai", (d0, d0 + 1), "Kampung Pantai", "Tandus, tapi punya air",
            "Kampung Pantai kebalikannya. Tanahnya gersang, tapi mata airnya ada di wilayah mereka.", zoom=0.95)
    else:
        scenes.append({"type": "hook", "cam": "wide", "days": (d0, d0), "label": label, "title": f"Hari ke-{d0}",
                       "pill": "Lanjutan", "push": True,
                       "narration": f"Balik lagi ke Semesta Sejengkal. Di pulau ini sekarang udah hari ke-{d0}, "
                                    f"dan cerita {H} belum selesai."})
    prev = d0 + 1
    trip = first_trip(record, hero)
    if trip is not None and ep == 1:
        add("follow", (prev, trip), f"Hari ke-{trip}", f"Ini {H}",
            f"Kenalin, ini {H}. Tiap pagi dia jalan jauh ke bukit, cuma buat dapat seember air.",
            who=[hero], follow=hero, icon="🪣", zoom=1.1)
        prev = trip
    if guard_e:
        add("at", (prev, guard_e["day"]), f"Hari ke-{guard_e['day']}", "Mata air dijaga!",
            f"{{when}} orang Pantai mulai kesel, airnya diambilin terus. Akhirnya {G} turun tangan "
            "jagain mata air. Siapa pun nggak boleh lewat.",
            at=ps.SPRING, who=[gid], icon="✋", zoom=1.2)
        prev = guard_e["day"]
    chase = _first_of(log, "chased", lambda e: e["who"][0] == hero)
    price = _first_of(log, "price_up")
    if chase:
        text = f"{{when}} {H} datang lagi bawa ember... dan diusir. Pulang nggak bawa apa-apa."
        if price and abs(price["day"] - chase["day"]) <= 2:
            text += " Mau tukar beras? Bisa sih, tapi harganya naik. Tiga karung beras cuma dapat dua ember air."
        add("at", (prev, chase["day"]), f"Hari ke-{chase['day']}", "Diusir!", text,
            at=ps.SPRING, who=[hero, gid], follow=hero, icon="💢", zoom=1.15, sad=True)
        prev = chase["day"]
    fight = _first_of(log, "fight", lambda e: e["who"][0] == hero)
    if fight:
        n = next((e.get("n", 2) for e in log if e["type"] == "chased" and e["who"][0] == hero
                  and e["day"] == fight["day"]), 2)
        add("at", (prev, fight["day"]), f"Hari ke-{fight['day']}", f"{H} melawan!",
            f"Udah {_kata(n)} kali diusir, {H} akhirnya nggak tahan. Dia ribut sama {G}, tepat di depan mata air.",
            at=ps.SPRING, who=[hero, gid], icon="💢", zoom=1.3, type="compare")
        prev = fight["day"]
    theft = _first_of(log, "theft_caught", lambda e: e["who"][0] == hero)
    if not fight and not theft:
        theft = _first_of(log, "theft_caught", after=prev)
    if True:
        if theft:
            add("at", (prev, theft["day"]), f"Hari ke-{theft['day']}", "Ketahuan mencuri!",
                f"{{when}} {N(st, theft['who'][0])} udah haus banget. Diam-diam dia ambil air punya "
                f"{N(st, theft['who'][1])}... dan ketahuan.", at=theft["at"], who=theft["who"], icon="🤫", zoom=1.2)
            prev = theft["day"]
    canal = _first_of(log, "canal_start")
    if canal:
        L = N(st, canal["who"][0])
        add("at", (prev, canal["day"]), f"Hari ke-{canal['day']}", "Gali saluran!",
            f"Lalu muncul {L} dari Kampung Sawah. Dia nggak terima. Katanya, kalau nggak boleh ambil, ya kita "
            "alirkan sendiri. Hari itu juga, warga Sawah mulai gali saluran ke mata air.", at=ps.KAMPUNG["sawah"]["home"], who=canal["who"], icon="⛏️", zoom=1.0)
        prev = canal["day"]
        lid = canal["who"][0]
        protest = _first_of(log, "canal_protest", after=prev)
        clash = _first_of(log, "fight", lambda e: e["who"][0] == lid, after=prev)
        if protest and (not clash or protest["day"] <= clash["day"]):
            add("at", (prev, protest["day"]), f"Hari ke-{protest['day']}", "Pantai protes",
                "{when} orang Pantai mulai sadar. Kalau saluran itu jadi, mata air mereka harus dibagi.",
                at=ps.SPRING, who=[gid], icon="💢", zoom=1.0)
            prev = protest["day"]
        if clash:
            add("at", (prev, clash["day"]), f"Hari ke-{clash['day']}", "Berhadapan!",
                f"{{when}} giliran {L} sendiri yang berhadapan langsung sama {G}.",
                at=ps.SPRING, who=[lid, gid], icon="💢", zoom=1.3, type="compare")
            prev = clash["day"]
    death = _first_of(log, "death")
    if death:
        add("at", (prev, death["day"]), f"Hari ke-{death['day']}", "Kehilangan",
            f"{{when}} {N(st, death['who'][0])} udah nggak kuat lagi. Seluruh pulau berduka.",
            at=death["at"], who=death["who"], icon="🕯️", zoom=1.1)
        prev = death["day"]
    # tell the beats in the order they happened; each scene time-lapses from the previous beat's day
    head = [sc for sc in scenes if "_day" not in sc or sc.get("cam") in ("sawah", "pantai")]
    beats = sorted([sc for sc in scenes if sc not in head], key=lambda sc: sc["_day"])
    last = d0 + 1
    for sc in beats:
        sc["days"] = (min(last, sc["_day"]), sc["_day"])
        sc["narration"] = sc["narration"].replace("{when}", _when(sc["_day"] - last))
        last = sc["_day"]
    scenes = head + beats
    snap = record["days"][-1]["snap"]
    span = d1 - d0 + 1
    gone = "Sebulan berlalu." if span >= 26 else ("Dua minggu berlalu." if span >= 12 else f"{_kata(span).capitalize()} hari berlalu.")
    if snap.get("canal") is not None and snap["canal"] < 1:
        end = f"{gone} Salurannya udah {_porsi(snap['canal'])}, dan Pantai jelas nggak bakal diam."
    else:
        end = f"{gone} {H} masih bertahan. Tapi sampai kapan?"
    end += mbah_line(ep)
    end += " Menurut kalian, habis ini kejadian apa? Pilih di komentar, nanti beneran kami jalankan di simulasinya."
    scenes.append({"type": "reveal", "cam": "mid", "days": (d1, d1), "label": label, "title": f"Hari ke-{d1}",
                   "pill": "Kalian yang tentukan", "narration": end, "vote": [VOTE[k] for k in vote_keys],
                   "mbah": bool(mbah_line(ep))})
    return scenes


def polish(scenes, st, record, api_key):
    """Optional: Gemini rewrites the narration lines, keeping every fact."""
    import kokbeda
    lines = [{"i": i, "text": sc["narration"]} for i, sc in enumerate(scenes)]
    prompt = (
        "Kamu narator channel YouTube Shorts 'Semesta Sejengkal', simulasi dunia kecil. Tulis ulang tiap baris narasi "
        "berikut supaya lebih seru dan bikin penasaran, bahasa Indonesia sehari-hari. Gayamu konyol, nyolot, sarkas "
        "dan nggak sopan kayak teman nongkrong yang hobi nyinyir: suka nyela warga pulau, heboh berlebihan, kadang "
        "sedih lebay atau ngamuk sendiri, sering komentar sendiri. Jangan kaku seperti guru. Tanpa kata kasar, "
        "makian, hinaan fisik atau kata jorok. ATURAN: jangan menambah "
        "kejadian, nama, angka atau hari yang tidak ada di baris aslinya; jangan menghapus nama atau hari; maksimal 24 "
        "kata per baris; baris terakhir tetap mengajak penonton memilih kejadian berikutnya di komentar.\n"
        f"Baris: {json.dumps(lines, ensure_ascii=False)}\n"
        "Jawab JSON: {\"lines\": [{\"i\": 0, \"text\": \"...\"}]}")
    try:
        out = kokbeda.gemini(prompt, api_key, temperature=0.7)
        for item in out.get("lines", []):
            i = int(item["i"])
            if 0 <= i < len(scenes) and 4 <= len(item["text"].split()) <= 30:
                scenes[i]["narration"] = item["text"].strip()
    except Exception as ex:
        log("polish dilewati:", ex)


VOTE_WORDS = {"banjir": ["banjir"], "kemarau": ["kemarau", "kering"], "pendatang": ["pendatang", "pendatang baru"],
              "badai": ["badai"], "panen_raya": ["panen"]}
PRIVACY = os.environ.get("SEMESTA_PRIVACY") or "public"


def count_votes(yt, video_id, options):
    """Read the comments under the last episode. Each comment counts for every option it names, weighted by likes."""
    tally = {k: 0 for k in options}
    token = None
    for _ in range(5):
        r = yt.commentThreads().list(part="snippet", videoId=video_id, maxResults=100, order="relevance",
                                     textFormat="plainText", pageToken=token).execute()
        for it in r.get("items", []):
            c = it["snippet"]["topLevelComment"]["snippet"]
            text = (c.get("textOriginal") or c.get("textDisplay") or "").lower()
            for k in options:
                if any(w in text for w in VOTE_WORDS.get(k, [k])):
                    tally[k] += 1 + min(50, int(c.get("likeCount", 0)))
        token = r.get("nextPageToken")
        if not token:
            break
    return tally


PILIHAN = os.path.join(HERE, "kejadian_berikutnya.txt")


def pilihan_sendiri():
    """The owner's own choice for the next episode, written in kejadian_berikutnya.txt on GitHub.
    Lines starting with # are help text. Returns a VOTE key, or None when the file is empty or unclear."""
    if not os.path.exists(PILIHAN):
        return None
    for line in open(PILIHAN, encoding="utf-8"):
        t = line.split("#", 1)[0].strip().lower().replace("_", " ")
        if not t:
            continue
        for k, (_, label) in VOTE.items():
            if t in (k.replace("_", " "), label.lower()) or any(w == t for w in VOTE_WORDS.get(k, [])):
                return k
        log(f"(info) isi kejadian_berikutnya.txt tidak dikenal: {t!r}, pakai voting komentar")
        return None
    return None


PILIHAN_KOSONG = """# Tulis SATU kejadian di baris paling bawah file ini, lalu Commit.
# Episode pulau berikutnya akan memakai kejadian itu, bukan hasil voting komentar.
# Sesudah dipakai, file ini kembali kosong dengan sendirinya.
# Pilihan: banjir, kemarau, pendatang, badai, panen raya
"""


def pick_event(st, yt, rnd):
    last = st.get("last_video") or {}
    options = last.get("vote") or []
    if not options:
        return None, {}
    tally = {}
    if yt is not None and last.get("id"):
        try:
            tally = count_votes(yt, last["id"], options)
        except Exception as e:
            log(f"  (info) komentar tidak terbaca: {str(e)[:140]}")
    if tally and max(tally.values()) > 0:
        best = max(tally.values())
        return rnd.choice([k for k, v in tally.items() if v == best]), tally
    return rnd.choice(options), tally     # nobody voted: the island picks for itself


def make_title(scenes, record):
    ep = record["episode"]
    if ep == 1:
        return "Kami taruh 40 orang di 1 pulau, cuma ada 1 mata air | Semesta Sejengkal Ep 1"
    if ep >= SEASON_LEN:
        return f"Akhir musim: siapa yang menang? | Semesta Sejengkal Ep {ep}"
    best = best_scene(scenes)
    return promosi.judul_episode(best.get("pill") or best["title"], best["title"], ep, ep * 13)


def best_scene(scenes):
    return next((sc for sc in scenes if sc.get("type") == "compare"), None) or \
        (scenes[-2] if len(scenes) > 2 else scenes[0])


def thumb_hook(scenes, record):
    if record["episode"] == 1 or not scenes:
        return f"{scenes[0]['title']} 😱" if scenes else "Siapa yang bertahan? 😱"
    pill = (best_scene(scenes).get("pill") or best_scene(scenes)["title"]).rstrip(" !.?")
    return f"{pill}?! 😱"


def vote_text(vote_keys):
    if not vote_keys:
        return ""
    return ("Kejadian berikutnya apa? " + " / ".join(f"{VOTE[k][0]} {VOTE[k][1]}" for k in vote_keys) +
            ". Tulis pilihanmu di komentar!")


def describe(scenes, record, event, tally):
    lines = ["Semesta Sejengkal: dunia kecil seukuran telapak tangan yang hidup sendiri. Musim ini dua kampung "
             "di satu pulau, cuma ada satu mata air. Nggak ada naskah: semua kejadian di video ini hasil simulasinya."]
    if event:
        lines.append(f"Kejadian episode ini dipilih dari komentar: {VOTE[event][1]}.")
    lines.append("Kejadian berikutnya kalian yang pilih. Tulis di komentar, yang paling banyak (dan paling banyak "
                 "disukai) bakal kami jalankan di episode selanjutnya.")
    lines.append("Suara: AI (text-to-speech).")
    lines.append("#Shorts #SemestaSejengkal #Simulasi #Indonesia")
    return "\n\n".join(lines)


def upload(yt, video, scenes, record, event, tally, vote_keys):
    from googleapiclient.http import MediaFileUpload
    title = make_title(scenes, record)
    title = (title[:90] + " #Shorts") if len(title) < 90 else title[:100]
    req = yt.videos().insert(
        part="snippet,status",
        body={"snippet": {"title": title, "description": describe(scenes, record, event, tally)[:4900],
                          "tags": ["semesta sejengkal", "simulasi", "simulasi kehidupan", "cerita bersambung",
                                   "indonesia"],
                          "categoryId": "24", "defaultLanguage": "id", "defaultAudioLanguage": "id"},
              "status": jadwal.status(PRIVACY)},
        media_body=MediaFileUpload(video, chunksize=-1, resumable=True, mimetype="video/mp4"))
    resp = None
    while resp is None:
        _, resp = req.next_chunk()
    vid = resp.get("id")
    log(f"Upload sukses: https://youtu.be/{vid} | {title}")
    return vid


def choose_vote(rnd):
    keys = list(VOTE)
    rnd.shuffle(keys)
    return keys[:3]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--new-season", action="store_true")
    ap.add_argument("--seed", type=int, default=None)
    ap.add_argument("--days", type=int, default=30)
    ap.add_argument("--event", default=None, help="event key for this episode (normally from the top comment)")
    ap.add_argument("--silent", action="store_true", help="no TTS voice (sample)")
    ap.add_argument("--no-upload", action="store_true")
    ap.add_argument("--fps", type=int, default=int(os.environ.get("SEMESTA_FPS", "30")))
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    token = os.environ.get("YOUTUBE_TOKEN_JSON_SEMESTA", "").strip()
    upload_on = not args.no_upload
    if upload_on and not token:
        log("(info) Secret YOUTUBE_TOKEN_JSON_SEMESTA belum diisi, jadi jadwal harian dilewati.\n"
            "       Untuk tes tanpa upload jalankan dengan --no-upload.")
        return 0
    yt = None
    if token:
        from yt_auth import youtube_client
        yt = youtube_client(token, log=log)

    old = ps.load(STATE) if os.path.exists(STATE) and not args.new_season else None
    if old is None or old.get("season_over"):
        # casting: try a few random islands and keep the one whose first month has the most going on
        base = args.seed if args.seed is not None else random.randrange(1, 10 ** 6)
        best = None
        for s in ([base] if args.seed is not None else range(base, base + 8)):
            trial = ps.new_season(s)
            rec = ps.run_episode(trial, args.days)
            score = ps.drama_score(rec)
            if best is None or score > best[0]:
                best = (score, s)
        st = ps.new_season(best[1])
        st["season_no"] = (old.get("season_no", 1) + 1) if old else 1
        st["history"] = (old or {}).get("history", [])
        log(f"musim {st['season_no']}, seed {best[1]} (drama {best[0]})")
    else:
        st = old
    event, tally = args.event, {}
    sendiri = pilihan_sendiri() if event is None and st.get("episode", 0) > 0 else None
    if sendiri:
        event, tally = sendiri, {sendiri: 1}
        log(f"kejadian dipilih sendiri lewat kejadian_berikutnya.txt: {event}")
    if event is None and st.get("episode", 0) > 0:
        event, tally = pick_event(st, yt, random.Random(st["seed"] * 7 + st["episode"]))
        log(f"kejadian dari komentar: {event} {tally}")
    record = ps.run_episode(st, args.days, event=event)
    rnd = random.Random(st["seed"] * 100 + record["episode"])
    vote_keys = choose_vote(rnd)
    scenes = build_story(st, record, vote_keys, event, bool(tally) and max(tally.values()) > 0)
    key = os.environ.get("GEMINI_API_KEY")
    if key:
        polish(scenes, st, record, key)
    for sc in scenes:
        log(f"[{sc['title']}] {sc['narration']}")

    import kokbeda
    os.makedirs(WORK, exist_ok=True)
    data = {"object": "pulau", "scenes": [dict(sc, mood="mikir" if sc["type"] == "reveal" else "happy") for sc in scenes]}
    import semesta_voice
    kokbeda.MOODS.update({"happy": ("+6%", "+0Hz"), "mikir": ("+2%", "-2Hz")})   # edge-tts fallback, less sing-song
    if not args.silent:
        semesta_voice.install(kokbeda)
    timeline, voice, mix, total = semesta_voice.build_audio(kokbeda, data, WORK, silent=args.silent)
    words = [w for tl in timeline for w in tl["words"]]
    ep = pr.Episode(st, record, scenes, timeline)
    out = args.out or os.path.join(WORK, f"pulau_ep{record['episode']}.mp4")
    peek_i = scenes.index(best_scene(scenes)) if scenes else 0
    show = pembuka.Teaser(ep, pr.Episode(st, record, scenes, timeline), timeline[peek_i]["start"] + 0.6,
                          thumb_hook(scenes, record))
    mix = pembuka.audio(mix, WORK)
    pr.render_video(show, words, total + pembuka.T0 + 0.3, out, fps=args.fps, audio=mix, log=log)
    log("video:", out)
    with open(os.path.join(WORK, f"pulau_ep{record['episode']}_log.json"), "w", encoding="utf-8") as f:
        json.dump({"scenes": scenes, "log": record["log"], "vote": vote_keys}, f, ensure_ascii=False, indent=1)
    if args.no_upload:
        ps.save(st, os.path.join(WORK, "pulau_state_sample.json"))
        return 0
    vid = upload(yt, out, scenes, record, event, tally, [] if st.get("season_over") else vote_keys)
    jadwal.tandai("episode")
    # save the episode before the thumbnail and comment, so a failure there never repeats this episode
    st["last_video"] = {"id": vid, "vote": [] if st.get("season_over") else vote_keys, "episode": record["episode"]}
    st.setdefault("history", []).append({"episode": record["episode"], "video_id": vid, "event": event,
                                         "tally": tally})
    ps.save(st, STATE)
    if sendiri:
        with open(PILIHAN, "w", encoding="utf-8") as f:
            f.write(PILIHAN_KOSONG)
    promosi.episode(yt, vid, out, thumb_hook(scenes, record),
                    vote_text([] if st.get("season_over") else vote_keys), WORK)
    return 0


if __name__ == "__main__":
    sys.exit(main())
