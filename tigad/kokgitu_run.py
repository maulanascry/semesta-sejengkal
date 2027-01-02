"""The 3D "Kok Gitu?" video, step by step (each step is its own GitHub Actions job).

    python tigad/kokgitu_run.py suara  DIR [--story ID] [--silent] [--auto]             narrator + word timings -> DIR
    blender ... -P tigad/kokgitu3d.py -- DIR/waktu.json FRAMES 720 1280 dariA-B         (render, in chunks)
    python tigad/kokgitu_run.py gabung DIR FRAMES OUT.mp4                               captions + sound -> mp4
    python tigad/kokgitu_run.py unggah DIR OUT.mp4                                      YouTube (private + publishAt)

The pictures cut on spoken words, so the word times travel with the timing file ("kata").
"""
import argparse
import glob
import hashlib
import json
import math
import os
import shutil
import subprocess
import sys
import wave

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)

FPS = 24
SR = 44100
BANK = os.path.join(ROOT, "data", "kokgitu.json")
SIMPAN = os.environ.get("SEMESTA_REKAMAN") or os.path.join(ROOT, "rekaman")      # finished Gemini takes
STATE = os.path.join(ROOT, "kokgitu_state.json")


def log(*a):
    print(*a, flush=True)


def bersih(w):
    return "".join(ch for ch in w.lower() if ch.isalnum())


def baca(path, kosong):
    if not os.path.exists(path):
        return kosong
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def cerita(sid):
    return next(s for s in baca(BANK, []) if s["id"] == sid)


def _keluar(**kv):
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            f.write("".join(f"{k}={v}\n" for k, v in kv.items()))


# --- the narrator --------------------------------------------------------------------------------------
JEDA = 0.12              # air between two takes


