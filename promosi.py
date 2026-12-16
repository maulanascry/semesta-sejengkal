"""After an upload: a thumbnail, a curious (but honest) title and an automatic first comment.

    python promosi.py --antre             # post the comments that wait for their video to go public
    python promosi.py --contoh VIDEO KIND TEKS [OUT]   # make a sample thumbnail (no YouTube)

Scheduled uploads stay private until their air time, and YouTube does not take comments on a private
video, so their comment waits in komentar_antre.json; every workflow run posts the ones that are due.
"""
import datetime as dt
import json
import os
import random
import subprocess
import sys
import tempfile

try:                       # only the thumbnail needs Pillow; the comment queue runs without it
    from PIL import Image, ImageDraw, ImageFilter
except ImportError:
    Image = ImageDraw = ImageFilter = None

QUEUE = "komentar_antre.json"
UTC = dt.timezone.utc


def log(*a):
    print(*a, flush=True)


# ----------------------------------------------------------------------------
# Titles: a hook first (Shorts show about 40 characters), never a promise the video does not keep
# ----------------------------------------------------------------------------
def judul_parodi(story, seed):
    a, b, j = story["a"]["nama"], story["b"]["nama"], story["judul"].rstrip(".!?")
    hooks = [f"{a} diketawain satu kampung... sampai ini terjadi 😂",
             f"Tetangga ngejek {a}, tapi tunggu endingnya 😂",
             f"{j}?! Tetangganya ketawa duluan 😂",
             f"{a} vs {b}: siapa yang paling ngawur? 😂",
             f"Semua bilang {a} bodoh. Lihat akhirnya 😂"]
    return f"{random.Random(seed).choice(hooks)} #Shorts"[:100]


def judul_fakta(fset, seed):
    j = fset["judul"].strip()
    if not j.endswith(("?", "!")):
        j += "?!"
    n = len(fset.get("fakta", []))
    hooks = [f"{j} Kata Mbah Wowo 👀", f"Kamu pasti belum tahu: {j}", f"{j} Mbah Wowo serius 😳"]
    if n >= 3:
        hooks.append(f"{j} (yang ke-{n} paling aneh)")
    return f"{random.Random(seed).choice(hooks)} #Shorts"[:100]


def judul_kenapa(story, seed):
    j = story["judul"].rstrip(" ?!.")
    hooks = [f"{j}? 🤔 Jawabannya bukan yang kamu kira", f"{j}? Kebanyakan orang salah nebak 🤔",
             f"{j}? Ternyata ini alasannya 🤯", f"Baru tahu! {j}? 🤔"]
    return f"{random.Random(seed).choice(hooks)} #Shorts"[:100]


def judul_episode(pill, hari, ep, seed):
    pill = pill.rstrip(" !.")
    hooks = [f"{pill}! Siapa yang salah?", f"{hari}: {pill}!", f"{pill}! Kampung mana yang bertahan?"]
    return f"{random.Random(seed).choice(hooks)} | Semesta Sejengkal Ep {ep}"[:100]


# ----------------------------------------------------------------------------
# Thumbnail: a frame of the video with two or three big words over it
# ----------------------------------------------------------------------------
def _frame(video, t):
    out = tempfile.mktemp(suffix=".png")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{t:.2f}", "-i", video, "-frames:v", "1", out],
                   check=True)
    im = Image.open(out).convert("RGB")
    os.remove(out)
    return im


def _duration(video):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video],
                       capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return 10.0


