"""Parodi Pulau: two neighbours on the Semesta Sejengkal island make opposite choices, then a twist.

Each video: the setup, neighbour A's odd idea, neighbour B's sensible one, B's teasing message, the middle,
"tapi tunggu dulu..." and the twist, the result, then Mbah Wowo (the island's elder) sums it up in his
made-up language and the narrator translates.

A new story is written by Gemini for every upload when GEMINI_API_KEY is set (checked against the shapes this
engine can draw); otherwise, or when that fails, one comes from the hand-written bank data/tetangga.json.
Every story gets its own kampung (houses, colours, time of day) and weather, drawn in 2.5D.

    python tetangga.py --no-upload --silent            # sample without voice
    python tetangga.py --story semangka-kemarau --no-upload --silent
    python tetangga.py                                  # render + upload (needs YOUTUBE_TOKEN_JSON_SEMESTA)
"""
import argparse
import json
import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFilter

import adegan
import kampung  # noqa: F401  (adds the kampung, the villagers and the weather to adegan)
import mbahwowo as mw
import jadwal
import pembuka
import promosi
import pulau_render as pr

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(HERE, "tetangga_work")
STATE = os.path.join(HERE, "tetangga_state.json")
BANK = os.path.join(HERE, "data", "tetangga.json")
PRIVACY = os.environ.get("SEMESTA_PRIVACY") or "public"
W, H = 1080, 1920
ORANGE, INK = mw.ORANGE, mw.INK
JENIS = ["buka", "a", "b", "ejek", "tengah", "twist", "hasil"]
CUACA = ["", "malam", "angin", "badai", "banjir", "kemarau"]
RUPA = {"warga_a": "laki-laki, caping, baju oranye", "warga_b": "laki-laki, peci, baju biru",
        "warga_c": "perempuan, rambut disanggul, kebaya merah muda", "warga_d": "perempuan, kerudung hijau"}
SHIRT = {k: v["shirt"] for k, v in kampung.LOOK.items()}
BENDA = ("🍉 🪣 ⛏️ 🪁 🪢 🥥 🐔 🛶 🧱 🧂 🥘 🍩 🎣 🪱 🦀 🐸 🛏️ 🐟 🧊 🌱 🏺 💥 💧 🍌 🥚 🐭 🐐 🦆 🌴 🪵 🎈 🧺 "
         "🌽 🍚 🥭 🐚 ☂️ 🧹 🪜 🔦 🕯️ 📻 🍳 🧶 🐝 🦗 🐌 🌶️ 🍍 🥔 🎃 🏮 🪨 🛞").split()


def log(*a):
    print(*a, flush=True)


# ----------------------------------------------------------------------------
# Stories
# ----------------------------------------------------------------------------
def _props(lst):
    out = []
    for p in lst or []:
        ch, _, n = str(p).partition("*")
        if ch in BENDA:
            out.append(f"{ch}*{max(1, min(3, int(n)))}" if n.isdigit() else ch)
    return out[:3]


def check_story(s):
    """Returns a cleaned story, or raises ValueError when it does not fit what this engine can show."""
    a, b = s["a"], s["b"]
    for p in (a, b):
        if p.get("rupa") not in RUPA or not str(p.get("nama", "")).strip():
            raise ValueError("tokoh")
    if a["rupa"] == b["rupa"] or a["nama"] == b["nama"]:
        raise ValueError("tokoh kembar")
    beats = s["beats"]
    if [x.get("jenis") for x in beats] != JENIS:
        raise ValueError("urutan babak")
    for x in beats:
        x["cuaca"] = x.get("cuaca") if x.get("cuaca") in CUACA else ""
        x["kiri"], x["kanan"] = _props(x.get("kiri")), _props(x.get("kanan"))
        n = len(x["teks"].split())
        if not 6 <= n <= 34:
            raise ValueError(f"panjang teks {x['jenis']}: {n}")
    if not beats[5]["teks"].lower().startswith("tapi tunggu dulu"):
        raise ValueError("kejutan harus dibuka dengan 'Tapi tunggu dulu'")
    if not beats[3].get("pesan"):
        raise ValueError("pesan ejekan")
    beats[3]["pesan"] = beats[3]["pesan"][:90]
    m = s["mbah"]
    m["kunci"] = [k for k in m.get("kunci", []) if isinstance(k, str) and k.isalpha()][:2]
    if not m["kunci"] or not m.get("arti", "").startswith("Artinya:"):
        raise ValueError("mbah")
    if len(s["judul"]) > 60:
        raise ValueError("judul")
    if s.get("menang") not in ("a", "b", "seri"):
        s["menang"] = "a"                           # who comes out on top after the twist (the 3D version acts it)
    return s