def celah(path):
    """Silent gaps in a take: [(start, end), ...] in seconds."""
    import numpy as np
    with wave.open(path, "rb") as w:
        a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32).reshape(-1, w.getnchannels())[:, 0]
        sr = w.getframerate()
    hop = int(sr * 0.01)
    a = a[:len(a) // hop * hop].reshape(-1, hop)
    rms = np.sqrt((a ** 2).mean(1) + 1)
    sunyi = rms < max(60.0, np.percentile(rms, 95) * 0.045)
    out, i = [], 0
    while i < len(sunyi):
        if sunyi[i]:
            j = i
            while j < len(sunyi) and sunyi[j]:
                j += 1
            if j - i >= 7 and i > 0:
                out.append((i * 0.01, j * 0.01))
            i = j
        i += 1
    return out


def paskan(kata, gaps, dur, mood=""):
    """Gemini gives no word times. Pair the full stops and commas with the real pauses of the take, all at once
    (the pairing whose speaking speed stays the most even wins), then spread the words between them by length, so
    cuts and captions land on the word."""
    seru = {"jebak": "brak", "jebak2": "meong", "jebak3": "lho"}.get(mood)      # the shouted word is held much longer
    bobot = [(len(bersih(w)) + 2.0) * (2.6 if w.lower().strip(".,!?") == seru else 1) for w in kata]
    n = len(kata)
    bicara = lambda t0, t1: (t1 - t0) - sum(min(b, t1) - max(a, t0) for a, b in gaps if b > t0 and a < t1)
    laju = max(0.02, bicara(0.0, dur) / sum(bobot))          # seconds per unit of text
    titik = [(-1, None)] + [(i, w[-1]) for i, w in enumerate(kata[:-1]) if w[-1] in ".,!?"] + [(n - 1, None)]
    jeda = [(0.0, 0.0)] + [(a, b) for a, b in gaps if a > 0.05 and b < dur - 0.05] + [(dur, dur)]
    best = {(0, 0): (0.0, None)}
    for p in range(1, len(titik)):
        for g in range(1, len(jeda)):
            if (p == len(titik) - 1) != (g == len(jeda) - 1):
                continue
            for p0 in range(p):
                for g0 in range(g):
                    if (p0, g0) not in best:
                        continue
                    mau = laju * sum(bobot[titik[p0][0] + 1:titik[p][0] + 1])
                    ada = bicara(jeda[g0][1], jeda[g][0])
                    if ada < 0.35 * mau:
                        continue
                    biaya = best[p0, g0][0] + (ada - mau) ** 2 / (0.03 + 0.25 * mau)
                    biaya += sum(0.12 if titik[q][1] == "," else 0.3 for q in range(p0 + 1, p))      # a stop with no pause
                    biaya += sum(2.2 * max(0.0, jeda[h][1] - jeda[h][0] - 0.06) for h in range(g0 + 1, g))    # a pause with no stop
                    if (p, g) not in best or biaya < best[p, g][0]:
                        best[p, g] = (biaya, (p0, g0))
    k = (len(titik) - 1, len(jeda) - 1)
    if k not in best:                                        # nothing fits: plain spreading
        jalan = [(0, 0), k]
    else:
        jalan = [k]
        while best[jalan[0]][1] is not None:
            jalan.insert(0, best[jalan[0]][1])
    out = []
    for (p0, g0), (p, g) in zip(jalan, jalan[1:]):
        i0, i1, t, t1 = titik[p0][0] + 1, titik[p][0] + 1, jeda[g0][1], jeda[g][0]
        tot = sum(bobot[i0:i1])
        for w, b in zip(kata[i0:i1], bobot[i0:i1]):
            d_ = (t1 - jeda[g0][1]) * b / tot
            out.append((w, t, t + d_ * 0.95))
            t += d_
    return out


def rekam(st, kerja, diam=False):
    """Record the story in a few takes (story["rekam"]: [[beat, beat], mood]) and join them.
    Few takes, because the free Gemini voice allows only about ten a day per model; and a take of two or
    three lines keeps its flow, where single lines each start cold."""
    import kokbeda
    import semesta_voice
    semesta_voice.STYLE["jebak"] = ("Say this in Indonesian like a sly storyteller: a tense, juicy whisper at first, "
                                    "then a sudden loud, shocked shout from the word Brak, fast, very expressive")
    semesta_voice.STYLE["jebak2"] = semesta_voice.STYLE["jebak"].replace("the word Brak", "the word Meong")
    semesta_voice.STYLE["jebak3"] = semesta_voice.STYLE["jebak"].replace("the word Brak", "the word Lho")
    for m in ("jebak2", "jebak3"):
        kokbeda.MOODS.setdefault(m, ("+6%", "+0Hz"))
    kokbeda.MOODS.setdefault("jebak", ("+6%", "+0Hz"))
    kokbeda.MOODS.setdefault("lucu", ("+10%", "+2Hz"))
    semesta_voice.install(kokbeda)
    gemini = getattr(kokbeda, "_semesta_state", {"ok": False})
    ambil = st.get("rekam") or [[[i], semesta_voice.mood_of(b)] for i, b in enumerate(st["beats"])]
    for coba in range(2):
        try:
            hasil, bagian, t = {}, [], 0.0
            for k, (beats, mood) in enumerate(ambil):
                teks = " ".join(st["beats"][i]["teks"] for i in beats)
                wav = os.path.join(kerja, f"v{k}.wav")
                if diam:
                    rough, dur = kokbeda.silent_timing(teks)
                    tulis_wav(wav, [0.0] * int(dur * SR))
                else:
                    mp3 = os.path.join(kerja, f"v{k}.mp3")
                    jadi = os.path.join(SIMPAN, hashlib.md5((mood + teks).encode()).hexdigest()[:12] + ".mp3")
                    if gemini["ok"] and os.path.exists(jadi):      # recorded by an earlier run: spend no quota
                        log("  pakai rekaman yang sudah ada:", teks[:50])
                        shutil.copy(jadi, mp3)
                        rough = []
                    else:
                        rough = kokbeda.synthesize(teks, mp3, mood)
                        if gemini["ok"]:
                            os.makedirs(SIMPAN, exist_ok=True)
                            shutil.copy(mp3, jadi)
                    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", mp3, "-af", f"atempo={st.get('tempo', 1.0)}",
                                    "-ar", str(SR), "-ac", "1", wav], check=True)
                    rough = [(w, a / st.get("tempo", 1.0), b / st.get("tempo", 1.0)) for w, a, b in rough]
                    dur = kokbeda.duration(wav)
                if not diam and gemini["ok"]:
                    kata = paskan(teks.split(), celah(wav), dur, mood)
                elif not diam:
                    kata = kokbeda.align(teks, rough, dur)
                else:
                    kata = rough
                j = 0
                for i in beats:
                    n = len(st["beats"][i]["teks"].split())
                    hasil[i] = [(w, t + a, t + b) for w, a, b in kata[j:j + n]]
                    j += n
                bagian.append(wav)
                t += dur + JEDA
            break
        except semesta_voice._Restart:
            log("ulang semua baris dengan suara cadangan")
    segs, kata = [], []
    for i in range(len(st["beats"])):
        a = 0.0 if i == 0 else hasil[i][0][1] - 0.03
        b = t if i + 1 == len(st["beats"]) else hasil[i + 1][0][1] - 0.03
        segs.append({"seg": i, "text": st["beats"][i]["teks"], "start": round(a, 3), "end": round(b, 3)})
        kata += [[w, round(x, 3), round(y, 3)] for w, x, y in hasil[i]]
    voice = os.path.join(kerja, "voice.wav")
    inp = [x for p in bagian for x in ("-i", p)]
    f = "".join(f"[{k}:a]apad=pad_dur={JEDA}[a{k}];" for k in range(len(bagian)))
    f += "".join(f"[a{k}]" for k in range(len(bagian))) + f"concat=n={len(bagian)}:v=0:a=1[o]"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *inp, "-filter_complex", f, "-map", "[o]", "-ar", str(SR), "-ac", "2",
                    voice], check=True)
    dari = "diam" if diam else "gemini" if gemini["ok"] else "cadangan"
    return segs, kata, voice, t, dari


