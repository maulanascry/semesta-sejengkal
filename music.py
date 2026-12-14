"""Background music: Shellora Labs' own compositions in assets/music (made by tools/make_music.py).

Shorts pick one track per video; long-form episodes get a music bed that follows the story
(adventure while exploring, sneaky pizzicato for science, boss battle, soft piano for emotional beats).
Set BGM_TRACK=<name> to force a track, or BGM_CUSTOM=1 to use your own bgm.mp3 instead (copyright is your risk).
"""
import os
import subprocess

MUSIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "music")
TRACKS = ["lab_bounce", "sneaky_science", "tiny_adventure", "boss_battle", "soft_moment"]
SHORTS_TRACKS = ["lab_bounce", "sneaky_science"]
LEVEL = {"lab_bounce": 1.0, "sneaky_science": 1.0, "tiny_adventure": 0.9, "boss_battle": 0.85, "soft_moment": 1.1}


def track_path(name):
    p = os.path.join(MUSIC_DIR, f"{name}.mp3")
    return p if os.path.exists(p) else None


def pick_short_track(topic):
    if os.environ.get("BGM_CUSTOM") == "1":
        for f in ("bgm.mp3", "bgm_tiktok.mp3"):
            if os.path.exists(f):
                return f
    forced = os.environ.get("BGM_TRACK")
    if forced and track_path(forced):
        return track_path(forced)
    name = SHORTS_TRACKS[sum(map(ord, topic or "x")) % len(SHORTS_TRACKS)]
    return track_path(name)


def scene_mood(sc, in_boss):
    kind = sc.get("kind", "story")
    if kind in ("title", "rating", "cliffhanger"):
        return "lab_bounce"
    if kind in ("map", "return"):
        return "tiny_adventure"
    if sc.get("shello_expression") == "sad" or (sc.get("pause", 0) >= 1.5 and sc.get("shello_expression") in ("sad", "thinking")):
        return "soft_moment"
    if in_boss:
        return "boss_battle"
    if sc.get("shot") == "diagram" or sc.get("shello_action") == "think":
        return "sneaky_science"
    return "tiny_adventure"


def plan_cues(scenes):
    """[(mood, start, duration)] with short flickers merged so music doesn't change every few seconds."""
    raw, in_boss, t = [], False, 0.0
    for sc in scenes:
        if "BOSS" in (sc.get("chapter") or "").upper() or "boss" in (sc.get("cast") or []):
            in_boss = True
        if (sc.get("status") or {}).get("title", "").upper().startswith("LEVEL") or sc.get("kind") == "cliffhanger":
            in_boss = False
        raw.append([scene_mood(sc, in_boss), t, sc["_dur"]])
        t += sc["_dur"]
    cues = []
    for mood, start, dur in raw:
        if cues and (cues[-1][0] == mood or dur < 6.0):
            cues[-1][2] += dur
        else:
            cues.append([mood, start, dur])
    # a cue shorter than 8s gets absorbed by its neighbour
    merged = []
    for c in cues:
        if merged and c[2] < 8.0:
            merged[-1][2] += c[2]
        else:
            merged.append(c)
    return [tuple(c) for c in merged]


def build_music_bed(scenes, total, workdir):
    """Render a continuous music track that follows the episode's moods. Returns wav path or None."""
    cues = plan_cues(scenes)
    if not cues or not all(track_path(m) for m, _, _ in cues):
        return None
    pos = {m: 0.0 for m in TRACKS}
    parts = []
    for i, (mood, start, dur) in enumerate(cues):
        out = os.path.join(workdir, f"music_{i}.wav")
        fade_out = max(0.1, dur - 0.9)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-stream_loop", "-1", "-ss", f"{pos[mood]:.2f}", "-i", track_path(mood),
                        "-t", f"{dur:.3f}", "-af", f"volume={LEVEL[mood]},afade=t=in:d=0.7,afade=t=out:st={fade_out:.2f}:d=0.9",
                        "-ar", "44100", "-ac", "2", "-sample_fmt", "s16", out], check=True)
        pos[mood] += dur
        parts.append(out)
    lst = os.path.join(workdir, "music_list.txt")
    with open(lst, "w") as f:
        f.writelines(f"file '{os.path.abspath(p)}'\n" for p in parts)
    bed = os.path.join(workdir, "music_bed.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-t", f"{total:.3f}", bed], check=True)
    return bed, cues