PROMPT = """Kamu penulis cerita parodi lucu untuk YouTube Shorts berbahasa Indonesia, channel "Semesta Sejengkal".
Latarnya sebuah pulau kecil dengan kampung nelayan dan petani. Formatnya selalu sama:
dua tetangga menghadapi satu masalah yang sama, lalu mengambil keputusan yang BERLAWANAN. Tokoh A melakukan hal
yang kelihatan konyol dan absurd, tokoh B melakukan hal yang kelihatan masuk akal lalu mengejek A lewat pesan
singkat. Di tengah cerita B kelihatan menang. Lalu "Tapi tunggu dulu..." datang kejutan yang membalik keadaan,
dengan logika lucu yang tetap masuk akal. Naratornya konyol, nyolot, sarkas dan nggak sopan, kayak teman
nongkrong yang hobi nyinyir: suka nyela tokohnya ("Yanto. Tolong. Pakai otak."), heboh berlebihan, kadang pura-pura
sedih lebay atau ngamuk sendiri, dan sering komentar sendiri ("Ayamnya bingung. Kami juga."). Jangan kaku seperti
guru. Tetap tanpa kata kasar, makian, hinaan fisik, atau kata jorok.

Tulis SATU cerita BARU yang orisinal. Jangan memakai cerita yang sudah ada di bawah ini, jangan memakai sapi,
dan jangan memakai ide menulis nomor telepon di tubuh hewan.
Sudah dipakai: {used}

Aturan:
- Nama tokoh nama kampung Jawa sederhana (contoh: Yanto, Nanang, Bambang, Joko, Slamet, Darto, Paijo, Tarno untuk
  laki-laki; Sri, Wati, Ratna, Nining, Lastri, Yuni untuk perempuan). Rupa harus cocok dengan jenis kelaminnya.
  rupa yang tersedia: {rupa}
- Tanpa SARA, tanpa agama, tanpa politik, tanpa orang terkenal, tanpa merek. Tidak ada yang terluka atau mati,
  tidak ada hewan yang disakiti. Bencananya kecil dan lucu saja (hujan, angin, kemarau, air pasang).
- Setiap "teks" 12 sampai 28 kata, bahasa lisan santai, jelas, mudah dibacakan. Babak twist WAJIB diawali
  "Tapi tunggu dulu."
- "emosi" tiap babak boleh diisi salah satu cara narator membacakan: "nyolot" (menyindir), "ngamuk" (kesal
  lebay), "sedih" (sedih lebay), "heboh" (kaget dan girang), "bisik" (bocoran rahasia). Variasikan antar babak.
- "pesan" adalah isi pesan ejekan B ke A, maksimal 12 kata, boleh 1 emoji. Teks babak ejek ikut membacakannya.
- "cuaca" tiap babak pilih salah satu: "" (cerah), "malam", "angin", "badai", "banjir", "kemarau". Cuaca twist
  boleh berbeda supaya kejutannya terasa.
- "kiri" adalah benda milik A, "kanan" benda milik B, yang kelihatan di layar pada babak itu. Masing-masing 0-3,
  HANYA dari daftar emoji ini (boleh ditulis "🐟*3" untuk tiga): {benda}
- "mbah": Mbah Wowo, sesepuh pulau, menutup cerita. "kunci" 2 kata benda dari cerita (huruf saja). "arti" diawali
  "Artinya:", satu pelajaran yang lucu dan sedikit nyeleneh, maksimal 25 kata.
- "judul" maksimal 45 karakter, bikin penasaran, menyebut ide konyol A.
- "menang": siapa yang menang setelah kejutan, "a", "b", atau "seri" (sama-sama apes). Biasanya "a".

Jawab JSON saja dengan bentuk ini:
{{"id": "kata-kata-pendek", "judul": "...", "menang": "a", "a": {{"nama": "...", "rupa": "warga_a"}}, "b": {{"nama": "...", "rupa": "warga_b"}},
 "beats": [{{"jenis": "buka", "cuaca": "", "teks": "...", "emosi": "heboh", "kiri": [], "kanan": []}},
           {{"jenis": "a", ...}}, {{"jenis": "b", ...}}, {{"jenis": "ejek", ..., "pesan": "..."}},
           {{"jenis": "tengah", ...}}, {{"jenis": "twist", ...}}, {{"jenis": "hasil", ...}}],
 "mbah": {{"kunci": ["...", "..."], "arti": "Artinya: ..."}}}}

Contoh satu cerita yang bagus (JANGAN dipakai lagi, hanya contoh gaya):
{contoh}
"""