def suara(args):
    state = baca(STATE, {"used": []})
    sid = args.story
    if not sid:
        sisa = [s["id"] for s in baca(BANK, []) if s.get("siap") and s["id"] not in state["used"]]
        if not sisa:                                 # a scheduled run never reposts a story
            log("(info) Semua cerita Kok Gitu sudah tayang, slot ini dilewati.")
            _keluar(skip=1)
            return
        sid = sisa[0]
    st = cerita(sid)
    log("cerita:", st["id"], "|", st["judul"])
    kerja = os.path.join(args.dir, "kerja")
    os.makedirs(kerja, exist_ok=True)
    segs, kata, voice, total, dari = rekam(st, kerja, args.silent)
    log("suara:", dari)
    timing = {"fps": FPS, "story": sid, "segs": segs, "total": round(total + 0.05, 3), "kata": kata, "suara": dari}
    with open(os.path.join(args.dir, "waktu.json"), "w", encoding="utf-8") as f:
        json.dump(timing, f, ensure_ascii=False, indent=1)
    shutil.copy(voice, os.path.join(args.dir, "suara.wav"))
    shutil.rmtree(kerja, ignore_errors=True)
    n = 1 + round(timing["total"] * FPS)
    for s in segs:
        log(f"  {s['seg']}: {s['start']:.2f}-{s['end']:.2f}  {s['text'][:60]}")
    log(f"total {timing['total']:.1f} s, {n} frame")
    _keluar(frames=n, story=sid, skip=0)


# --- when things happen ------------------------------------------------------------------------------
def saat(timing, cue):
    """Seconds of a cue: a word in a line ("kata", its "ke"-th time) or a fraction of the line ("u")."""
    s = timing["segs"][cue["seg"]]
    if "kata" in cue:
        n = 0
        for w, a, _ in timing["kata"]:
            if s["start"] - 0.05 <= a < s["end"] and bersih(w) == bersih(cue["kata"]):
                n += 1
                if n == cue.get("ke", 1):
                    return a + cue.get("geser", 0)
        raise KeyError(cue)
    return s["start"] + (s["end"] - s["start"]) * cue.get("u", 0) + cue.get("geser", 0)


# --- pictures over the 3D ----------------------------------------------------------------------------
def _tempel_teks(img, xy, text, f, fill, sw, rot=0, skala=1.0):
    """Stroked text centred on xy, optionally tilted."""
    from PIL import Image, ImageDraw
    import tempel
    w = int(ImageDraw.Draw(img).textlength(text, font=f)) + sw * 4
    h = int(f.size * 1.6)
    t = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    tempel.stroke_text(ImageDraw.Draw(t), (sw * 2, h * 0.18), text, f, fill, sw)
    if skala != 1.0:
        t = t.resize((max(1, int(w * skala)), max(1, int(h * skala))), Image.LANCZOS)
    if rot:
        t = t.rotate(rot, expand=True, resample=Image.BICUBIC)
    img.alpha_composite(t, (max(0, int(xy[0] - t.width / 2)), max(0, int(xy[1] - t.height / 2))))


