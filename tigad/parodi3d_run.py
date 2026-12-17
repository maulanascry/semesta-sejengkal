"""The 3D Parodi Pulau video, step by step (each step is its own GitHub Actions job).

    python tigad/parodi3d_run.py suara  DIR [--story ID] [--silent] [--bank-only]   story + voice + timings -> DIR
    blender ... -P tigad/parodi3d.py -- DIR/waktu.json FRAMES 720 1280 dariA-B          (render, in chunks)
    python tigad/parodi3d_run.py gabung DIR FRAMES OUT.mp4                              overlays + sound -> mp4
    python tigad/parodi3d_run.py unggah DIR OUT.mp4                                     YouTube (private + publishAt)

The story is new for every upload (Gemini, checked by tetangga.check_story), or from the hand-written bank when
Gemini is unavailable. It travels in DIR/waktu.json ("cerita"), so every later job sees the same story, and the
one generic choreography in parodi3d.py acts it out.
"""
import argparse
import glob
import json
import os
import random
import shutil
import subprocess
import sys
import wave

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)

FPS = 24


def log(*a):
    print(*a, flush=True)


def suara(args):
    import tetangga as tg
    os.makedirs(args.dir, exist_ok=True)
    bank = [tg.check_story(s) for s in json.load(open(tg.BANK, encoding="utf-8"))]
    state = json.load(open(tg.STATE, encoding="utf-8")) if os.path.exists(tg.STATE) else {"used": [], "n": 0}
    n = state.get("n", 0)
    rnd = random.Random(n * 7919 + 29)
    story = None
    if args.story:
        story = next(s for s in bank if s["id"] == args.story)
    elif not args.bank_only:
        story = tg.write_story(state, bank, rnd)
    if story is None:
        story = tg.pick_story(state, bank, rnd)
    story = tg.check_story(story)
    log("cerita:", story["id"], "|", story["judul"], "|", story.get("sumber", "bank"), "| menang:", story["menang"])
    scenes = tg.build_script(story, n * 31 + len(story["id"]))
    import kokbeda
    import semesta_voice
    kokbeda.MOODS.update({"mbah": ("-12%", "-14Hz"), "lucu": ("+8%", "+2Hz")})
    semesta_voice.install(kokbeda)
    work = os.path.join(args.dir, "kerja")
    os.makedirs(work, exist_ok=True)
    timeline, voice, mix, total = semesta_voice.build_audio(kokbeda, {"object": "tetangga", "scenes": scenes}, work,
                                                            silent=args.silent)
    segs = []
    for sc, tl in zip(scenes, timeline):
        b = sc["beat"]
        bt = story["beats"][b] if isinstance(b, int) else {}
        segs.append({"seg": b, "jenis": bt.get("jenis", b), "text": sc["narration"], "pesan": bt.get("pesan", ""),
                     "start": round(tl["start"], 3), "end": round(tl["start"] + tl["dur"], 3)})
        log(f"  {b}: {tl['start']:.2f}-{tl['start'] + tl['dur']:.2f}  {sc['narration'][:60]}")
    timing = {"fps": FPS, "story": story["id"], "segs": segs, "total": round(total + 0.6, 3), "n": n,
              "cerita": story}
    words = [[w, round(s, 3), round(e, 3)] for tl in timeline for w, s, e in tl["words"]]
    json.dump(timing, open(os.path.join(args.dir, "waktu.json"), "w"), ensure_ascii=False, indent=1)
    json.dump(words, open(os.path.join(args.dir, "kata.json"), "w"), ensure_ascii=False)
    shutil.copy(mix, os.path.join(args.dir, "suara.wav"))
    shutil.rmtree(work, ignore_errors=True)
    nf = 1 + round(timing["total"] * FPS)
    log(f"total {timing['total']:.1f} s, {nf} frame")
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            f.write(f"frames={nf}\nstory={story['id']}\nskip=0\n")


# --- overlays ---------------------------------------------------------------------------------------
def team_chips(img, story, lt):
    import mbahwowo as mw
    from PIL import ImageDraw
    import tetangga as tg
    d = ImageDraw.Draw(img)
    f = mw.fred(50)
    y = 600
    for k, p in enumerate((story["a"], story["b"])):
        if lt < 0.4 + k * 0.25:
            continue
        s = mw.ease_pop((lt - 0.4 - k * 0.25) / 0.35)
        txt = f"TIM {p['nama'].upper()}"
        tw = d.textlength(txt, font=f)
        cx = 1080 * (0.28 if k == 0 else 0.72)
        d.rounded_rectangle((cx - tw / 2 - 30, y, cx + tw / 2 + 30, y + 84 * s), radius=42, fill=tg.SHIRT[p["rupa"]],
                            outline=(255, 255, 255), width=6)
        if s > 0.6:
            d.text((cx - tw / 2, y + 14), txt, font=f, fill=(255, 255, 255))
    if lt > 0.65:
        d.text((540 - d.textlength("vs", font=f) / 2, y + 14), "vs", font=f, fill=(255, 246, 226))


