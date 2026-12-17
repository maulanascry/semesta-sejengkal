"""Kenapa Ya?: an everyday puzzle from the Semesta Sejengkal kampung, with the real reason behind it.

Each video: someone in the kampung does something odd (the question), a curious neighbour guesses twice and is
wrong both times (the jokes), then "JAWABANNYA..." and the real reason in two steps, the payoff, then Mbah Wowo
sums it up in his made-up language and the narrator translates.

Stories come from the hand-written bank data/kenapa.json, whose science was checked when it was written. New ones
are not written by Gemini on purpose: a funny wrong answer is a joke, a confident wrong answer is a bad fact.

    python kenapa.py --no-upload --silent              # sample without voice
    python kenapa.py --story es-puter-garam --no-upload --silent
    python kenapa.py                                    # render + upload (needs YOUTUBE_TOKEN_JSON_SEMESTA)
"""
import argparse
import json
import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFilter

import adegan
import kampung  # noqa: F401  (adds the kampung and the villagers to adegan)
import mbahwowo as mw
import jadwal
import pembuka
import promosi
import pulau_render as pr
import sinema
import tetangga as tg

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(HERE, "kenapa_work")
STATE = os.path.join(HERE, "kenapa_state.json")
BANK = os.path.join(HERE, "data", "kenapa.json")
PRIVACY = os.environ.get("SEMESTA_PRIVACY") or "public"
W, H = 1080, 1920
INK = mw.INK
TEAL = (30, 170, 150)
JENIS = ["buka", "tebak", "tebak2", "jawab", "jawab2", "hasil"]
SHIRT = tg.SHIRT


def log(*a):
    print(*a, flush=True)


def _props(lst):
    out = []
    for p in lst or []:
        ch, _, n = str(p).partition("*")
        if ch.strip() and not any(c.isalnum() for c in ch):
            out.append(f"{ch}*{max(1, min(3, int(n)))}" if n.isdigit() else ch)
    return out[:3]


def check_story(s):
    a, b = s["a"], s["b"]
    for p in (a, b):
        if p.get("rupa") not in tg.RUPA or not str(p.get("nama", "")).strip():
            raise ValueError("tokoh")
    if a["rupa"] == b["rupa"]:
        raise ValueError("tokoh kembar")
    beats = s["beats"]
    if [x.get("jenis") for x in beats] != JENIS:
        raise ValueError("urutan babak")
    for x in beats:
        x["cuaca"] = x.get("cuaca") if x.get("cuaca") in tg.CUACA else ""
        x["kiri"], x["kanan"] = _props(x.get("kiri")), _props(x.get("kanan"))
        n = len(x["teks"].split())
        if not 6 <= n <= 34:
            raise ValueError(f"panjang teks {s['id']} {x['jenis']}: {n}")
    for k in (1, 2):
        if not beats[k].get("pesan"):
            raise ValueError("tebakan")
        beats[k]["pesan"] = beats[k]["pesan"][:60]
    if not beats[3]["teks"].startswith("Jawabannya"):
        raise ValueError("jawaban harus dibuka dengan 'Jawabannya'")
    m = s["mbah"]
    m["kunci"] = [k for k in m.get("kunci", []) if isinstance(k, str) and k.isalpha()][:2]
    if not m["kunci"] or not m.get("arti", "").startswith("Artinya:"):
        raise ValueError("mbah")
    if len(s["judul"]) > 60:
        raise ValueError("judul")
    return s


def pick_story(state, bank, rnd):
    used = set(state.get("used", []))
    left = [s for s in bank if s["id"] not in used]
    if not left:
        state["used"], left = [], list(bank)
    return rnd.choice(left)


def _mood(beat):
    import semesta_voice
    return semesta_voice.mood_of(beat)


def build_script(story, seed):
    r = random.Random(seed)
    sc = []
    for i, bt in enumerate(story["beats"]):
        sc.append({"type": "hook" if i == 0 else ("reveal" if bt["jenis"] == "jawab" else "station"),
                   "who": "narator", "mood": _mood(bt), "narration": bt["teks"], "beat": i})
    m = story["mbah"]
    sc.append({"type": "station", "who": "mbah", "mood": "mbah", "narration": mw.gibberish(r, m["kunci"]),
               "keys": m["kunci"], "beat": "mbah"})
    sc.append({"type": "outro", "who": "narator", "mood": "lucu", "keys": m["kunci"], "beat": "outro",
               "narration": f"{m['arti']} Jujur, kamu sudah tahu belum? Tulis SUDAH atau BELUM di komentar. Jangan gengsi."})
    return sc


