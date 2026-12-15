"""Semesta Sejengkal: a small island that lives on its own.

Agent-based simulation, pure Python. Nothing here is scripted: villagers have traits, needs and
skills, and leaders, trade, theft, quarrels and projects emerge from the rules below. The video
only tells what the log says.

Season 1 premise: two kampung on one island.
  Kampung Sawah  fertile rice fields, but no water source (rain only, or a long walk)
  Kampung Pantai barren sand, but a spring in the hills nearby and a sea full of fish

State is a plain dict, so a season can be saved to JSON after each episode and continued with
an event chosen by the viewers (see EVENTS).
"""
import json
import math
import random

N = 40                      # island grid N x N tiles
SEA, SAND, LAND, HILL = 0, 1, 2, 3

NAMES = ["Raka", "Dimas", "Yanto", "Bayu", "Nanang", "Joko", "Darto", "Agus", "Sugeng", "Tono",
         "Parjo", "Eko", "Wahyu", "Udin", "Sarno", "Bagas", "Kusno", "Slamet", "Heru", "Fajar",
         "Mamat", "Rudi", "Totok", "Hendra", "Paijo", "Andi", "Dedi", "Bima", "Supri", "Gilang",
         "Ujang", "Arif", "Asep", "Wawan", "Cahyo", "Dodi", "Lukman", "Imam", "Ferry", "Yoga",
         "Bambang", "Marno", "Teguh", "Sutris", "Reza", "Anto", "Kardi", "Galih"]
FEMALE_NAMES = ["Sari", "Wulan", "Rina", "Lestari", "Putri", "Nining", "Ratna", "Indah", "Ayu", "Mega", "Tika",
                "Yuni", "Dewi", "Siti", "Lina", "Nisa", "Citra", "Laras", "Fitri", "Maya", "Sinta", "Ani", "Kurnia",
                "Endah", "Wati", "Sumi", "Tuti", "Ningsih"]
BABY_NAMES = {"l": ["Bagus", "Adit", "Rizky", "Fajri", "Danu", "Bintang", "Satria", "Gema", "Arya", "Langit"],
              "p": ["Melati", "Kirana", "Nayla", "Senja", "Bunga", "Intan", "Mentari", "Salsa", "Dinda", "Puspa"]}
PREGNANCY_DAYS = 40

KAMPUNG = {
    "sawah": {"label": "Kampung Sawah", "home": (11, 27), "color": (230, 86, 72)},
    "pantai": {"label": "Kampung Pantai", "home": (30, 15), "color": (37, 99, 235)},
}
SPRING = (24, 8)
CANAL_LEN = 140
MARKET = (21, 21)

# viewer-chosen events, applied at the start of the next episode
NEWCOMERS = [("Bang Ucok", "l"), ("Mbak Tini", "p"), ("Pak Daeng", "l"), ("Kak Yohan", "l"), ("Bu Darmi", "p")]

EVENTS = {
    "banjir": "Banjir besar merendam sawah",
    "kemarau": "Kemarau panjang, mata air menyusut",
    "pendatang": "Lima pendatang terdampar di pantai",
    "badai": "Badai, nelayan tidak bisa melaut",
    "panen_raya": "Panen raya, padi berlimpah",
}


# ----------------------------------------------------------------------------- world
def _noise(rnd, n, r=2):
    g = [[rnd.random() for _ in range(n)] for _ in range(n)]
    out = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            s, c = 0.0, 0
            for di in range(-r, r + 1):
                for dj in range(-r, r + 1):
                    a, b = i + di, j + dj
                    if 0 <= a < n and 0 <= b < n:
                        s += g[a][b]
                        c += 1
            out[i][j] = s / c
    return out