def write_story(state, bank, rnd):
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        return None
    import kokbeda
    used = [h.get("judul") for h in state.get("history", [])][-40:] + [s["judul"] for s in bank]
    prompt = PROMPT.format(used="; ".join(used), rupa=json.dumps(RUPA, ensure_ascii=False), benda=" ".join(BENDA),
                           contoh=json.dumps(rnd.choice(bank), ensure_ascii=False))
    laris = _laris()
    if laris:
        # belajar.py lists the parodies most people watched; Gemini learns the kind of idea, not the story
        prompt += ("\nJudul parodi kita yang paling banyak ditonton sejauh ini: " + "; ".join(laris) +
                   ". Pelajari jenis ide dan kekonyolannya yang disukai penonton, tapi jangan mengulang ceritanya.\n")
    for attempt in range(3):
        try:
            s = check_story(kokbeda.gemini(prompt, key, temperature=1.0))
            s["id"] = "ai-" + "".join(c for c in s.get("id", "cerita").lower() if c.isalnum() or c == "-")[:40]
            s["sumber"] = "gemini"
            return s
        except Exception as e:                      # bad shape or Gemini down: try again, then use the bank
            log(f"(info) cerita Gemini ditolak ({attempt + 1}/3): {e}")
    return None


def _laris():
    try:
        with open(os.path.join(HERE, "belajar.json"), encoding="utf-8") as f:
            return [str(j)[:60] for j in (json.load(f).get("parodi_laris") or [])][:3]
    except (OSError, ValueError):
        return []


def pick_story(state, bank, rnd):
    used = set(state.get("used", []))
    left = [s for s in bank if s["id"] not in used]
    if not left:
        state["used"], left = [], list(bank)
    return rnd.choice(left)


GAYA = {"buka": "heboh", "b": "nyolot", "ejek": "nyolot", "tengah": "sedih", "twist": "heboh", "hasil": "nyolot"}


def _mood(beat):
    """How the narrator reads a beat: the story's own "emosi" if it has one, else a default per beat."""
    import semesta_voice
    return semesta_voice.mood_of(beat, GAYA.get(beat.get("jenis"), "lucu"))


def build_script(story, seed):
    r = random.Random(seed)
    sc = []
    for i, bt in enumerate(story["beats"]):
        sc.append({"type": "hook" if i == 0 else ("reveal" if bt["jenis"] == "hasil" else "station"),
                   "who": "narator", "mood": _mood(bt), "narration": bt["teks"], "beat": i})
    m = story["mbah"]
    sc.append({"type": "station", "who": "mbah", "mood": "mbah", "narration": mw.gibberish(r, m["kunci"]),
               "keys": m["kunci"], "beat": "mbah"})
    a, b = story["a"]["nama"], story["b"]["nama"]
    sc.append({"type": "outro", "who": "narator", "mood": "lucu", "keys": m["kunci"], "beat": "outro",
               "narration": f"{m['arti']} Ngaku deh, kamu tim {a} atau tim {b}? Tulis di komentar, jangan cuma nonton."})
    return sc