# ----------------------------------------------------------------------------
# Overlays
# ----------------------------------------------------------------------------
def header(img, story, small=False):
    d = ImageDraw.Draw(img)
    f1 = pr.font(30, "Bold", False)
    label = "KENAPA YA?"
    w = d.textlength(label, font=f1) + 70
    d.rounded_rectangle((60, 70, 60 + w, 122), radius=26, fill=(255, 255, 255, 235))
    d.ellipse((80, 87, 98, 105), fill=TEAL)
    d.text((110, 78), label, font=f1, fill=INK)
    if small:
        return 140
    fnt = mw.fred(70)
    lines = mw.wrap(d, story["judul"].split(), fnt, 960)
    y = 140
    for i, ln in enumerate(lines[:3]):
        s = " ".join(ln)
        col = (255, 222, 90) if i == len(lines[:3]) - 1 else (255, 246, 226)
        d.text((64, y + 4), s, font=fnt, fill=(0, 0, 0, 110))
        d.text((60, y), s, font=fnt, fill=col)
        y += 82
    return y + 10


def guess(img, name, col, text, lt, dur, y0):
    """The neighbour's guess in a thought bubble, crossed out with BUKAN! before the line ends."""
    u = min(1.0, lt / 0.3)
    s = mw.ease_pop(u)
    d = ImageDraw.Draw(img)
    fnt = mw.fred(60)
    lines = mw.wrap(d, ("🤔 " + text).split()[1:], fnt, 760)
    bw = max(d.textlength(" ".join(ln), font=fnt) for ln in lines) + 170
    bh = 100 + len(lines) * 72
    x0 = W / 2 - bw / 2
    y = y0
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((x0 + 6, y + 14, x0 + bw + 6, y + bh * s + 14), radius=48, fill=(0, 0, 0, 90))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((x0, y, x0 + bw, y + bh * s), radius=48, fill=(255, 255, 255, 245))
    for k, (cx, cy, r) in enumerate(((W / 2 - 60, y + bh * s + 26, 20), (W / 2 - 90, y + bh * s + 62, 12))):
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 255, 255, 245))
    if s < 0.95:
        return y + bh
    f2 = pr.font(30, "Bold", False)
    d.ellipse((x0 + 40, y + 28, x0 + 64, y + 52), fill=col)
    d.text((x0 + 76, y + 22), f"{name} nebak:", font=f2, fill=(120, 116, 120))
    em = pr.emoji("🤔", 66)
    if em is not None:
        img.alpha_composite(em, (int(x0 + 36), int(y + 74)))
    for i, ln in enumerate(lines):
        d.text((x0 + 120, y + 68 + i * 72), " ".join(ln), font=fnt, fill=INK)
    left = dur - lt
    if left < 1.5 and dur > 2.5:                       # the cross-out
        v = mw.ease_pop(min(1.0, (1.5 - left) / 0.3))
        d.line((x0 + 30, y + bh - 30, x0 + 30 + (bw - 60) * v, y + 60), fill=(230, 40, 50), width=14)
        f3 = mw.fred(int(64 * v) + 1)
        tw = d.textlength("BUKAN!", font=f3)
        bx, by = x0 + bw - tw - 20, y - 40
        d.rounded_rectangle((bx - 24, by - 8, bx + tw + 24, by + 82 * v), radius=24, fill=(230, 40, 50))
        d.text((bx, by), "BUKAN!", font=f3, fill=(255, 255, 255))
    return y + bh


def stamp(img, lt, text, col):
    """'JAWABANNYA...' stamped on the screen as the answer starts."""
    if lt > 1.6:
        return
    d = ImageDraw.Draw(img)
    s = mw.ease_pop(lt / 0.3)
    fnt = mw.fred(int(100 * s) + 1)
    tw = d.textlength(text, font=fnt)
    a = 255 if lt < 1.2 else int(255 * (1.6 - lt) / 0.4)
    y = 760
    d.rounded_rectangle((W / 2 - tw / 2 - 40, y - 20, W / 2 + tw / 2 + 40, y + 124 * s), radius=30,
                        fill=col + (int(a * 0.94),))
    d.text((W / 2 - tw / 2, y), text, font=fnt, fill=(255, 255, 255, a))


