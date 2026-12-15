"""Narrator voice for Semesta Sejengkal.

Gemini TTS (natural, expressive storyteller) when GEMINI_API_KEY is set, otherwise edge-tts.
The whole episode uses one engine: if Gemini fails on any line, every line is redone with edge-tts,
so the voice never switches mid-episode.

Env:
  GEMINI_API_KEY        enables Gemini TTS
  SEMESTA_TTS           "gemini" (default when a key is set) or "edge"
  SEMESTA_TTS_VOICE     Gemini prebuilt voice, default "Achird" (friendly male storyteller)
  SEMESTA_TTS_MODEL     force a model id; default: newest flash TTS model the key can use
"""
import base64
import os
import re
import subprocess
import time

import requests

API = "https://generativelanguage.googleapis.com/v1beta"
STYLE = {
    "happy": ("Bacakan seperti pendongeng YouTube Shorts yang santai, hangat dan ekspresif, kayak lagi cerita seru ke "
              "teman. Tempo agak cepat, intonasi naik turun, jangan datar dan jangan kaku"),
    "mikir": ("Bacakan seperti pendongeng YouTube Shorts yang santai dan hangat, nadanya bikin penasaran lalu akrab "
              "waktu mengajak penonton memilih. Jangan datar dan jangan kaku"),
    # Kata Mbah Wowo (mbahwowo.py): an old sage speaking a made-up language, and his cheerful translator
    "mbah": ("Ucapkan seperti kakek sakti yang serius, dramatis dan penuh wibawa, suara berat dan agak serak, pelan, "
             "dengan jeda dan penekanan kocak. Kata-katanya memang bahasa karangan, baca saja bunyinya dengan yakin"),
    # Parodi Pulau (tetangga.py): the same young narrator, telling a silly story with comic timing
    "lucu": ("Bacakan seperti pendongeng YouTube Shorts yang kocak dan santai, kayak lagi cerita gosip lucu ke teman. "
             "Kasih jeda dramatis sebelum 'tapi tunggu dulu' dan sebelum lucunya. Tempo agak cepat, ekspresif, "
             "jangan datar dan jangan kaku"),
    "arti": ("Bacakan seperti penerjemah muda yang santai, ceria dan agak geli, kayak lagi ngasih tahu fakta seru ke "
             "teman. Tempo agak cepat, jangan datar dan jangan kaku"),
}
# a different voice for some moods (Gemini voice, edge-tts voice); other moods use the default voices
MOOD_VOICE = {
    "mbah": (os.environ.get("MBAH_WOWO_VOICE") or "Algenib", "id-ID-ArdiNeural"),
    "arti": (os.environ.get("MBAH_WOWO_ARTI_VOICE") or "Aoede", "id-ID-GadisNeural"),
}
MOOD_VOICE["lucu"] = MOOD_VOICE["arti"]


def log(*a):
    print(*a, flush=True)


def _models(key):
    forced = os.environ.get("SEMESTA_TTS_MODEL")
    if forced:
        return [forced]
    found = []
    try:
        res = requests.get(f"{API}/models?key={key}&pageSize=200", timeout=30)
        for m in res.json().get("models", []):
            name = m.get("name", "").split("/")[-1]
            if "tts" in name.lower() and "generateContent" in m.get("supportedGenerationMethods", []):
                found.append(name)
    except Exception as ex:
        log("daftar model TTS gagal:", ex)

    def rank(n):
        v = re.findall(r"(\d+(?:\.\d+)?)", n)
        return (("flash" in n) and ("lite" not in n), float(v[0]) if v else 0.0)

    found.sort(key=rank, reverse=True)
    return list(dict.fromkeys(found + ["gemini-3.1-flash-tts-preview", "gemini-2.5-flash-preview-tts"]))


