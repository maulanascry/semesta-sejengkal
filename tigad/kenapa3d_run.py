"""The 3D "Kenapa Ya?" video, step by step (each step is its own GitHub Actions job).

    python tigad/kenapa3d_run.py suara  DIR [--story ID] [--silent]   narrator voice + timings -> DIR
    blender ... -P tigad/kenapa3d.py -- DIR/waktu.json FRAMES 720 1280 dariA-B          (render, in chunks)
    python tigad/kenapa3d_run.py gabung DIR FRAMES OUT.mp4             overlays + sound -> mp4
    python tigad/kenapa3d_run.py unggah DIR OUT.mp4                    YouTube (private + publishAt)

The voice comes first, because the 3D scene is animated to it: every shot starts and ends on its line.
"""
import argparse
import glob
import json
import os
import random
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)

FPS = 24
CERITA = {"kerupuk-mengembang", "bawang-nangis", "es-teh-berkeringat", "kucing-motor",
          "aspal-basah", "sambal-air", "nasi-semalam", "nyamuk-pilih", "ayam-kokok", "telur-asin", "layangan-angin", "es-batu-mengapung", "putri-malu", "kipas-adem"}      # stories that have their 3D choreography written


def log(*a):
    print(*a, flush=True)


def suara(args):
    import kenapa as kn
    os.makedirs(args.dir, exist_ok=True)
    bank = [kn.check_story(s) for s in json.load(open(kn.BANK, encoding="utf-8"))]
    state = json.load(open(kn.STATE, encoding="utf-8")) if os.path.exists(kn.STATE) else {"used": [], "n": 0}
    n = state.get("n", 0)
    if args.story:
        story = next(s for s in bank if s["id"] == args.story)
    else:
        left = [s for s in bank if s["id"] in CERITA and s["id"] not in state.get("used", [])]
        if not left and args.auto:
            # a scheduled run never reposts a story: no new 3D story means no video today
            log("(info) Semua cerita 3D sudah tayang, slot ini dilewati.")
            if os.environ.get("GITHUB_OUTPUT"):
                with open(os.environ["GITHUB_OUTPUT"], "a") as f:
                    f.write("skip=1\nstok=0\n")
            return
        story = random.Random(n * 7919 + 53).choice(left or [s for s in bank if s["id"] in CERITA])
        if args.auto and os.environ.get("GITHUB_OUTPUT"):
            # stories still unused after this one, so the workflow can warn when the stock runs low
            with open(os.environ["GITHUB_OUTPUT"], "a") as f:
                f.write(f"stok={max(0, len(left) - 1)}\n")
    log("cerita:", story["id"], "|", story["judul"])
    scenes = kn.build_script(story, n * 31 + len(story["id"]))
    import kokbeda
    import semesta_voice
    kokbeda.MOODS.update({"mbah": ("-12%", "-14Hz"), "lucu": ("+8%", "+2Hz")})
    semesta_voice.install(kokbeda)
    work = os.path.join(args.dir, "kerja")
    os.makedirs(work, exist_ok=True)
    timeline, voice, mix, total = semesta_voice.build_audio(kokbeda, {"object": "kenapa", "scenes": scenes}, work,
                                                            silent=args.silent)
    segs = []
    for sc, tl in zip(scenes, timeline):
        b = sc["beat"]
        bt = story["beats"][b] if isinstance(b, int) else {}
        segs.append({"seg": b, "jenis": bt.get("jenis", b), "text": sc["narration"], "pesan": bt.get("pesan", ""),
                     "start": round(tl["start"], 3), "end": round(tl["start"] + tl["dur"], 3)})
        log(f"  {b}: {tl['start']:.2f}-{tl['start'] + tl['dur']:.2f}  {sc['narration'][:60]}")
    timing = {"fps": FPS, "story": story["id"], "segs": segs, "total": round(total + 0.6, 3), "n": n}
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


def gabung(args):
    import tempel
    timing = json.load(open(os.path.join(args.dir, "waktu.json"), encoding="utf-8"))
    words = json.load(open(os.path.join(args.dir, "kata.json"), encoding="utf-8"))
    story = next(s for s in json.load(open(os.path.join(ROOT, "data", "kenapa.json"), encoding="utf-8"))
                 if s["id"] == timing["story"])
    frames = sorted(glob.glob(os.path.join(args.frames, "**", "*.png"), recursive=True),
                    key=lambda p: int(os.path.splitext(os.path.basename(p))[0]))
    log(len(frames), "frame")
    tempel.compose(frames, story, timing, words, os.path.join(args.dir, "suara.wav"), args.out)
    # the cover: the cracker in full bloom in the wok
    a, b = next((s["start"], s["end"]) for s in timing["segs"] if s["seg"] == 0)
    pick = 1 + round((a + (b - a) * 0.7) * FPS)
    best = min(frames, key=lambda p: abs(int(os.path.splitext(os.path.basename(p))[0]) - pick))
    shutil.copy(best, os.path.join(args.dir, "sampul_dasar.png"))
    log("video:", args.out)


def unggah(args):
    import jadwal
    import kenapa as kn
    import promosi
    token = os.environ.get("YOUTUBE_TOKEN_JSON_SEMESTA", "").strip()
    if not token:
        log("(info) Secret YOUTUBE_TOKEN_JSON_SEMESTA belum diisi, upload dilewati.")
        return
    timing = json.load(open(os.path.join(args.dir, "waktu.json"), encoding="utf-8"))
    story = next(s for s in json.load(open(kn.BANK, encoding="utf-8")) if s["id"] == timing["story"])
    from yt_auth import youtube_client
    yt = youtube_client(token, log=log)
    vid_id = kn.upload(yt, args.video, story)
    jadwal.tandai("kenapa")
    state = json.load(open(kn.STATE, encoding="utf-8")) if os.path.exists(kn.STATE) else {"used": [], "n": 0}
    n = state.get("n", 0)
    state.setdefault("used", []).append(story["id"])
    state["n"] = n + 1
    state.setdefault("history", []).append({"id": story["id"], "judul": story["judul"], "video_id": vid_id,
                                            "gaya": "3d"})
    with open(kn.STATE, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=1)
    # cover and first comment; a failure here never undoes the upload
    try:
        from PIL import Image
        base = Image.open(os.path.join(args.dir, "sampul_dasar.png"))
        hook = story["judul"].rstrip(" ?!.") + "? 🤔"
        path = promosi.sampul(base, "kenapa", hook, os.path.join(args.dir, "sampul.jpg"), (540, 1200),
                              accent=(30, 170, 150), mbah=True)
        promosi.pasang_sampul(yt, vid_id, path)
        promosi.komentar(yt, vid_id, "Kamu sudah tahu jawabannya sebelum nonton? 👇 Tulis SUDAH atau BELUM. "
                                     "Mau ditanyain \"kenapa\" soal apa lagi? Tulis juga!")
    except Exception as e:      # noqa: BLE001
        log("(peringatan) sampul/komentar gagal:", e)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("suara")
    p.add_argument("dir")
    p.add_argument("--story")
    p.add_argument("--silent", action="store_true")
    p.add_argument("--auto", action="store_true")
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