# ----------------------------------------------------------------------------
# Video: the parody engine's camera and kampung, with this format's beats and overlays
# ----------------------------------------------------------------------------
class Video(tg.Video):
    CUT = 0.3

    def lens(self, img, t, idx, k, shot, focus, st, dur):
        if not hasattr(self, "_lens"):
            self._lens = sinema.Lens(self.seed)
        j = self.sc[idx]["beat"]
        kind = JENIS[j] if isinstance(j, int) else j
        punch = 0.0
        if kind in ("jawab",) and k == 0:                       # the answer lands: quick push-in
            punch = sinema.ease(st / 0.25) * (1 - 0.6 * sinema.ease((st - 0.7) / 0.8))
        tl = self.tl[idx]
        left = tl["dur"] - (t - tl["start"])
        if kind in ("tebak", "tebak2") and left < 1.5 and tl["dur"] > 2.5:   # the guess is crossed out
            punch = 0.7 * sinema.ease((1.5 - left) / 0.2)
        cold = self.st["id"].startswith("es-")
        key = None if kind in ("mbah", "outro") else (idx, k)    # no foreground over Mbah or the end card
        return self._lens.frame(img, t, key, st, dur, shot, punch, cold)

    def cut_fx(self, prev, cur, u):
        if self.cut_beat:
            return sinema.whip(prev, cur, u, 1 if self.key[0] % 2 else -1)
        return Image.blend(prev, cur, min(1.0, u * 1.4))

    def plan(self, idx):
        sc, tl = self.sc[idx], self.tl[idx]
        n = max(1, min(4, round(tl["dur"] / 3.0)))
        j = sc["beat"]
        if j == "mbah":
            order = [("lebar", "mbah"), ("dekat", "mbah")]
        elif j == "outro":
            return [("lebar", "mbah")], 1
        else:
            order = {"buka": [("lebar", None), ("dekat", "a"), ("dekat", "b")],
                     "tebak": [("dekat", "b"), ("dekat", "a")],
                     "tebak2": [("dekat", "b"), ("lebar", None)],
                     "jawab": [("dekat", "a"), ("lebar", None), ("dekat", "a")],
                     "jawab2": [("dekat", "a"), ("dekat", "a"), ("lebar", None)],
                     "hasil": [("lebar", None), ("dekat", "b"), ("dekat", "a")]}[JENIS[j]]
        return [order[k % len(order)] for k in range(n)], n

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
        kind = JENIS[sc["beat"]]
        y = header(img, self.st, small=kind in ("tebak", "tebak2"))
        if shot == "lebar":
            for p in (A, B):
                pos = scene.screen_of(p["rupa"], st)
                if pos and 80 < pos[0] < W - 80:
                    tg.name_tag(img, p["nama"], pos[0], pos[1] - pos[2] * 0.98, SHIRT[p["rupa"]])
        elif focus in ("a", "b"):
            p = A if focus == "a" else B
            pos = scene.screen_of(p["rupa"], st)
            if pos:
                tg.name_tag(img, p["nama"], pos[0], pos[1] - pos[2] * 0.98, SHIRT[p["rupa"]])
        bt = self.st["beats"][sc["beat"]]
        if kind in ("tebak", "tebak2"):
            y = guess(img, B["nama"], SHIRT[B["rupa"]], bt["pesan"], lt, tl["dur"], 190) + 50
            tg.caption(img, sc["narration"], tl["words"], t, y)
            return
        if kind == "jawab":
            stamp(img, lt, "JAWABANNYA...", TEAL)
            if lt < 0.9:
                return
        tg.caption(img, sc["narration"], tl["words"], t, y + 10)

    def team_chips(self, img, lt):
        d = ImageDraw.Draw(img)
        f = mw.fred(50)
        y = 600
        for k, (txt, col) in enumerate((("SUDAH TAHU", TEAL), ("BELUM TAHU", (240, 128, 40)))):
            s = mw.ease_pop((lt - 0.4 - k * 0.25) / 0.35) if lt > 0.4 + k * 0.25 else 0
            if s <= 0:
                continue
            tw = d.textlength(txt, font=f)
            cx = W * (0.28 if k == 0 else 0.72)
            d.rounded_rectangle((cx - tw / 2 - 30, y, cx + tw / 2 + 30, y + 84 * s), radius=42, fill=col,
                                outline=(255, 255, 255), width=6)
            d.text((cx - tw / 2, y + 14), txt, font=f, fill=(255, 255, 255))