# ----------------------------------------------------------------------------
# Overlays
# ----------------------------------------------------------------------------
def header(img, story, small=False):
    d = ImageDraw.Draw(img)
    f1 = pr.font(30, "Bold", False)
    label = "PARODI PULAU"
    w = d.textlength(label, font=f1) + 70
    d.rounded_rectangle((60, 70, 60 + w, 122), radius=26, fill=(255, 255, 255, 235))
    d.ellipse((80, 87, 98, 105), fill=ORANGE)
    d.text((110, 78), label, font=f1, fill=INK)
    if small:
        return 140
    fnt = mw.fred(70)
    lines = mw.wrap(d, story["judul"].split(), fnt, 960)
    y = 140
    for ln in lines[:2]:
        s = " ".join(ln)
        d.text((64, y + 4), s, font=fnt, fill=(0, 0, 0, 110))
        d.text((60, y), s, font=fnt, fill=(255, 246, 226))
        y += 82
    # A vs B
    f2 = pr.font(38, "Bold")
    x = 62
    for k, p in enumerate((story["a"], story["b"])):
        if k:
            d.text((x, y + 8), "vs", font=f2, fill=(255, 214, 150))
            x += d.textlength("vs ", font=f2) + 6
        d.ellipse((x, y + 16, x + 30, y + 46), fill=SHIRT[p["rupa"]], outline=(255, 255, 255), width=3)
        x += 40
        d.text((x, y + 8), p["nama"], font=f2, fill=(255, 255, 255))
        x += d.textlength(p["nama"] + " ", font=f2) + 8
    return y + 70


def caption(img, text, words, t, y0):
    """The narration, words lighting up as they are said."""
    d = ImageDraw.Draw(img)
    fnt = pr.font(50, "Bold")
    ws = text.split()
    lines = mw.wrap(d, ws, fnt, 900)
    lh = 64
    spoken = sum(1 for _, s, _ in words if s <= t)
    k = 0
    for i, ln in enumerate(lines):
        tw = d.textlength(" ".join(ln), font=fnt)
        x = W / 2 - tw / 2
        y = y0 + i * lh
        for w in ln:
            said = k < spoken
            col = (255, 220, 90) if k == spoken - 1 else ((255, 255, 255) if said else (255, 255, 255, 120))
            for ox, oy in ((-3, 0), (3, 0), (0, -3), (0, 3), (3, 4)):
                d.text((x + ox, y + oy), w, font=fnt, fill=(20, 14, 20, 200 if said else 90))
            d.text((x, y), w, font=fnt, fill=col)
            x += d.textlength(w + " ", font=fnt)
            k += 1


def name_tag(img, name, x, y, col):
    d = ImageDraw.Draw(img)
    f = pr.font(34, "Bold")
    tw = d.textlength(name, font=f)
    d.rounded_rectangle((x - tw / 2 - 20, y - 50, x + tw / 2 + 20, y), radius=25, fill=(255, 255, 255, 235))
    d.ellipse((x - tw / 2 - 8, y - 32, x - tw / 2 + 6, y - 18), fill=col)
    d.text((x - tw / 2 + 12, y - 45), name, font=f, fill=INK)
    d.polygon((x - 12, y - 2, x + 12, y - 2, x, y + 14), fill=(255, 255, 255, 235))