def _muat(d, text, besar, lebar):
    import tempel
    while d.textlength(text, font=tempel.font(besar)) > lebar:
        besar -= 4
    return tempel.font(besar)


def pop(t, lama=0.16):
    """A quick overshoot from 0.82 to 1 in `lama` seconds."""
    x = max(0.0, min(1.0, t / lama))
    return 1.0 if x >= 1 else 0.82 + 0.18 * x + 0.16 * math.sin(x * math.pi)


def gambar_judul(img, baris, t):
    """The hook, readable in the first frame: no fade-in, gone after 2.6 s."""
    from PIL import ImageDraw
    import tempel
    d = ImageDraw.Draw(img)
    y = 250 if t < 2.4 else 250 - 1600 * (t - 2.4)
    for i, (b, besar, col) in enumerate(((baris[0], 104, (255, 255, 255)), (baris[1], 128, tempel.YEL))):
        _tempel_teks(img, (tempel.W / 2, y + 122 * i), b, _muat(d, b, besar, 940), col, 13, rot=2 if i else -1)


def teks_kata(img, t, groups, kunci):
    """Two or three words at a time, big; each word bumps as it is said and the key words turn yellow."""
    from PIL import ImageDraw
    import tempel
    d = ImageDraw.Draw(img)
    for g in groups:
        if not g["a"] <= t < g["b"]:
            continue
        f = _muat(d, " ".join(w for w, _, _ in g["w"]), 92, 900)
        lebar = [d.textlength(w, font=f) * (1.14 if bersih(w) in kunci else 1.0) for w, _, _ in g["w"]]   # room to grow
        x = tempel.W / 2 - (sum(lebar) + d.textlength(" ", font=f) * (len(lebar) - 1)) / 2
        for (w, s, _), lw in zip(g["w"], lebar):
            hot, kini = bersih(w) in kunci, t >= s - 0.04
            k = pop(t - s + 0.04, 0.14) * (1.1 if hot else 1.0) if kini else 1.0
            _tempel_teks(img, (x + lw / 2, 1395), w, f, tempel.YEL if hot and kini else (255, 255, 255), 11, skala=k)
            x += lw + d.textlength(" ", font=f)
        return


def kelompok(kata):
    out, cur = [], []
    for w in kata:
        cur.append(w)
        if len(cur) >= 3 or w[0][-1:] in ".!?," or sum(len(x[0]) for x in cur) > 14:
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    gr = [{"w": g, "a": g[0][1] - 0.05, "b": g[-1][2] + 0.35} for g in out]
    for a, b in zip(gr, gr[1:]):
        a["b"] = min(a["b"], b["a"])
    return gr


def gambar_tempel(img, cues, t):
    from PIL import ImageDraw
    import tempel
    d = ImageDraw.Draw(img)
    for c in cues:
        lt = t - c["t"]
        if not 0 <= lt < c["tampil"]:
            continue
        k = pop(lt + 0.04)
        if c["jenis"] == "teriak":
            jx, jy = 9 * math.sin(lt * 71), 7 * math.cos(lt * 57)
            _tempel_teks(img, (tempel.W / 2 + jx, c.get("y", 420) + jy), c["teks"], _muat(d, c["teks"], 190, 940), (255, 84, 60), 18,
                         rot=-7, skala=k)
        elif c["jenis"] == "pil":
            f = tempel.font(int(66 * k))
            w = d.textlength(c["teks"], font=f)
            x, y = tempel.W / 2, 290
            d.rounded_rectangle((x - w / 2 - 44, y - 54 * k, x + w / 2 + 44, y + 54 * k), radius=54, fill=(24, 22, 48, 235),
                                outline=(255, 214, 40), width=6)
            d.text((x - w / 2, y - f.size * 0.6), c["teks"], font=f, fill=(255, 255, 255))
        elif c["jenis"] == "sumber":
            f = tempel.font(38)
            w = d.textlength(c["teks"], font=f)
            x, y = tempel.W / 2, 262
            d.rounded_rectangle((x - w / 2 - 30, y - 34, x + w / 2 + 30, y + 34), radius=34, fill=(250, 246, 232, 235))
            d.text((x - w / 2, y - 24), c["teks"], font=f, fill=(34, 60, 44))