def compose(frames, story, timing, words, voice_wav, out):
    import numpy as np
    from PIL import Image
    import tempel
    import tetangga as tg
    W, H = tempel.W, tempel.H
    segs = {str(s["seg"]): s for s in timing["segs"]}
    keys = {k.lower() for k in story["mbah"]["kunci"]}
    groups = tempel._chunks(words)
    ejek, twist, outro = segs["3"], segs["5"], segs["outro"]
    B = story["b"]
    tmp = out + ".frames"
    os.makedirs(tmp, exist_ok=True)
    for i, fp in enumerate(frames):
        t = (int(os.path.splitext(os.path.basename(fp))[0]) - 1) / FPS     # Blender numbers frames from 1
        img = Image.open(fp).convert("RGB").resize((W, H), Image.LANCZOS)
        img = tempel.vignette_top(img).convert("RGBA")
        tg.header(img, story, small=t >= segs["0"]["end"])
        if ejek["start"] <= t < ejek["end"]:
            tg.phone(img, B["nama"], tg.SHIRT[B["rupa"]], ejek["pesan"] or story["beats"][3]["pesan"],
                     t - ejek["start"], 170)
        if twist["start"] <= t < twist["start"] + 1.8:
            tg.tunggu(img, t - twist["start"])
        if t >= outro["start"]:
            team_chips(img, story, t - outro["start"])
        caption_t = t if not (twist["start"] <= t < twist["start"] + 1.0) else -1
        tempel.caption_words(img, caption_t, groups, keys)
        tempel.badge(img)
        img.convert("RGB").save(os.path.join(tmp, f"{i:05d}.jpg"), quality=92)
    dur = len(frames) / FPS
    wav = out + ".bed.wav"
    with wave.open(wav, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(44100)
        w.writeframes(np.zeros(int(dur * 44100), dtype=np.int16).tobytes())
    sfx = os.path.join(ROOT, "assets", "sfx")
    inputs = ["-i", voice_wav, "-i", wav]
    filt, mixin = [], ["[1:a]", "[2:a]"]
    k = 3
    cues = [(segs[x]["start"], "whoosh.wav", 0.45) for x in ("1", "2", "3", "mbah")]
    cues += [(ejek["start"] + 0.05, "pop.wav", 0.6), (twist["start"], "sting.wav", 0.7),
             (segs["6"]["start"], "whoosh.wav", 0.45)]
    for at, name, vol in cues:
        path = os.path.join(sfx, name)
        if not os.path.exists(path):
            continue
        inputs += ["-i", path]
        ms = int(at * 1000)
        filt.append(f"[{k}:a]adelay={ms}|{ms},volume={vol}[c{k}]")
        mixin.append(f"[c{k}]")
        k += 1
    fc = ";".join(filt + ["".join(mixin) + f"amix=inputs={len(mixin)}:duration=first:normalize=0[a]"])
    cmd = ["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(tmp, "%05d.jpg"),
           *inputs, "-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-pix_fmt", "yuv420p",
           "-crf", "19", "-c:a", "aac", "-b:a", "160k", "-shortest", out]
    subprocess.run(cmd, check=True)
    shutil.rmtree(tmp, ignore_errors=True)
    os.remove(wav)


def gabung(args):
    timing = json.load(open(os.path.join(args.dir, "waktu.json"), encoding="utf-8"))
    words = json.load(open(os.path.join(args.dir, "kata.json"), encoding="utf-8"))
    story = timing["cerita"]
    frames = sorted(glob.glob(os.path.join(args.frames, "**", "*.png"), recursive=True),
                    key=lambda p: int(os.path.splitext(os.path.basename(p))[0]))
    log(len(frames), "frame")
    compose(frames, story, timing, words, os.path.join(args.dir, "suara.wav"), args.out)
    # the cover: the twist, once the surprise has landed
    s = next(x for x in timing["segs"] if x["seg"] == 5)
    pick = 1 + round((s["start"] + (s["end"] - s["start"]) * 0.55) * FPS)
    best = min(frames, key=lambda p: abs(int(os.path.splitext(os.path.basename(p))[0]) - pick))
    shutil.copy(best, os.path.join(args.dir, "sampul_dasar.png"))
    log("video:", args.out)


def unggah(args):
    import jadwal
    import promosi
    import tetangga as tg
    token = os.environ.get("YOUTUBE_TOKEN_JSON_SEMESTA", "").strip()
    if not token:
        log("(info) Secret YOUTUBE_TOKEN_JSON_SEMESTA belum diisi, upload dilewati.")
        return
    timing = json.load(open(os.path.join(args.dir, "waktu.json"), encoding="utf-8"))
    story = timing["cerita"]
    from yt_auth import youtube_client
    yt = youtube_client(token, log=log)
    vid_id = tg.upload(yt, args.video, story)
    jadwal.tandai("parodi")
    state = json.load(open(tg.STATE, encoding="utf-8")) if os.path.exists(tg.STATE) else {"used": [], "n": 0}
    n = state.get("n", 0)
    if story.get("sumber") != "gemini":
        state.setdefault("used", []).append(story["id"])
    state["n"] = n + 1
    state.setdefault("history", []).append({"id": story["id"], "judul": story["judul"], "video_id": vid_id,
                                            "gaya": "3d"})
    with open(tg.STATE, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=1)
    # cover and first comment; a failure here never undoes the upload
    try:
        from PIL import Image
        base = Image.open(os.path.join(args.dir, "sampul_dasar.png")).convert("RGB").resize((1080, 1920))
        path = promosi.sampul(base, "parodi", promosi.hook_parodi(story, n), os.path.join(args.dir, "sampul.jpg"),
                              (540, 1150), mbah=True)
        promosi.pasang_sampul(yt, vid_id, path)
        a, b = story["a"]["nama"], story["b"]["nama"]
        promosi.komentar(yt, vid_id, f"Kamu tim {a} atau tim {b}? 👇 Tulis TIM {a.upper()} atau TIM {b.upper()}!")
    except Exception as e:      # noqa: BLE001
        log("(peringatan) sampul/komentar gagal:", e)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("suara")
    p.add_argument("dir")
    p.add_argument("--story")
    p.add_argument("--silent", action="store_true")
    p.add_argument("--bank-only", action="store_true")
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