def phone(img, sender, col, text, lt, y0):
    """B's teasing message, sliding in like a chat notification."""
    u = min(1.0, lt / 0.35)
    off = (1 - (1 - (1 - u) ** 3)) * -260
    d = ImageDraw.Draw(img)
    x0, x1 = 70, W - 70
    fnt = pr.font(46, "Bold")
    words = text.split()
    emo = []
    while words and not any(c.isalnum() for c in words[-1]) and any(ord(c) > 0x2000 for c in words[-1]):
        emo = [words.pop()] + emo
    emo = [c for w in emo for c in _emoji_split(w)]
    lines = mw.wrap(d, words, fnt, 720 - 64 * bool(emo))
    bh = 150 + len(lines) * 60
    y = y0 + off
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((x0 + 6, y + 14, x1 + 6, y + bh + 14), radius=40, fill=(0, 0, 0, 90))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((x0, y, x1, y + bh), radius=40, fill=(250, 250, 252, 248))
    d.ellipse((x0 + 30, y + 26, x0 + 100, y + 96), fill=col)
    fi = pr.font(40, "Bold", False)
    ini = sender[0].upper()
    d.text((x0 + 65 - d.textlength(ini, font=fi) / 2, y + 36), ini, font=fi, fill=(255, 255, 255))
    d.text((x0 + 122, y + 30), sender, font=pr.font(38, "Bold"), fill=INK)
    d.text((x0 + 122, y + 74), "pesan baru · barusan", font=pr.font(26, "Regular", False), fill=(130, 126, 130))
    by = y + 120
    tw = max(d.textlength(" ".join(ln), font=fnt) for ln in lines) + (64 if emo else 0)
    d.rounded_rectangle((x0 + 30, by, x0 + 30 + tw + 50, by + len(lines) * 60 + 26), radius=28, fill=(214, 244, 206))
    for i, ln in enumerate(lines):
        d.text((x0 + 55, by + 12 + i * 60), " ".join(ln), font=fnt, fill=INK)
    if emo:                                         # the text font has no emoji: paste them as pictures
        ex = x0 + 55 + d.textlength(" ".join(lines[-1]) + " ", font=fnt)
        for ch in emo:
            im = pr.emoji(ch, 52)
            if im is not None:
                img.alpha_composite(im, (int(ex), int(by + 14 + (len(lines) - 1) * 60)))
                ex += 58
    return y + bh


def _emoji_split(w):
    """'🐸🎤' -> ['🐸', '🎤'] (keeps variation selectors with their emoji)."""
    out = []
    for c in w:
        if out and (c in "\ufe0f\u200d" or out[-1].endswith("\u200d")):
            out[-1] += c
        else:
            out.append(c)
    return out


def tunggu(img, lt):
    """'TAPI TUNGGU DULU...' stamped on the screen at the twist."""
    if lt > 1.8:
        return
    d = ImageDraw.Draw(img)
    s = mw.ease_pop(lt / 0.3)
    fnt = mw.fred(int(96 * s))
    txt = "TAPI TUNGGU DULU..."
    tw = d.textlength(txt, font=fnt)
    jx = math.sin(lt * 60) * 8 * max(0, 1 - lt / 0.6)
    y = 760
    a = 255 if lt < 1.4 else int(255 * (1.8 - lt) / 0.4)
    d.rounded_rectangle((W / 2 - tw / 2 - 40 + jx, y - 20, W / 2 + tw / 2 + 40 + jx, y + 120 * s), radius=30,
                        fill=(220, 40, 50, int(a * 0.92)))
    d.text((W / 2 - tw / 2 + jx, y), txt, font=fnt, fill=(255, 255, 255, a))