def _lines(d, text, font, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if d.textlength(test, font=font) <= width or not cur:
            cur = test
        else:
            lines.append(cur)
            cur = w
    return lines + ([cur] if cur else [])


RED = (235, 40, 40)


def _arrow(img, x0, y0, x1, y1, w=36):
    """A fat red arrow with a white rim, pointing from (x0, y0) to (x1, y1)."""
    import math
    d = ImageDraw.Draw(img)
    ang = math.atan2(y1 - y0, x1 - x0)
    ux, uy = math.cos(ang), math.sin(ang)
    px, py = -uy, ux
    head = w * 2.6
    for col, rim in (((255, 255, 255), 10), (RED, 0)):
        bx, by = x1 - (head - rim) * ux, y1 - (head - rim) * uy
        d.line((x0, y0, bx, by), fill=col, width=int(w + 2 * rim))
        hw = w * 1.9 + rim * 1.6
        d.polygon([(x1 + rim * ux, y1 + rim * uy), (bx + px * hw, by + py * hw), (bx - px * hw, by - py * hw)],
                  fill=col)


def _ring(img, cx, cy, r):
    d = ImageDraw.Draw(img)
    for col, wd in (((255, 255, 255), 26), (RED, 14)):
        d.ellipse((cx - r * 1.25, cy - r, cx + r * 1.25, cy + r), outline=col, width=wd)


def _frame_glow(img):
    W, H = img.size
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).rectangle((10, 10, W - 10, H - 10), outline=(255, 200, 40, 255), width=22)
    glow = glow.filter(ImageFilter.GaussianBlur(10))
    img.alpha_composite(glow)


def gambar_episode(video):
    """The island, close: a frame from the second scene, cropped to the middle (no header, no stat cards)."""
    im = _frame(video, max(0.5, _duration(video) * 0.42))   # the quarrel, camera on the people
    W, H = im.size
    top, bot = int(H * 0.21), int(H * 0.69)
    w = int((bot - top) * W / H)
    left = (W - w) // 2
    return im.crop((left, top, left + w, bot)).resize((W, H), Image.LANCZOS), (W * 0.5, H * 0.55)


def gambar_adegan(scene, t=2.0, focus=None):
    """A clean frame of a 2.5D scene, and where its subject stands on screen."""
    im = scene.frame(t)
    im = im.convert("RGB").resize((1080, 1920), Image.LANCZOS) if im.size != (1080, 1920) else im.convert("RGB")
    target = (540, 1250)
    if focus:
        pos = scene.screen_of(focus, t)
        if pos:
            x, feet, h = pos
            target = (x, feet - h * 0.55)
    return im, target


def sampul(base, kind, teks, out, target=(540, 1250), accent=(240, 128, 40), mbah=False):
    """base: a PIL image (1080x1920) or a video path. teks: the hook, an emoji may follow it."""
    import mbahwowo as mw
    import pulau_render as pr
    if isinstance(base, str):
        base, target = gambar_episode(base)
    img = base.convert("RGB").resize((1080, 1920))
    W, H = img.size
    tx, ty = target
    # top darkened for the words, a little contrast boost everywhere
    shade = Image.new("L", (W, H), 0)
    sd = ImageDraw.Draw(shade)
    for y in range(H):
        sd.line((0, y, W, y), fill=int(200 * max(0, 1 - y / (H * 0.55)) ** 1.3))
    img = Image.composite(Image.new("RGB", (W, H), (16, 10, 26)), img, shade).convert("RGBA")
    d = ImageDraw.Draw(img)
    emo = "".join(c for c in teks if ord(c) > 0x2000 and not c.isalnum())
    word = "".join(c for c in teks if not (ord(c) > 0x2000 and not c.isalnum())).strip().upper()
    size = 160
    while True:
        font = mw.fred(size)
        lines = _lines(d, word, font, W * 0.88)
        if (len(lines) <= 3 and max(d.textlength(l, font=font) for l in lines) <= W * 0.92) or size <= 80:
            break
        size -= 8
    lh = size * 1.1
    y0 = H * 0.2
    for i, line in enumerate(lines):
        tw = d.textlength(line, font=font)
        col = (255, 222, 40) if i == len(lines) - 1 else (255, 255, 255)
        d.text(((W - tw) / 2, y0 + i * lh), line, font=font, fill=col, stroke_width=16, stroke_fill=(24, 14, 30))
    label = {"parodi": "PARODI PULAU", "fakta": "KATA MBAH WOWO", "episode": "SEMESTA SEJENGKAL",
             "kenapa": "KENAPA YA?"}.get(kind, "")
    f2 = mw.fred(46)
    lw = d.textlength(label, font=f2)
    d.rounded_rectangle((W / 2 - lw / 2 - 34, H * 0.1, W / 2 + lw / 2 + 34, H * 0.1 + 84), radius=42, fill=accent,
                        outline=(255, 255, 255), width=6)
    d.text((W / 2 - lw / 2, H * 0.1 + 16), label, font=f2, fill=(255, 255, 255))
    bottom = y0 + lh * len(lines)
    if emo:
        e = pr.emoji(emo[0], 200)
        if e is not None:
            ex = W * 0.8 if tx < W / 2 else W * 0.2
            img.alpha_composite(e.convert("RGBA"), (int(ex - e.width / 2), int(bottom + 40)))
    r = 150
    ty = max(ty, bottom + 320)          # keep the ring clear of the words
    _ring(img, tx, ty, r)
    sx = W * 0.14 if tx > W / 2 else W * 0.86
    _arrow(img, sx, bottom + 60, tx + (-1 if sx < tx else 1) * r * 1.3, ty - r * 0.35)
    _frame_glow(img)
    if mbah:
        mx = W * 0.2 if tx > W / 2 else W * 0.8
        mw.mbah_inset(img, 0.9, 1.0, 0.8, mx, H * 0.84, 300, 0)   # mouth open: surprised
    img = img.convert("RGB")
    img.save(out, "JPEG", quality=88, optimize=True)
    return out