def _gemini_line(text, mood, out_mp3, key, models):
    voice = MOOD_VOICE.get(mood, (os.environ.get("SEMESTA_TTS_VOICE") or "Achird",))[0]
    prompt = f"{STYLE.get(mood, STYLE['happy'])}:\n{text}"
    body = {"contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"responseModalities": ["AUDIO"],
                                 "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}}
    last = None
    for attempt in range(4):
        for model in models:
            try:
                res = requests.post(f"{API}/models/{model}:generateContent?key={key}", json=body, timeout=180)
                if res.status_code == 200:
                    part = res.json()["candidates"][0]["content"]["parts"][0]["inlineData"]
                    pcm = base64.b64decode(part["data"])
                    rate = int((re.search(r"rate=(\d+)", part.get("mimeType", "")) or [None, "24000"])[1])
                    raw = out_mp3 + ".pcm"
                    with open(raw, "wb") as f:
                        f.write(pcm)
                    # trim the silence Gemini leaves at both ends, then encode
                    trim = ("silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
                            "silenceremove=start_periods=1:start_threshold=-45dB,areverse")
                    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "s16le", "-ar", str(rate), "-ac", "1",
                                    "-i", raw, "-af", trim, "-ar", "44100", "-b:a", "160k", out_mp3], check=True)
                    os.remove(raw)
                    models[:] = [model] + [m for m in models if m != model]
                    return
                last = f"{model}: HTTP {res.status_code} {res.text[:160]}"
                if res.status_code == 429:
                    time.sleep(20 + attempt * 15)
            except Exception as ex:
                last = f"{model}: {ex}"
        time.sleep(3)
    raise RuntimeError(last)


def _dur(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                          "default=noprint_wrappers=1:nokey=1", path], capture_output=True, text=True).stdout
    return float(out.strip() or 0)


def _estimate_words(text, dur):
    """Gemini gives no word timings: spread the words over the line by length, with room for pauses."""
    ws = text.split()
    weight = [len(re.sub(r"[^\w]", "", w)) + 2 + (4 if re.search(r"[.,!?;:]$", w) else 0) for w in ws]
    tot = sum(weight) or 1
    out, t = [], 0.0
    for w, k in zip(ws, weight):
        step = dur * k / tot
        out.append((w, t, t + step * 0.92))
        t += step
    return out


def install(kokbeda):
    """Swap kokbeda.synthesize for Gemini TTS on this run, when a key is set."""
    key = os.environ.get("GEMINI_API_KEY")
    engine = (os.environ.get("SEMESTA_TTS") or ("gemini" if key else "edge")).lower()
    plain = kokbeda.synthesize
    default_voice = kokbeda.VOICE

    def edge(text, out_mp3, mood):
        kokbeda.VOICE = MOOD_VOICE[mood][1] if mood in MOOD_VOICE else default_voice
        try:
            return plain(text, out_mp3, mood)
        finally:
            kokbeda.VOICE = default_voice

    if engine != "gemini" or not key:
        kokbeda.synthesize = edge
        log("suara: edge-tts", kokbeda.VOICE)
        return
    models = _models(key)
    state = {"ok": True}

    def synthesize(text, out_mp3, mood):
        if state["ok"]:
            try:
                _gemini_line(text, mood, out_mp3, key, models)
                return _estimate_words(text, _dur(out_mp3))
            except Exception as ex:
                log("Gemini TTS gagal, pakai edge-tts:", ex)
                state["ok"] = False
                raise _Restart()
        return edge(text, out_mp3, mood)

    kokbeda.synthesize = synthesize
    kokbeda._semesta_state = state
    log("suara: Gemini TTS", models[:2], os.environ.get("SEMESTA_TTS_VOICE") or "Achird")


class _Restart(Exception):
    """Raised once when Gemini fails mid-episode, so the caller redoes every line with edge-tts."""


def build_audio(kokbeda, data, work, silent=False):
    try:
        return kokbeda.build_audio(data, work, silent=silent)
    except _Restart:
        return kokbeda.build_audio(data, work, silent=silent)