# ----------------------------------------------------------------------------
# Video
# ----------------------------------------------------------------------------
class Video:
    def __init__(self, story, scenes, timeline, envelope, fps, seed=0):
        self.st, self.sc, self.tl, self.env, self.fps = story, scenes, timeline, envelope, fps
        self.seed = seed
        self.place = seed * 7 + 11
        self.cache = {}
        self.last, self.key, self.prev, self.cut = None, None, None, 0.0

    # which shot is on screen: each line is cut into shots of about 3 seconds
    def plan(self, idx):
        sc, tl = self.sc[idx], self.tl[idx]
        n = max(1, min(4, round(tl["dur"] / 3.0)))
        j = sc["beat"]
        if j == "mbah":
            order = [("lebar", "mbah"), ("dekat", "mbah")]
        elif j == "outro":
            order = [("lebar", "mbah")]
        else:
            kind = JENIS[j]
            order = {"buka": [("lebar", None), ("dekat", "a"), ("dekat", "b")],
                     "a": [("dekat", "a"), ("lebar", None), ("dekat", "a")],
                     "b": [("dekat", "b"), ("lebar", None), ("dekat", "b")],
                     "ejek": [("dekat", "b"), ("dekat", "a")],
                     "tengah": [("lebar", None), ("dekat", "b"), ("dekat", "a")],
                     "twist": [("lebar", None), ("dekat", "b"), ("dekat", "a")],
                     "hasil": [("dekat", "a"), ("dekat", "b"), ("lebar", None)]}[kind]
            if kind == "twist" and self.st["beats"][j]["kanan"] and not self.st["beats"][j]["kiri"]:
                order = [("lebar", None), ("dekat", "b"), ("lebar", None)]
        segs = [order[k % len(order)] for k in range(n)]
        if j == "outro":
            segs = [order[0]]
        return segs, n if j != "outro" else 1

    def beat_of(self, idx):
        j = self.sc[idx]["beat"]
        if isinstance(j, int):
            return self.st["beats"][j]
        return self.st["beats"][-1]

    def spec(self, idx, shot, focus):
        bt = self.beat_of(idx)
        A, B = self.st["a"], self.st["b"]
        lat = "kampung" + ("." + bt["cuaca"] if bt["cuaca"] else "")
        em = lambda lst: [f"emoji:{p}" for p in lst]                     # noqa: E731
        if focus == "mbah":
            ak = ["mbah", f"{A['rupa']}@kiri", f"{B['rupa']}@kanan"] if shot == "lebar" else ["mbah"]
        elif shot == "lebar":
            ak = ([f"{A['rupa']}@kiri"] + [p + "@kiri" for p in em(bt["kiri"])] +
                  [f"{B['rupa']}@kanan"] + [p + "@kanan" for p in em(bt["kanan"])])
        else:
            who = A if focus == "a" else B
            ak = [who["rupa"]] + em(bt["kiri"] if focus == "a" else bt["kanan"])
        return {"latar": lat, "aktor": ak, "tempat": self.place}

    def shot(self, idx, k, shot, focus, dur):
        key = (idx, k)
        if key not in self.cache:
            seed = self.seed * 1000 + idx * 17 + k * 5 + 3
            self.cache[key] = adegan.Scene(self.spec(idx, shot, focus), seed, shot, dur)
            for old in list(self.cache):
                if old < (idx - 1, 0):
                    del self.cache[old]
        return self.cache[key]

    def frame(self, t, words):
        idx = 0
        for i, tl in enumerate(self.tl):
            if t >= tl["start"]:
                idx = i
        sc, tl = self.sc[idx], self.tl[idx]
        lt = t - tl["start"]
        segs, n = self.plan(idx)
        seg_len = tl["dur"] / n
        k = min(n - 1, int(lt / seg_len))
        shot, focus = segs[k]
        st = lt - k * seg_len
        scene = self.shot(idx, k, shot, focus, seg_len)
        img = self.lens(scene.frame(st), t, idx, k, shot, focus, st, seg_len)
        f = int(t * self.fps)
        amp = self.env[f] if f < len(self.env) else 0.0
        self.overlay(img, idx, sc, tl, t, lt, st, scene, shot, focus, amp)
        mw.brand(img)
        out = img.convert("RGB")
        key = (idx, k)
        if key != self.key:
            self.prev, self.key, self.cut = self.last, key, t
            self.cut_beat = self.prev is not None and key[0] != (self.prev_key[0] if self.prev_key else key[0])
            self.prev_key = key
        if self.prev is not None and t - self.cut < self.CUT:
            out = self.cut_fx(self.prev, out, (t - self.cut) / self.CUT)
        self.last = out
        return out

    # hooks for subclasses: a lens on the scene before captions, and the cut between shots
    CUT = 0.22
    prev_key = None
    cut_beat = False

    def lens(self, img, t, idx, k, shot, focus, st, dur):
        return img

    def cut_fx(self, prev, cur, u):
        return Image.blend(prev, cur, u)

    def overlay(self, img, idx, sc, tl, t, lt, st, scene, shot, focus, amp):
        A, B = self.st["a"], self.st["b"]
        mw.shade_band(img, top=True)
        if sc["beat"] == "mbah":
            header(img, self.st, small=True)
            pos = scene.screen_of("mbah", st)
            mouth = (pos[0] + 40, pos[1] - pos[2] * 0.62) if pos else (W / 2, 1300)
            shown = sum(1 for _, s, _ in tl["words"] if s <= t) + 1
            mw.bubble(img, sc["narration"], sc["keys"], shown, mw.ease_pop(lt / 0.35), mouth, 120)
            return
        if sc["beat"] == "outro":
            header(img, self.st, small=True)
            mw.shade_band(img, top=False)
            mw.arti_card(img, sc["narration"], sc["keys"], tl["words"], t, min(1.0, lt / 0.3), "ARTINYA")
            mw.mbah_inset(img, 0.0, "closed", None, W - 175, 300, 220, 6 * math.sin(t * 3))
            self.team_chips(img, lt)
            return
        y = header(img, self.st, small=JENIS[sc["beat"]] == "ejek")
        if shot == "lebar":
            for p, kind in ((A, A["rupa"]), (B, B["rupa"])):
                pos = scene.screen_of(kind, st)
                if pos and 80 < pos[0] < W - 80:
                    name_tag(img, p["nama"], pos[0], pos[1] - pos[2] * 0.98, SHIRT[kind])
        elif focus in ("a", "b"):
            p = A if focus == "a" else B
            pos = scene.screen_of(p["rupa"], st)
            if pos:
                name_tag(img, p["nama"], pos[0], pos[1] - pos[2] * 0.98, SHIRT[p["rupa"]])
        bt = self.st["beats"][sc["beat"]]
        if bt["jenis"] == "ejek":
            y = phone(img, B["nama"], SHIRT[B["rupa"]], bt["pesan"], lt, 170) + 30
            caption(img, sc["narration"], tl["words"], t, y)
            return
        if bt["jenis"] == "twist":
            tunggu(img, lt)
            if lt < 1.0:
                return
        caption(img, sc["narration"], tl["words"], t, y + 10)

    def team_chips(self, img, lt):
        d = ImageDraw.Draw(img)
        f = mw.fred(50)
        y = 600
        for k, p in enumerate((self.st["a"], self.st["b"])):
            s = mw.ease_pop((lt - 0.4 - k * 0.25) / 0.35) if lt > 0.4 + k * 0.25 else 0
            if s <= 0:
                continue
            txt = f"TIM {p['nama'].upper()}"
            tw = d.textlength(txt, font=f)
            cx = W * (0.28 if k == 0 else 0.72)
            col = SHIRT[p["rupa"]]
            d.rounded_rectangle((cx - tw / 2 - 30, y, cx + tw / 2 + 30, y + 84 * s), radius=42, fill=col,
                                outline=(255, 255, 255), width=6)
            d.text((cx - tw / 2, y + 14), txt, font=f, fill=(255, 255, 255))
        if lt > 0.65:
            d.text((W / 2 - d.textlength("vs", font=f) / 2, y + 14), "vs", font=f, fill=(255, 246, 226))