# --- sounds the asset folder lacks -------------------------------------------------------------------
def bunyi(nama):
    import numpy as np
    r = np.random.default_rng(5)

    def t_(s):
        return np.arange(int(s * SR)) / SR

    if nama == "ketok":                              # hammer on a wooden box
        out = np.zeros(int(3.2 * SR))
        t = t_(0.09)
        hit = np.sin(2 * np.pi * 410 * t) * np.exp(-t * 60) + 0.5 * r.normal(0, 1, len(t)) * np.exp(-t * 170)
        for k in range(8):
            i = int((0.16 + k * 0.375) * SR)
            out[i:i + len(t)] += hit * 0.55
        return out
    if nama == "kreek":                              # a barn owl's hoarse, rising screech
        t = t_(0.95)
        f = 1500 + 900 * np.minimum(1, t / 0.5) + 130 * np.sin(2 * np.pi * 31 * t)
        ph = 2 * np.pi * np.cumsum(f) / SR
        n = np.convolve(r.normal(0, 1, len(t)), np.ones(3) / 3, "same")
        env = np.minimum(1, t / 0.05) * np.minimum(1, (0.95 - t) / 0.16)
        return 0.42 * env * (0.55 * np.sin(ph + 1.8 * n) + 0.3 * np.sin(2.02 * ph) + 0.5 * n)
    if nama == "bleng":                              # a pan on a wooden box
        t = t_(1.1)
        return 0.36 * sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in
                          ((520, 1, 5), (1310, 0.7, 6), (2170, 0.5, 8), (3390, 0.35, 11)))
    if nama == "tulang":                             # dry bones rattling down
        out = np.zeros(int(1.5 * SR))
        t = t_(0.05)
        for _ in range(46):
            i = int(r.uniform(0, 1.35) ** 1.15 * SR)
            i = min(i, len(out) - len(t) - 1)
            out[i:i + len(t)] += r.uniform(0.15, 0.5) * np.sin(2 * np.pi * r.uniform(900, 2300) * t) * np.exp(-t * 110)
        return out
    raise KeyError(nama)


def tulis_wav(path, a):
    import numpy as np
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(a, -1, 1) * 32000).astype(np.int16).tobytes())


def campur(st, timing, voice, dur, out, kerja):
    """Voice up front, music that changes with the story underneath, and a sound on every surprise."""
    # dynaudnorm: whispered lines stay audible on a phone
    inputs, filt, mix = ["-i", voice], ["[0:a]dynaudnorm=f=250:g=9:m=6:p=0.62,volume=1.15,apad[v]"], ["[v]"]
    n = 1

    def tambah(path, at, extra):
        nonlocal n
        inputs.extend(["-i", path])
        ms = max(0, int(at * 1000))
        filt.append(f"[{n}:a]aformat=channel_layouts=stereo,{extra},adelay={ms}|{ms}[s{n}]")
        mix.append(f"[s{n}]")
        n += 1

    awal = [timing["segs"][i]["start"] if i else 0.0 for _, i in st["musik"]] + [dur]
    for (berkas, _), a, b in zip(st["musik"], awal, awal[1:]):
        lama = b - a
        tambah(os.path.join(ROOT, "assets", "music", berkas), a,
               f"atrim=0:{lama:.3f},afade=t=in:d=0.08,afade=t=out:st={max(0, lama - 0.12):.3f}:d=0.12,volume=0.15")
    for c in st["suara"]:
        p = os.path.join(ROOT, "assets", "sfx", c["berkas"])
        if not c["berkas"].endswith(".wav"):
            p = os.path.join(kerja, c["berkas"] + ".wav")
            if not os.path.exists(p):
                tulis_wav(p, bunyi(c["berkas"]))
        tambah(p, saat(timing, c), f"volume={c['vol']}")
    filt.append("".join(mix) + f"amix=inputs={len(mix)}:duration=longest:normalize=0,atrim=0:{dur:.3f},"
                "loudnorm=I=-14:TP=-1.2:LRA=9[a]")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *inputs, "-filter_complex", ";".join(filt), "-map", "[a]",
                    "-ar", str(SR), "-ac", "2", out], check=True)


def lukis(img, st, timing, groups, cues, t):
    import tempel
    seg = next((s["seg"] for s in reversed(timing["segs"]) if t >= s["start"] - 0.05), 0)
    img = tempel.vignette_top(img).convert("RGBA")
    if t < 2.6:
        gambar_judul(img, st["sampul"], t)
    gambar_tempel(img, cues, t)
    teks_kata(img, t, groups, {k.lower() for k in st["beats"][seg].get("kunci", [])})
    tempel.badge(img)
    return img.convert("RGB")