def pasang_sampul(yt, vid, path):
    try:
        from googleapiclient.http import MediaFileUpload
        yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(path, mimetype="image/jpeg")).execute()
        log("  Thumbnail terpasang.")
        return True
    except Exception as e:      # needs a phone-verified channel; the video stays fine without it
        log(f"  (info) thumbnail tidak terpasang: {str(e)[:160]}")
        return False


# ----------------------------------------------------------------------------
# First comment
# ----------------------------------------------------------------------------
def _post(yt, vid, text):
    yt.commentThreads().insert(part="snippet", body={"snippet": {
        "videoId": vid, "topLevelComment": {"snippet": {"textOriginal": text}}}}).execute()


def komentar(yt, vid, text):
    """Post now, or queue until the video's scheduled air time (PUBLISH_AT)."""
    when = os.environ.get("PUBLISH_AT", "").strip()
    if when and dt.datetime.strptime(when, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=UTC) > dt.datetime.now(UTC):
        q = json.load(open(QUEUE, encoding="utf-8")) if os.path.exists(QUEUE) else []
        q.append({"video": vid, "text": text, "after": when})
        with open(QUEUE, "w", encoding="utf-8") as f:
            json.dump(q, f, ensure_ascii=False, indent=1)
        log(f"  Komentar menunggu video tayang ({when}).")
        return
    try:
        _post(yt, vid, text)
        log("  Komentar terkirim.")
    except Exception as e:
        log(f"  (info) komentar tidak terkirim: {str(e)[:160]}")