# ----------------------------------------------------------------------------
# Run
# ----------------------------------------------------------------------------
def upload(yt, video, story):
    from googleapiclient.http import MediaFileUpload
    title = promosi.judul_kenapa(story, len(story["id"]) + int(os.environ.get("GITHUB_RUN_NUMBER", "0")))
    desc = (f"{story['judul']} Jawabannya ada di video ini, langsung dari Kampung Sawah, Pulau Semesta Sejengkal."
            "\n\nKamu sudah tahu sebelumnya? Tulis SUDAH atau BELUM di komentar. Mau ditanyain soal apa lagi? "
            "Tulis juga.\n\nTokoh dan kampungnya rekaan, ilmunya beneran.\n\n"
            "#kenapa #faktaunik #ilmupengetahuan #shorts #semestasejengkal #mbahwowo")
    req = yt.videos().insert(
        part="snippet,status",
        body={"snippet": {"title": title, "description": desc[:4900],
                          "tags": ["kenapa", "fakta unik", "ilmu pengetahuan", "sains sehari-hari", "mbah wowo",
                                   "semesta sejengkal", "animasi"],
                          "categoryId": "27", "defaultLanguage": "id", "defaultAudioLanguage": "id"},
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
    rnd = random.Random(n * 7919 + 53 + args.seed)
    story = next(s for s in bank if s["id"] == args.story) if args.story else pick_story(state, bank, rnd)
    log("cerita:", story["id"], "|", story["judul"])
    scenes = build_script(story, n * 31 + len(story["id"]))
    for sc in scenes:
        log(f"[{sc['who']}] {sc['narration']}")

    import kokbeda
    import semesta_voice
    from audio_fx import wav_envelope, words_envelope
    os.makedirs(WORK, exist_ok=True)
    kokbeda.MOODS.update({"mbah": ("-12%", "-14Hz"), "lucu": ("+8%", "+2Hz")})
    semesta_voice.install(kokbeda)
    data = {"object": "kenapa", "scenes": scenes}
    timeline, voice, mix, total = semesta_voice.build_audio(kokbeda, data, WORK, silent=args.silent)
    words = [w for tl in timeline for w in tl["words"]]
    nf = int((total + 0.3) * args.fps) + 1
    env = words_envelope(words, args.fps, nf) if args.silent else wav_envelope(voice, args.fps, nf)
    out = args.out or os.path.join(WORK, f"kenapa_{story['id']}.mp4")
    vid = Video(story, scenes, timeline, env, args.fps, seed=n * 7 + args.seed)
    peek = Video(story, scenes, timeline, env, args.fps, seed=n * 7 + args.seed)
    first_guess = next(i for i, sc in enumerate(scenes) if sc["beat"] == JENIS.index("tebak2"))
    hook = story["judul"].rstrip("?!. ") + "? 🤔"
    show = pembuka.Teaser(vid, peek, timeline[first_guess]["start"] + timeline[first_guess]["dur"] - 0.9, hook)
    mix = pembuka.audio(mix, WORK)
    pr.render_video(show, words, total + pembuka.T0 + 0.3, out, fps=args.fps, audio=mix, log=log)
    log("video:", out)
    if args.no_upload:
        return 0
    from yt_auth import youtube_client
    yt = youtube_client(token, log=log)
    vid_id = upload(yt, out, story)
    jadwal.tandai("kenapa")
    promosi.kenapa(yt, vid_id, vid, story, n, WORK)
    state.setdefault("used", []).append(story["id"])
    state["n"] = n + 1
    state.setdefault("history", []).append({"id": story["id"], "judul": story["judul"], "video_id": vid_id})
    with open(STATE, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