def _smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def make_world(seed):
    """Island on an N x N grid. `elev` holds continuous corner heights (N+1)^2 for the renderer;
    `height` the tile class the simulation uses; `kind` what grows or stands on a tile."""
    rnd = random.Random(seed)
    M = N + 1
    big = _noise(rnd, M, 4)
    small = _noise(rnd, M, 1)
    c = N / 2
    v = [[0.0] * M for _ in range(M)]
    for i in range(M):
        for j in range(M):
            d = math.hypot(i - c, (j - c) * 1.1) / (N / 2)
            v[i][j] = 1.0 - d * 1.05 + (big[i][j] - 0.5) * 1.0 + (small[i][j] - 0.5) * 0.25

    def bump(ci, cj, r, target, mode):
        for i in range(M):
            for j in range(M):
                dd = math.hypot(i - ci, j - cj)
                if dd < r:
                    w = _smooth((r - dd) / (r * 0.45))
                    if mode == "set":
                        v[i][j] = v[i][j] * (1 - w) + target * w
                    else:
                        v[i][j] = max(v[i][j], v[i][j] * (1 - w) + target * w)

    sh, ph = KAMPUNG["sawah"]["home"], KAMPUNG["pantai"]["home"]
    bump(sh[0] + 0.5, sh[1] + 0.5, 7.5, 0.42, "set")      # wide flat plain for the rice fields
    bump(ph[0] + 0.5, ph[1] + 0.5, 5.0, 0.2, "set")        # low sandy shore
    bump(ph[0] + 4.5, ph[1] + 1.5, 3.5, -0.1, "set")      # a little bay in front of Pantai
    bump(SPRING[0] + 0.5, SPRING[1] + 0.5, 5.0, 0.92, "max")  # the spring's hill
    bump(SPRING[0] + 0.5, SPRING[1] + 0.5, 1.6, 0.9, "set")   # flat ledge for the pond
    bump(MARKET[0] + 0.5, MARKET[1] + 0.5, 2.5, 0.42, "set")

    def to_elev(x):
        if x < 0.12:
            return max(-1.2, (x - 0.12) * 5)
        if x < 0.6:
            return 0.12 + (x - 0.12) * 1.1
        return 0.65 + (x - 0.6) * 5.5
    elev = [[round(to_elev(v[i][j]), 3) for j in range(M)] for i in range(M)]
    height = [[SEA] * N for _ in range(N)]
    kind = [[""] * N for _ in range(N)]
    for i in range(N):
        for j in range(N):
            e = (elev[i][j] + elev[i + 1][j] + elev[i][j + 1] + elev[i + 1][j + 1]) / 4
            height[i][j] = SEA if e < 0.02 else SAND if e < 0.3 else LAND if e < 1.0 else HILL
    for i in range(N):
        for j in range(N):
            h = height[i][j]
            if h == LAND:
                d = math.hypot(i - sh[0], j - sh[1])
                if 1.8 < d < 6.2:
                    kind[i][j] = "sawah"
                elif small[i][j] > 0.5 and math.hypot(i - MARKET[0], j - MARKET[1]) > 2.2 and d > 6.5:
                    kind[i][j] = "hutan"
                else:
                    kind[i][j] = "rumput"
            elif h == HILL:
                kind[i][j] = "bukit"
            elif h == SAND:
                kind[i][j] = "pasir"
            else:
                kind[i][j] = "laut"
    kind[SPRING[0]][SPRING[1]] = "mata_air"
    kind[MARKET[0]][MARKET[1]] = "pasar"
    return {"height": height, "kind": kind, "elev": elev}


def tiles_of(world, k):
    return [(i, j) for i in range(N) for j in range(N) if world["kind"][i][j] == k]