# ----------------------------------------------------------------------------
# Run
# ----------------------------------------------------------------------------
def upload(yt, video, story):
    from googleapiclient.http import MediaFileUpload
    a, b = story["a"]["nama"], story["b"]["nama"]
    title = promosi.judul_parodi(story, len(story["id"]) + int(os.environ.get("GITHUB_RUN_NUMBER", "0")))
    desc = (f"{a} dan {b} tetanggaan di Pulau Semesta Sejengkal. Masalahnya sama, keputusannya berlawanan. "
            f"Lalu... tapi tunggu dulu.\n\nKamu tim {a} atau tim {b}? Tulis di komentar.\n\n"
            "Cerita ini parodi rekaan, tokoh dan kejadiannya fiksi.\n\n"
            "#parodi #ceritalucu #shorts #semestasejengkal #mbahwowo")
    req = yt.videos().insert(
        part="snippet,status",
        body={"snippet": {"title": title, "description": desc[:4900],
                          "tags": ["parodi", "cerita lucu", "tetangga", "mbah wowo", "semesta sejengkal", "animasi"],
                          "categoryId": "23", "defaultLanguage": "id", "defaultAudioLanguage": "id"},
              "status": jadwal.status(PRIVACY)},
        media_body=MediaFileUpload(video, chunksize=-1, resumable=True, mimetype="video/mp4"))
    resp = None
    while resp is None:
        _, resp = req.next_chunk()
    vid = resp.get("id")
    log(f"Upload sukses: https://youtu.be/{vid} | {title}")
    return vid


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--silent", action="store_true", help="no TTS voice (sample)")
    ap.add_argument("--no-upload", action="store_true")
    ap.add_argument("--story", default=None, help="story id from the bank")
    ap.add_argument("--bank-only", action="store_true", help="do not ask Gemini for a new story")
    ap.add_argument("--fps", type=int, default=int(os.environ.get("SEMESTA_FPS", "30")))
    ap.add_argument("--out", default=None)
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()

    token = os.environ.get("YOUTUBE_TOKEN_JSON_SEMESTA", "").strip()
    if not args.no_upload and not token:
        log("(info) Secret YOUTUBE_TOKEN_JSON_SEMESTA belum diisi, upload dilewati.")
        return 0
    bank = [check_story(s) for s in json.load(open(BANK, encoding="utf-8"))]
    state = json.load(open(STATE, encoding="utf-8")) if os.path.exists(STATE) else {"used": [], "n": 0}
    n = state.get("n", 0)
    rnd = random.Random(n * 7919 + 29 + args.seed)
    story = None
    if args.story:
        story = next(s for s in bank if s["id"] == args.story)
    elif not args.bank_only:
        story = write_story(state, bank, rnd)
    if story is None:
        story = pick_story(state, bank, rnd)
    log("cerita:", story["id"], "|", story["judul"], "|", story.get("sumber", "bank"))
    scenes = build_script(story, n * 31 + len(story["id"]))
    for sc in scenes:
        log(f"[{sc['who']}] {sc['narration']}")

    import kokbeda
    import semesta_voice
    from audio_fx import wav_envelope, words_envelope
    os.makedirs(WORK, exist_ok=True)
    kokbeda.MOODS.update({"mbah": ("-12%", "-14Hz"), "lucu": ("+8%", "+2Hz")})
    semesta_voice.install(kokbeda)
    data = {"object": "tetangga", "scenes": scenes}
    timeline, voice, mix, total = semesta_voice.build_audio(kokbeda, data, WORK, silent=args.silent)
    words = [w for tl in timeline for w in tl["words"]]
    nf = int((total + 0.3) * args.fps) + 1
    env = words_envelope(words, args.fps, nf) if args.silent else wav_envelope(voice, args.fps, nf)
    out = args.out or os.path.join(WORK, f"tetangga_{story['id']}.mp4")
    vid = Video(story, scenes, timeline, env, args.fps, seed=n * 7 + args.seed)
    peek = Video(story, scenes, timeline, env, args.fps, seed=n * 7 + args.seed)
    twist = next(i for i, sc in enumerate(scenes) if sc["beat"] == JENIS.index("twist"))
    hook = "Siapa yang ketawa terakhir? 😱"
    show = pembuka.Teaser(vid, peek, timeline[twist]["start"] + 0.2, hook)
    mix = pembuka.audio(mix, WORK)
    pr.render_video(show, words, total + pembuka.T0 + 0.3, out, fps=args.fps, audio=mix, log=log)
    log("video:", out)
    if args.no_upload:
        return 0
    from yt_auth import youtube_client
    yt = youtube_client(token, log=log)
    vid_id = upload(yt, out, story)
    jadwal.tandai("parodi")
    promosi.parodi(yt, vid_id, vid, story, n, WORK)
    if story.get("sumber") != "gemini":
        state.setdefault("used", []).append(story["id"])
    state["n"] = n + 1
    state.setdefault("history", []).append({"id": story["id"], "judul": story["judul"], "video_id": vid_id})
    with open(STATE, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
