"""Audio helpers: mouth envelope for lip-sync and the comedy SFX track (pure Python, no numpy)."""
import math
import os
import wave
from array import array

SFX_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "sfx")
RATE = 44100


def _read_mono(path):
    with wave.open(path, "rb") as w:
        ch, width, rate, n = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
        raw = w.readframes(n)
    if width != 2:
        return array("h"), rate
    data = array("h", raw)
    return (data[::ch] if ch > 1 else data), rate


def wav_envelope(path, fps, n_frames):
    """Per-video-frame mouth openness 0..1 from voice loudness, with fast attack / slow release."""
    mono, rate = _read_mono(path)
    if not mono:
        return [0.0] * n_frames
    hop = rate / fps
    raw = []
    for i in range(n_frames):
        a, b = int(i * hop), int((i + 1) * hop)
        seg = mono[a:b:3]
        raw.append(math.sqrt(sum(x * x for x in seg) / len(seg)) if seg else 0.0)
    voiced = sorted(v for v in raw if v > 200)
    ref = voiced[int(len(voiced) * 0.9)] if voiced else 1.0
    out, cur = [], 0.0
    for v in raw:
        target = max(0.0, min(1.0, (v / ref - 0.12) * 1.35))
        cur = cur + (target - cur) * (0.75 if target > cur else 0.35)
        out.append(cur)
    return out


def words_envelope(words, fps, n_frames):
    """Fallback lip-sync from word timings (silent test renders)."""
    out = []
    for i in range(n_frames):
        t = i / fps
        on = any(s <= t < e for _, s, e in words)
        out.append(0.45 + 0.4 * abs(math.sin(t * 17)) if on else 0.0)
    return out


def build_sfx_track(events, total_sec, out_path):
    """events: list of (time_sec, sfx_name, gain). Writes a stereo 16-bit WAV."""
    n = int(total_sec * RATE) + 1
    track = array("h", bytes(4 * n))          # stereo interleaved
    cache = {}
    for t0, name, gain in events:
        path = os.path.join(SFX_DIR, f"{name}.wav")
        if not os.path.exists(path):
            continue
        if name not in cache:
            with wave.open(path, "rb") as w:
                cache[name] = array("h", w.readframes(w.getnframes())) if w.getnchannels() == 2 else None
        s = cache[name]
        if s is None:
            continue
        off = int(max(0.0, t0) * RATE) * 2
        end = min(len(track), off + len(s))
        for j in range(off, end):
            v = track[j] + int(s[j - off] * gain)
            track[j] = 32767 if v > 32767 else (-32768 if v < -32768 else v)
    with wave.open(out_path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(track.tobytes())
    return out_path