def coast_tiles(world, near, r=6):
    out = []
    for i in range(N):
        for j in range(N):
            if world["height"][i][j] != SAND:
                continue
            if math.hypot(i - near[0], j - near[1]) > r:
                continue
            if any(0 <= i + a < N and 0 <= j + b < N and world["height"][i + a][j + b] == SEA
                   for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                out.append((i, j))
    return out


# ----------------------------------------------------------------------------- season
def new_season(seed, per_kampung=20):
    rnd = random.Random(seed * 7 + 1)
    world = make_world(seed)
    names = {"l": NAMES[:], "p": FEMALE_NAMES[:]}
    rnd.shuffle(names["l"])
    rnd.shuffle(names["p"])
    agents = []
    for k in ("sawah", "pantai"):
        hi, hj = KAMPUNG[k]["home"]
        for n in range(per_kampung):
            g = "l" if n % 2 == 0 else "p"
            a = rnd.uniform(0, math.tau)
            r = rnd.uniform(0.4, 2.4)
            home = (hi + r * math.cos(a), hj + r * math.sin(a))
            agents.append({
                "id": len(agents), "name": names[g].pop(), "g": g, "k": k, "home": home, "pos": home,
                "alive": True, "health": 10.0, "hunger": 0.0, "thirst": 0.0,
                "food": rnd.randint(2, 4) if k == "sawah" else rnd.randint(1, 2),
                "water": rnd.randint(0, 1) if k == "sawah" else rnd.randint(2, 4),
                "rajin": rnd.random(), "ramah": rnd.random(), "serakah": rnd.random(),
                "berani": rnd.random(), "karisma": rnd.random() ** 1.6,
                "rep": 0.0, "shares": 0, "thefts": 0, "fetches": 0, "chased": 0, "fought": False,
            })
    # husband and wife share a house: each woman is married to the man created just before her
    for i in range(1, len(agents), 2):
        h, w = agents[i - 1], agents[i]
        h["spouse"], w["spouse"] = w["id"], h["id"]
        w["home"] = w["pos"] = (h["home"][0] + 0.35, h["home"][1] + 0.2)
    rel = {}
    return {
        "seed": seed, "day": 0, "episode": 0, "world": world, "agents": agents, "rel": rel,
        "leader": {"sawah": None, "pantai": None}, "lumbung": {"sawah": 0.0, "pantai": 0.0},
        "village_water": {"sawah": 0.0, "pantai": 0.0}, "spring": 110.0, "spring_max": 110.0,
        "tension": 0.0, "trades": 0, "canal": 0.0, "canal_started": False, "canal_done": False,
        "fetch_trips": 0, "guard": False, "fish_mult": 1.0, "rice_mult": 1.0, "firsts": {}, "rnd": seed * 31 + 7,
        "pending_event": None, "price": 2,
    }


def is_man(a):
    return a.get("g", "l") == "l" and not a.get("bayi")


def is_woman(a):
    return a.get("g") == "p" and not a.get("bayi")


def _rel(st, a, b):
    return st["rel"].get(f"{min(a, b)}-{max(a, b)}", 0.0)


def _add_rel(st, a, b, v):
    key = f"{min(a, b)}-{max(a, b)}"
    st["rel"][key] = max(-100.0, min(100.0, st["rel"].get(key, 0.0) + v))


def apply_event(st, key, log):
    if key == "banjir":
        st["rice_mult"] = 0.4
        st["village_water"]["sawah"] += 30
    elif key == "kemarau":
        st["spring_max"] *= 0.55
    elif key == "pendatang":
        rnd = random.Random(st["rnd"] + 99)
        for n in range(5):
            st["agents"].append({**st["agents"][0], "id": len(st["agents"]), "name": NEWCOMERS[n % len(NEWCOMERS)][0],
                                 "g": NEWCOMERS[n % len(NEWCOMERS)][1], "spouse": None, "bayi": False,
                                 "k": "pantai", "home": (22.5 + rnd.random(), 12 + rnd.random()),
                                 "pos": (24, 12), "alive": True, "health": 7.0, "hunger": 2.0, "thirst": 2.0,
                                 "food": 0, "water": 0, "rep": 0.0, "shares": 0, "thefts": 0, "fetches": 0, "chased": 0, "fought": False,
                                 "rajin": rnd.random(), "ramah": rnd.random(), "serakah": rnd.random(),
                                 "berani": rnd.random(), "karisma": rnd.random()})
    elif key == "badai":
        st["fish_mult"] = 0.2
    elif key == "panen_raya":
        st["rice_mult"] = 2.0
    log.append({"day": st["day"], "type": "event", "score": 9, "who": [], "text": EVENTS.get(key, key),
                "k": None, "at": None})


def _first(st, key):
    if key in st["firsts"]:
        return False
    st["firsts"][key] = st["day"]
    return True


def step_day(st):
    """Advance one day. Returns (actions, events)."""
    rnd = random.Random(st["rnd"] + st["day"] * 1009)
    world = st["world"]
    st["day"] += 1
    day = st["day"]
    ev = []
    acts = {}
    alive = [a for a in st["agents"] if a["alive"]]
    rain = rnd.random() < (0.16 if day > 6 else 0.0)
    st["rain_today"] = rain
    if rain:
        st["village_water"]["sawah"] += 10
        if _first(st, "rain"):
            ev.append({"type": "rain", "score": 4, "who": [], "k": "sawah", "at": KAMPUNG["sawah"]["home"]})
    st["spring"] = min(st["spring_max"], st["spring"] + st["spring_max"] * 0.6)
    if st["canal_done"] and not st.get("canal_blocked"):
        flow = min(st["spring"] * 0.45, 30)
        st["spring"] -= flow
        st["village_water"]["sawah"] += flow
        st["pantai_grudge"] = st.get("pantai_grudge", 0) + 1 + (2 if st["spring"] < st["spring_max"] * 0.5 else 0)

    sawah_tiles = tiles_of(world, "sawah")
    coast = coast_tiles(world, KAMPUNG["pantai"]["home"], 9) or [KAMPUNG["pantai"]["home"]]
    rnd.shuffle(alive)

    def give(src, dst, what, n):
        src[what] -= n
        dst[what] += n

    for a in alive:
        k = a["k"]
        act, target, carry = "istirahat", a["home"], None
        if a.get("bayi"):
            acts[a["id"]] = ("istirahat", a["home"], None)
            continue
        need_water = a["water"] < 1
        need_food = a["food"] < 1
        # 1) water
        if need_water and k == "sawah":
            vw = st["village_water"]["sawah"]
            if vw >= 1:
                st["village_water"]["sawah"] -= 1
                a["water"] += 1
                need_water = False
        if need_water:
            if k == "pantai":
                act, target, carry = "ambil_air", SPRING, "air"
                take = min(3, st["spring"])
                st["spring"] -= take
                a["water"] += take
            else:
                # sawah: trade, steal or walk far
                partners = [b for b in alive if b["k"] == "pantai" and b["water"] >= 3 and b is not a]
                price = st.get("price", 2)
                tradable = a["food"] >= price and partners and (a["thirst"] >= 2 or (st["trades"] > 0 and a["ramah"] > 0.4) or st["guard"])
                if tradable:
                    b = max(partners, key=lambda b: _rel(st, a["id"], b["id"]) + b["ramah"] * 20 + rnd.random() * 10)
                    if b["ramah"] > 0.3 or _rel(st, a["id"], b["id"]) > 5 or b["food"] < 1:
                        give(a, b, "food", price)
                        give(b, a, "water", 2)
                        st["trades"] += 1
                        _add_rel(st, a["id"], b["id"], 8)
                        if _rel(st, a["id"], b["id"]) >= 40 and _first(st, f"friends{min(a['id'], b['id'])}"):
                            ev.append({"type": "friends", "score": 9, "who": [b["id"], a["id"]], "k": None,
                                       "at": MARKET})
                        st["tension"] = max(0.0, st["tension"] - 2)
                        act, target, carry = "dagang", MARKET, "air"
                        acts[b["id"]] = ("dagang", MARKET, "beras")
                        if price > 2 and _first(st, "price_up"):
                            ev.append({"type": "price_up", "score": 8, "who": [a["id"], b["id"]], "k": None, "at": MARKET,
                                       "n": price})
                        if _first(st, "trade"):
                            ev.append({"type": "first_trade", "score": 9, "who": [a["id"], b["id"]], "k": None, "at": MARKET})
                        elif st["trades"] in (10, 25, 50):
                            ev.append({"type": "trade_count", "score": 4, "who": [a["id"], b["id"]], "k": None,
                                       "at": MARKET, "n": st["trades"]})
                        need_water = False
                if need_water and is_man(a) and a["serakah"] > (0.45 if st["guard"] else 0.65) and a["thirst"] >= 2 and a["berani"] > 0.4:
                    victims = [b for b in alive if b["k"] == "pantai" and b["water"] >= 1]
                    if victims:
                        b = rnd.choice(victims)
                        give(b, a, "water", min(2, b["water"]))
                        a["thefts"] += 1
                        a["rep"] -= 2
                        act, target, carry = "mencuri", b["home"], "air"
                        caught = rnd.random() < 0.55
                        st["tension"] += 6 if caught else 2
                        if caught:
                            _add_rel(st, a["id"], b["id"], -40)
                            for c in alive:
                                if c["k"] == "pantai":
                                    _add_rel(st, a["id"], c["id"], -8)
                            acts[b["id"]] = ("marah", b["home"], None)
                            a["health"] -= 1.5
                            ev.append({"type": "theft_caught", "score": 8 if _first(st, "theft") else 5,
                                       "who": [a["id"], b["id"]], "k": "pantai", "at": b["home"]})
                        need_water = False
                if need_water and a["health"] > 3:
                    act, target, carry = "jalan_jauh", SPRING, "air"
                    st["tension"] += 0.3
                    if st["guard"] and rnd.random() < 0.65:
                        act, carry = "diusir", None
                        st["tension"] += 1.0
                        a["chased"] += 1
                        g = st.get("guard_id")
                        ev.append({"type": "chased", "score": 9 if _first(st, "chased") else 2, "who": [a["id"], g],
                                   "k": "sawah", "at": SPRING, "n": a["chased"]})
                        if (g is not None and is_man(a) and a["chased"] >= 2 and a["berani"] > 0.55
                                and a.get("last_fight", -99) <= day - 14 and rnd.random() < 0.5):
                            a["fought"] = True
                            a["last_fight"] = day
                            act = "marah"
                            a["health"] -= 2
                            st["agents"][g]["health"] -= 1.5
                            _add_rel(st, a["id"], g, -35)
                            st["tension"] += 6
                            acts[g] = ("marah", SPRING, None)
                            ev.append({"type": "fight", "score": 10 if _first(st, "fight") else 6, "who": [a["id"], g],
                                       "k": "sawah", "at": SPRING})
                        need_water = False
                        if act == "diusir" and a["thirst"] >= 2:
                            kind = [b for b in alive if b["k"] == "pantai" and b["ramah"] > 0.7 and b["water"] >= 3
                                    and b["id"] != g and b.get("helped", -99) <= day - 10]
                            if kind and rnd.random() < 0.18:
                                b = rnd.choice(kind)
                                give(b, a, "water", 2)
                                b["helped"] = day
                                _add_rel(st, a["id"], b["id"], 22)
                                acts[b["id"]] = ("berbagi", SPRING, None)
                                ev.append({"type": "secret_help", "score": 9 if _first(st, "help") else 7,
                                           "who": [b["id"], a["id"]], "k": "pantai", "at": SPRING})
                                if _rel(st, a["id"], b["id"]) >= 40 and _first(st, f"friends{min(a['id'], b['id'])}"):
                                    ev.append({"type": "friends", "score": 9, "who": [b["id"], a["id"]], "k": None,
                                               "at": MARKET})
                        acts[a["id"]] = (act, target, carry)
                        continue
                    take = min(4, st["spring"])
                    st["spring"] -= take
                    a["water"] += take
                    st["fetch_trips"] += 1
                    a["fetches"] += 1
                    a["hunger"] += 0.5
                    if _first(st, "fetch"):
                        ev.append({"type": "first_fetch", "score": 5, "who": [a["id"]], "k": "sawah", "at": SPRING})
                    need_water = False
        # 2) work
        if act == "istirahat" and is_woman(a):
            r = rnd.random()
            mult = st["rice_mult"] if k == "sawah" else st["fish_mult"]
            if r < 0.45:
                act, target, carry = "masak", a["home"], None
                a["food"] += 1.7 * mult * (0.8 + a["rajin"] * 0.4)   # cooking, kitchen garden, preserving
            elif r < 0.7 and a["water"] >= 2:
                act, target, carry = "mencuci", a["home"], None
                a["water"] -= 0.5
            elif r < 0.85:
                act, target, carry = "ke_pasar", MARKET, "beras" if k == "sawah" else "ikan"
                a["food"] += 1.2
            elif k == "pantai":
                act, target, carry = "menjemur", coast[a["id"] % len(coast)], "ikan"
                a["food"] += 1.6 * mult
            else:
                act, target, carry = "menjahit", a["home"], None
        elif act == "istirahat":
            if k == "sawah":
                if st["canal_started"] and not st["canal_done"] and a["food"] >= 1 and rnd.random() < 0.6 + a["rajin"] * 0.4:
                    act = "menggali"
                    t = st["canal_path"][min(len(st["canal_path"]) - 1, int(st["canal"] / CANAL_LEN * len(st["canal_path"])))]
                    target = t
                    st["canal"] += 0.6 + a["rajin"] + (0.5 if st["leader"]["sawah"] is not None else 0)
                    if st["canal"] >= CANAL_LEN and not st["canal_done"]:
                        st["canal_done"] = True
                        ev.append({"type": "canal_done", "score": 10, "who": [], "k": "sawah", "at": SPRING})
                elif a["food"] < 2 or rnd.random() < 0.6 + a["rajin"] * 0.4:
                    act, carry = "bertani", "beras"
                    target = sawah_tiles[a["id"] % len(sawah_tiles)] if sawah_tiles else a["home"]
                    wet = st["village_water"]["sawah"] >= 0.6 or rain
                    if wet and not rain:
                        st["village_water"]["sawah"] -= 0.6
                    a["food"] += (2.4 if wet else 1.25) * st["rice_mult"] * (0.8 + a["rajin"] * 0.4)
            else:
                rice = [b for b in alive if b["k"] == "sawah" and b["food"] >= 3]
                if (is_man(a) and a["hunger"] >= 2 and a["food"] < 1 and a["serakah"] > 0.5 and rice and st["fish_mult"] < 0.8
                        and rnd.random() < 0.3):
                    b = rnd.choice(rice)
                    give(b, a, "food", 2)
                    a["thefts"] += 1
                    act, target, carry = "mencuri", b["home"], "beras"
                    if rnd.random() < 0.55:
                        _add_rel(st, a["id"], b["id"], -40)
                        st["tension"] += 5
                        acts[b["id"]] = ("marah", b["home"], None)
                        ev.append({"type": "theft_caught", "score": 9 if _first(st, "rice_theft") else 5,
                                   "who": [a["id"], b["id"]], "k": "sawah", "at": b["home"], "what": "beras"})
                elif a["food"] < 2 or rnd.random() < 0.55 + a["rajin"] * 0.45:
                    act, carry = "melaut", "ikan"
                    t = coast[a["id"] % len(coast)]
                    target = t
                    a["food"] += rnd.choice([0, 1, 1, 2, 2, 3]) * st["fish_mult"]
                elif a["water"] < 3 and st["spring"] > 3:
                    act, target, carry = "ambil_air", SPRING, "air"
                    take = min(3, st["spring"])
                    st["spring"] -= take
                    a["water"] += take
        if a["id"] not in acts:
            acts[a["id"]] = (act, target, carry)

    # 3) eat, drink, fish spoils, sharing inside the kampung, leader pools the surplus
    for a in alive:
        if a.get("bayi"):
            # the mother (or the father) feeds the baby from their own share
            m = st["agents"][a["mother"]] if a.get("mother") is not None else None
            if m is None or not m["alive"]:
                m = st["agents"][a["father"]] if a.get("father") is not None else None
            if m is not None and m["alive"]:
                m["food"] -= 0.4
                m["water"] -= 0.4
            continue
        if a["water"] >= 1:
            a["water"] -= 1
            a["thirst"] = max(0.0, a["thirst"] - 1.5)
        else:
            a["thirst"] += 1
        if a["food"] >= 1:
            a["food"] -= 1
            a["hunger"] = max(0.0, a["hunger"] - 1.5)
        else:
            a["hunger"] += 1
        if a["k"] == "pantai":
            a["food"] = min(a["food"], 3)   # fish does not keep
        a["water"] = min(a["water"], 6)
    for k in ("sawah", "pantai"):
        group = [a for a in alive if a["k"] == k and not a.get("bayi")]
        lead = st["leader"][k]
        needy = sorted([a for a in group if a["hunger"] >= 1 or a["thirst"] >= 1],
                       key=lambda a: -(a["hunger"] + a["thirst"]))
        for a in group:
            for what, need in (("food", "hunger"), ("water", "thirst")):
                if a[what] >= 3 and (a["ramah"] > 0.45 or lead is not None):
                    cands = [b for b in needy if b[need] >= 1 and b is not a]
                    if cands:
                        b = cands[0]
                        n = 1
                        a[what] -= n
                        b[what] += n
                        a["shares"] += 1
                        a["rep"] += 0.6
                        _add_rel(st, a["id"], b["id"], 5)
        # leader emerges
        if lead is None and day >= 4:
            men = [a for a in group if is_man(a)]
            cand = max(men, key=lambda a: a["karisma"] * 4 + a["rep"] + a["berani"]) if men else None
            if cand and day >= 6 and cand["karisma"] * 4 + cand["rep"] + cand["berani"] > 6.0:
                st["leader"][k] = cand["id"]
                ev.append({"type": "leader", "score": 9, "who": [cand["id"]], "k": k, "at": cand["home"]})
        elif lead is not None and not st["agents"][lead]["alive"]:
            st["leader"][k] = None
            ev.append({"type": "leader_dead", "score": 8, "who": [lead], "k": k, "at": st["agents"][lead]["home"]})

    # 4) Pantai starts guarding the spring; Sawah answers with a canal
    if not st["guard"] and st["tension"] > 16:
        guards = [a for a in alive if a["k"] == "pantai" and is_man(a)]
        g = st["leader"]["pantai"]
        g = g if g is not None else (max(guards, key=lambda a: a["berani"] - a["ramah"])["id"] if guards else None)
        if g is not None:
            st["guard"] = True
            st["guard_id"] = g
            st["price"] = 3
            ev.append({"type": "guard", "score": 10, "who": [g], "k": "pantai", "at": SPRING})
    if not st["canal_started"] and st["leader"]["sawah"] is not None and (st["guard"] or st["fetch_trips"] >= 40):
        st["canal_started"] = True
        st["canal_path"] = _canal_path(KAMPUNG["sawah"]["home"], SPRING)
        ev.append({"type": "canal_start", "score": 9, "who": [st["leader"]["sawah"]], "k": "sawah", "at": SPRING})
        st["tension"] += 5
    if st["canal_started"] and not st["canal_done"] and st["canal"] > 20 and st["tension"] > 10 and _first(st, "canal_protest"):
        lead = st["leader"]["pantai"]
        ev.append({"type": "canal_protest", "score": 10, "who": [lead] if lead is not None else [], "k": "pantai",
                   "at": SPRING})

    # 4b) after the canal: Pantai may block it, Sawah comes to open it again
    if st["canal_done"]:
        pantai = [a for a in alive if a["k"] == "pantai" and is_man(a)]
        sawah = [a for a in alive if a["k"] == "sawah" and is_man(a)]
        if (not st.get("canal_blocked") and pantai and st.get("pantai_grudge", 0) > 14
                and st.get("block_day", -99) <= day - 8 and rnd.random() < 0.2):
            g = st.get("guard_id")
            b = st["agents"][g] if g is not None and st["agents"][g]["alive"] else max(pantai, key=lambda x: x["berani"])
            st["canal_blocked"] = True
            st["block_day"] = day
            st["blocker"] = b["id"]
            st["pantai_grudge"] = 0
            st["tension"] += 6
            acts[b["id"]] = ("menutup", st["canal_path"][len(st["canal_path"]) // 2], None)
            ev.append({"type": "canal_blocked", "score": 10 if _first(st, "blocked") else 8, "who": [b["id"]],
                       "k": "pantai", "at": SPRING})
        elif st.get("canal_blocked") and sawah and day - st["block_day"] >= 2 and rnd.random() < 0.35:
            lead = st["leader"]["sawah"]
            f = st["agents"][lead] if lead is not None and st["agents"][lead]["alive"] else max(sawah, key=lambda x: x["berani"])
            st["canal_blocked"] = False
            mid = st["canal_path"][len(st["canal_path"]) // 2]
            acts[f["id"]] = ("menggali", mid, None)
            ev.append({"type": "canal_opened", "score": 8, "who": [f["id"], st.get("blocker")], "k": "sawah",
                       "at": mid})
            bl = st.get("blocker")
            if bl is not None and st["agents"][bl]["alive"] and f["berani"] > 0.45 and rnd.random() < 0.5:
                _add_rel(st, f["id"], bl, -30)
                st["tension"] += 5
                acts[bl] = ("marah", mid, None)
                acts[f["id"]] = ("marah", mid, None)
                ev.append({"type": "fight", "score": 9, "who": [f["id"], bl], "k": "sawah", "at": mid})

    # 5) health and death
    for a in alive:
        if a.get("bayi"):
            continue
        bad = (a["thirst"] >= 3) + (a["hunger"] >= 4)
        if bad:
            a["health"] -= 0.55 * bad
            if a["health"] < 6 and _first(st, f"sick{a['k']}"):
                ev.append({"type": "crisis", "score": 7, "who": [a["id"]], "k": a["k"], "at": a["home"]})
        else:
            a["health"] = min(10.0, a["health"] + 0.5)
        if a["health"] <= 0:
            recent = [d for d in st.setdefault("death_days", []) if d > day - 8]
            if len(recent) >= 2:
                # the village pulls together: nobody else is lost this week
                a["health"], a["thirst"], a["hunger"] = 3.0, 0, 0
                continue
            st["death_days"] = recent + [day]
            a["alive"] = False
            ev.append({"type": "death", "score": 10 if _first(st, "death") else 7, "who": [a["id"]], "k": a["k"],
                       "at": a["home"]})
    # 6) families: a well-fed married couple may have a baby
    for w in alive:
        if not w["alive"] or not is_woman(w) or w.get("spouse") is None:
            continue
        h = st["agents"][w["spouse"]]
        due = w.get("due")
        if due is None:
            if (h["alive"] and w["hunger"] < 1 and w["thirst"] < 1 and w["health"] >= 7 and day >= 3
                    and w.get("last_birth", -999) <= day - 90 and rnd.random() < 0.004):
                w["due"] = day + PREGNANCY_DAYS
                ev.append({"type": "pregnant", "score": 7 if _first(st, "pregnant") else 3, "who": [w["id"], h["id"]],
                           "k": w["k"], "at": w["home"]})
        elif day >= due:
            w["due"] = None
            w["last_birth"] = day
            g = rnd.choice("lp")
            used = {a["name"] for a in st["agents"]}
            pool = [n for n in BABY_NAMES[g] if n not in used] or [f"{BABY_NAMES[g][0]} {len(st['agents'])}"]
            baby = {"id": len(st["agents"]), "name": rnd.choice(pool), "g": g, "k": w["k"], "bayi": True,
                    "home": (w["home"][0] - 0.25, w["home"][1] + 0.3), "pos": w["home"], "alive": True, "health": 10.0,
                    "hunger": 0.0, "thirst": 0.0, "food": 1, "water": 1, "rajin": 0.5, "ramah": 0.5, "serakah": 0.2,
                    "berani": 0.5, "karisma": 0.3, "rep": 0.0, "shares": 0, "thefts": 0, "fetches": 0, "chased": 0,
                    "fought": False, "mother": w["id"], "father": w["spouse"], "born": day, "spouse": None}
            st["agents"].append(baby)
            ev.append({"type": "birth", "score": 9 if _first(st, "birth") else 6,
                       "who": [w["id"], w["spouse"], baby["id"]], "k": w["k"], "at": w["home"]})
    if st["tension"] > 12 and _first(st, "tension"):
        ev.append({"type": "tension", "score": 7, "who": [], "k": None, "at": MARKET})
    st["tension"] = max(0.0, st["tension"] * 0.97)
    for e in ev:
        e["day"] = day
    return acts, ev


def _canal_path(a, b, n=14):
    return [(a[0] + (b[0] - a[0]) * t / n, a[1] + (b[1] - a[1]) * t / n) for t in range(n + 1)]


def snapshot(st):
    return {
        "day": st["day"],
        "pop": {k: sum(1 for a in st["agents"] if a["alive"] and a["k"] == k) for k in KAMPUNG},
        "food": {k: round(sum(a["food"] for a in st["agents"] if a["alive"] and a["k"] == k)) for k in KAMPUNG},
        "water": {k: round(sum(a["water"] for a in st["agents"] if a["alive"] and a["k"] == k)
                           + (st["village_water"][k] if k == "sawah" else 0)) for k in KAMPUNG},
        "leader": dict(st["leader"]),
        "canal": min(1.0, st["canal"] / CANAL_LEN) if st["canal_started"] else None,
        "blocked": bool(st.get("canal_blocked")),
        "tension": round(st["tension"], 1),
        "rain": bool(st.get("rain_today")),
        "alive": [a["alive"] for a in st["agents"]],
    }


def run_episode(st, days=60, event=None):
    """Runs `days` days. Returns a record with per-day actions/snapshots and the event log."""
    log = []
    if event:
        apply_event(st, event, log)
    st["episode"] += 1
    start = st["day"]
    record = {"episode": st["episode"], "start_day": start + 1, "days": []}
    for _ in range(days):
        acts, ev = step_day(st)
        log += ev
        record["days"].append({"day": st["day"], "acts": {str(k): v for k, v in acts.items()},
                               "snap": snapshot(st)})
        st["fish_mult"] = min(1.0, st["fish_mult"] + 0.1)
        st["rice_mult"] = 1.0 + (st["rice_mult"] - 1.0) * 0.9
    record["log"] = log
    return record


def drama_score(record):
    seen = set()
    s = 0
    for e in record["log"]:
        if e["type"] not in seen:
            s += e["score"]
            seen.add(e["type"])
    return s


def name_of(st, i):
    return st["agents"][i]["name"] if i is not None else ""


def save(st, path):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(st, f, ensure_ascii=False)


def load(path):
    with open(path, encoding="utf-8") as f:
        st = json.load(f)
    st["world"]["height"] = [list(r) for r in st["world"]["height"]]
    if "canal_path" in st:
        st["canal_path"] = [tuple(p) for p in st["canal_path"]]
    return st


if __name__ == "__main__":
    import sys
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    st = new_season(seed)
    rec = run_episode(st, 60)
    print("drama", drama_score(rec))
    for e in rec["log"]:
        who = ", ".join(name_of(st, w) for w in e["who"] if w is not None)
        print(e["day"], e["type"], e.get("k"), who, e.get("n", ""))
    print(rec["days"][-1]["snap"])