def siapkan(dirname):
    timing = baca(os.path.join(dirname, "waktu.json"), None)
    st = cerita(timing["story"])
    cues = [dict(c, t=saat(timing, c)) for c in st["tempel"]]
    for c in cues:                                   # nothing outlives its own line
        c["tampil"] = min(c["tampil"], timing["segs"][c["seg"]]["end"] - c["t"])
    return timing, st, cues, kelompok(timing["kata"])


def gabung(args):
    from PIL import Image
    import tempel
    timing, st, cues, groups = siapkan(args.dir)
    frames = sorted(glob.glob(os.path.join(args.frames, "**", "*.png"), recursive=True),
                    key=lambda p: int(os.path.splitext(os.path.basename(p))[0]))
    log(len(frames), "frame")
    kerja = args.out + ".kerja"
    os.makedirs(kerja, exist_ok=True)
    for i, fp in enumerate(frames):
        t = (int(os.path.splitext(os.path.basename(fp))[0]) - 1) / FPS
        img = Image.open(fp).convert("RGB").resize((tempel.W, tempel.H), Image.LANCZOS)
        lukis(img, st, timing, groups, cues, t).save(os.path.join(kerja, f"{i:05d}.jpg"), quality=92)
    dur = len(frames) / FPS
    mix = os.path.join(kerja, "mix.wav")
    campur(st, timing, os.path.join(args.dir, "suara.wav"), dur, mix, kerja)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(kerja, "%05d.jpg"),
                    "-i", mix, "-map", "0:v", "-map", "1:a", "-vf", "eq=gamma=1.36:saturation=1.2", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "21",
                    "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", args.out], check=True)
    shutil.rmtree(kerja, ignore_errors=True)
    log("video:", args.out)


def unggah(args):
    """Upload private with publishAt (jadwal.status), like the other formats. Never posts a story twice."""
    import jadwal
    import promosi
    token = os.environ.get("YOUTUBE_TOKEN_JSON_SEMESTA", "").strip()
    if not token:
        log("(info) Secret YOUTUBE_TOKEN_JSON_SEMESTA belum diisi, upload dilewati.")
        return
    from googleapiclient.http import MediaFileUpload
    from yt_auth import youtube_client
    timing = baca(os.path.join(args.dir, "waktu.json"), None)
    st = cerita(timing["story"])
    state = baca(STATE, {"used": [], "history": []})
    if st["id"] in state["used"]:
        log("(info) cerita ini sudah pernah tayang, tidak diunggah lagi:", st["id"])
        return
    yt = youtube_client(token, log=log)
    body = {"snippet": {"title": (st["judul"] + " #Shorts")[:100],
                        "description": st["deskripsi"] + "\n\n" + st["tanya"] + "\n\nSuara: AI (text-to-speech). "
                        "Animasi dibuat sendiri di Blender.\n\n#Shorts #KokGitu #AnimasiIndonesia #CeritaKampung",
                        "tags": ["animasi indonesia", "cerita kampung", "kok gitu", "animasi 3d", "fakta unik"],
                        "categoryId": "24", "defaultLanguage": "id", "defaultAudioLanguage": "id"},
            "status": jadwal.status(os.environ.get("SEMESTA_PRIVACY") or "public")}
    vid = yt.videos().insert(part="snippet,status", body=body,
                             media_body=MediaFileUpload(args.video, chunksize=-1, resumable=True)).execute()["id"]
    log("terunggah:", vid)
    jadwal.tandai("kokgitu")
    state["used"].append(st["id"])
    state.setdefault("history", []).append({"id": st["id"], "judul": st["judul"], "video_id": vid, "gaya": "3d"})
    with open(STATE, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=1)
    try:
        promosi.komentar(yt, vid, st["tanya"] + " 👇")
    except Exception as e:      # noqa: BLE001
        log("(peringatan) komentar gagal:", e)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("suara")
    p.add_argument("dir")
    p.add_argument("--story")
    p.add_argument("--silent", action="store_true")
    p = sub.add_parser("gabung")
    p.add_argument("dir")
    p.add_argument("frames")
    p.add_argument("out")
    p = sub.add_parser("unggah")
    p.add_argument("dir")
    p.add_argument("video")
    args = ap.parse_args()
    {"suara": suara, "gabung": gabung, "unggah": unggah}[args.cmd](args)


if __name__ == "__main__":
    main()