def _is_due(c, now):
    return dt.datetime.strptime(c["after"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=UTC) + dt.timedelta(minutes=3) <= now


def due(now=None):
    now = now or dt.datetime.now(UTC)
    q = json.load(open(QUEUE, encoding="utf-8")) if os.path.exists(QUEUE) else []
    return [c for c in q if _is_due(c, now)]


def kirim_antrean(yt):
    q = json.load(open(QUEUE, encoding="utf-8")) if os.path.exists(QUEUE) else []
    now = dt.datetime.now(UTC)
    keep = []
    for c in q:
        if not _is_due(c, now):
            keep.append(c)
            continue
        try:
            _post(yt, c["video"], c["text"])
            log(f"Komentar terkirim ke {c['video']}.")
        except Exception as e:
            c["tries"] = c.get("tries", 0) + 1
            log(f"(info) komentar ke {c['video']} belum terkirim: {str(e)[:160]}")
            if c["tries"] < 4:
                keep.append(c)
    with open(QUEUE, "w", encoding="utf-8") as f:
        json.dump(keep, f, ensure_ascii=False, indent=1)


# ----------------------------------------------------------------------------
# One call per kind, right after the upload. Never stops the run: the video is already up.
# ----------------------------------------------------------------------------
def _safe(fn):
    def run(*a, **k):
        try:
            return fn(*a, **k)
        except Exception as e:
            log(f"  (info) promosi dilewati: {str(e)[:200]}")
    return run


def hook_parodi(story, seed):
    a, j = story["a"]["nama"], story["judul"].rstrip(".!?")
    return random.Random(seed + 1).choice([f"{a} diketawain satu kampung, ternyata 😱",
                                           f"Tetangga ngejek {a}... tunggu endingnya 😱",
                                           f"{j}?! 😱"])


@_safe
def parodi(yt, vid_id, video_obj, story, seed, work):
    import tetangga as tg
    sc = video_obj.scenes if hasattr(video_obj, "scenes") else video_obj.sc
    idx = next(i for i, x in enumerate(sc) if x.get("beat") == tg.JENIS.index("twist"))
    shot = video_obj.shot(idx, 0, "lebar", None, 4)
    im, target = gambar_adegan(shot, 2.0, story["a"]["rupa"])
    path = sampul(im, "parodi", hook_parodi(story, seed), os.path.join(work, "sampul.jpg"), target, mbah=True)
    pasang_sampul(yt, vid_id, path)
    a, b = story["a"]["nama"], story["b"]["nama"]
    komentar(yt, vid_id, f"Kamu tim {a} atau tim {b}? 👇 Tulis TIM {a.upper()} atau TIM {b.upper()}!")


@_safe
def fakta(yt, vid_id, fset, work):
    import adegan
    spec = adegan.spec_for(fset["fakta"][0])
    shot = adegan.Scene(spec, 7 + len(fset["id"]), "dekat", 4)
    im, target = gambar_adegan(shot, 2.0, adegan.parse_actor(spec["aktor"][0])["kind"])
    j = fset["judul"].strip()
    path = sampul(im, "fakta", j + ("" if j.endswith(("?", "!")) else "?!") + " 😱", os.path.join(work, "sampul.jpg"),
                  target, mbah=True)
    pasang_sampul(yt, vid_id, path)
    komentar(yt, vid_id, "Fakta mana yang paling bikin kaget? 👇 Mbah Wowo nunggu jawabanmu. "
                         "Mau fakta soal apa besok? Tulis juga!")


@_safe
def kenapa(yt, vid_id, video_obj, story, seed, work):
    import kenapa as kn
    import adegan
    bt = story["beats"][0]
    lat = "kampung" + ("." + bt["cuaca"] if bt["cuaca"] else "")
    prop = (bt["kiri"] or ["🤔"])[0].split("*")[0]               # the puzzling thing, circled
    spec = {"latar": lat, "aktor": [story["a"]["rupa"], "emoji:" + prop], "tempat": getattr(video_obj, "place", 11)}
    shot = adegan.Scene(spec, 7 + len(story["id"]), "dekat", 4)
    im, target = gambar_adegan(shot, 2.0, "emoji")
    hook = story["judul"].rstrip(" ?!.") + "? 🤔"
    path = sampul(im, "kenapa", hook, os.path.join(work, "sampul.jpg"), target, accent=(30, 170, 150), mbah=True)
    pasang_sampul(yt, vid_id, path)
    komentar(yt, vid_id, "Kamu sudah tahu jawabannya sebelum nonton? 👇 Tulis SUDAH atau BELUM. "
                         "Mau ditanyain \"kenapa\" soal apa lagi? Tulis juga!")


@_safe
def episode(yt, vid_id, video_path, hook, vote_text, work):
    path = sampul(video_path, "episode", hook, os.path.join(work, "sampul.jpg"), accent=(40, 110, 230))
    pasang_sampul(yt, vid_id, path)
    if vote_text:
        komentar(yt, vid_id, vote_text)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--ada"]:              # prints how many comments are due (no YouTube needed)
        print(len(due()))
    elif sys.argv[1:2] == ["--antre"]:
        token = os.environ.get("YOUTUBE_TOKEN_JSON_SEMESTA", "").strip()
        if token and due():
            from yt_auth import youtube_client
            kirim_antrean(youtube_client(token, log=log))
    elif sys.argv[1:2] == ["--contoh"]:
        v, k, t = sys.argv[2:5]
        print(sampul(v, k, t, sys.argv[5] if len(sys.argv) > 5 else "sampul.jpg"))
