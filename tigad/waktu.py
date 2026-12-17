"""Timing for a 3D "Kenapa Ya?" video: which narration line plays when.

The 3D scene is animated to the voice, so the voice comes first. In the real pipeline the timings come from
the narrator audio (kenapa3d_run.py writes them). For a quick look without a voice, estimate() spreads the
lines at a natural reading speed.

    python tigad/waktu.py STORY_ID OUT.json      -> estimated timings for one story
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
GAP = 0.35            # pause between two lines
WPS = 2.75            # words per second of a lively Indonesian narrator


def story(sid):
    with open(os.path.join(ROOT, "data", "kenapa.json"), encoding="utf-8") as f:
        for s in json.load(f):
            if s["id"] == sid:
                return s
    raise SystemExit(f"cerita {sid} tidak ada")


def lines(s, gibberish="Kerupukh wowo... uap-uap mekrok, jebrot!"):
    """The narration lines in order, as the 2D kenapa.py builds them."""
    out = [{"seg": i, "jenis": b["jenis"], "text": b["teks"], "pesan": b.get("pesan", "")}
           for i, b in enumerate(s["beats"])]
    out.append({"seg": "mbah", "jenis": "mbah", "text": gibberish})
    out.append({"seg": "outro", "jenis": "outro",
                "text": f"{s['mbah']['arti']} Kamu sudah tahu sebelumnya? Tulis SUDAH atau BELUM di komentar."})
    return out


def _len(text):
    w = len(text.split())
    stops = len(re.findall(r"[.!?]", text))
    commas = len(re.findall(r"[,;:]", text))
    return w / WPS + 0.32 * stops + 0.15 * commas


def estimate(s, lead=0.25):
    t = lead
    segs = []
    for ln in lines(s):
        dur = _len(ln["text"]) * (1.25 if ln["seg"] == "mbah" else 1.0)
        segs.append(dict(ln, start=round(t, 3), end=round(t + dur, 3)))
        t += dur + GAP
    return {"fps": 24, "story": s["id"], "segs": segs, "total": round(t + 0.6, 3)}


if __name__ == "__main__":
    tm = estimate(story(sys.argv[1]))
    with open(sys.argv[2], "w", encoding="utf-8") as f:
        json.dump(tm, f, ensure_ascii=False, indent=1)
    for sg in tm["segs"]:
        print(f"{sg['seg']!s:6} {sg['start']:6.2f} - {sg['end']:6.2f}  {sg['text'][:60]}")
    print("total", tm["total"])
