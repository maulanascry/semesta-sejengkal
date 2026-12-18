"""Narrator voice for Semesta Sejengkal.

Gemini TTS (natural, expressive storyteller) when GEMINI_API_KEY is set, otherwise edge-tts.
The whole episode uses one engine: if Gemini fails on any line, every line is redone with edge-tts,
so the voice never switches mid-episode.

Env:
  GEMINI_API_KEY        enables Gemini TTS
  SEMESTA_TTS           "gemini" (default when a key is set) or "edge"
  SEMESTA_TTS_VOICE     Gemini prebuilt voice, default "Achird" (friendly male storyteller)
  SEMESTA_TTS_MODEL     force a model id; default: the tested models in TESTED (never a model found by listing)
"""
import base64
import os
import re
import subprocess
import time

import requests

API = "https://generativelanguage.googleapis.com/v1beta"
# Short English directions: the TTS models follow them and do not read them out (long Indonesian directions
# were sometimes read aloud along with the line). The line itself stays Indonesian.
STYLE = {
    "happy": "Say this in Indonesian like a cheeky, sarcastic YouTube Shorts storyteller with attitude, fast, punchy, never flat",
    "mikir": "Say this in Indonesian like a smug know-it-all teasing the listener, fast, with sly pauses, never flat",
    "mbah": "Say this like a grave, dramatic old sage with a deep raspy voice, slow, with comic pauses",
    "lucu": "Say this in Indonesian like a cheeky, sarcastic comedian gossiping and roasting everyone, fast, very expressive",
    "arti": "Say this in Indonesian like a cheeky young translator who finds this ridiculous, fast, sarcastic",
    # emotions a line can ask for (the "emosi" field of a story beat)
    "nyolot": "Say this in Indonesian like a smug, sarcastic comedian roasting the listener, fast, cocky, punchy",
    "ngamuk": "Say this in Indonesian like a comedian who is totally fed up and ranting, loud, fast, exasperated, comically over the top",
    "sedih": "Say this in Indonesian in a comically melodramatic, heartbroken voice, almost sobbing, a little slower",
    "heboh": "Say this in Indonesian like a shocked, hyped comedian who cannot believe it, loud, fast, high energy",
    "bisik": "Say this in Indonesian as a sly, gossipy stage whisper, sharing a juicy secret, fast",
}
EMOSI = ("nyolot", "ngamuk", "sedih", "heboh", "bisik")
# edge-tts fallback (rate, pitch) for those emotions
EDGE_EMOSI = {"nyolot": ("+12%", "+2Hz"), "ngamuk": ("+16%", "+8Hz"), "sedih": ("-4%", "-6Hz"),
              "heboh": ("+16%", "+12Hz"), "bisik": ("+6%", "-4Hz")}


def mood_of(beat, default="lucu"):
    """The voice mood for a story beat: its "emosi" when it names a known one, else the default."""
    e = (beat or {}).get("emosi")
    return e if e in EMOSI else default


# a different voice for some moods (Gemini voice, edge-tts voice); other moods use the default voices.
# 17 Dec 2026, the owner: narrators are male only (the female voice sounded stiff), so the translator
# ("arti") and the funny narrator ("lucu") use the main male narrator too.
NARRATOR = os.environ.get("SEMESTA_TTS_VOICE") or "Achird"
MOOD_VOICE = {
    "mbah": (os.environ.get("MBAH_WOWO_VOICE") or "Algenib", "id-ID-ArdiNeural"),
    "arti": (os.environ.get("MBAH_WOWO_ARTI_VOICE") or NARRATOR, "id-ID-ArdiNeural"),
}
MOOD_VOICE["lucu"] = MOOD_VOICE["arti"]


def log(*a):
    print(*a, flush=True)


# Only TTS models we have listened to. 18 Dec 2026: a newer model found by listing (gemini-3.8-flash-tts) read
# the English style direction aloud ("Say this in Indonesian like ..."), so models are never picked by listing.
TESTED = ("gemini-2.5-flash-preview-tts", "gemini-3.1-flash-tts-preview")


def _models(key):
    forced = os.environ.get("SEMESTA_TTS_MODEL")
    if forced:
        return [forced]
    # 17 Dec 2026: 2.5 flash reads our lines at a lively pace; 3.1 reads them slower but cleanly
    return list(TESTED)


_HABIS = set()      # models whose quota ran out during this run


def _expected(text, mood):
    """About how long a lively narrator takes for this line, in seconds."""
    w = len(text.split())
    stops = len(re.findall(r"[.!?]", text)) + 0.5 * text.count(",") + 0.5 * text.count("...")
    t = w / 2.2 + 0.35 * stops
    return t * (1.5 if mood == "mbah" else 1.2 if mood == "sedih" else 1.0)


# words from the English directions above; a take whose transcript holds two of them read the direction aloud
_ARAH_KATA = {"say", "this", "indonesian", "like", "comedian", "storyteller", "sarcastic", "cheeky", "roasting",
              "listener", "punchy", "whisper", "melodramatic", "exasperated", "youtube", "shorts", "attitude",
              "smug", "cocky", "teasing", "gossiping", "translator", "sage", "raspy", "voice", "heartbroken",
              "sobbing", "hyped", "energy", "expressive", "ranting", "slower", "pauses", "never", "flat"}
_CEK = {"models": None, "why": ""}


def _cek_models(key):
    """Text models that can listen to audio: the flash models the key can use, newest first."""
    if _CEK["models"] is None:
        found = []
        try:
            res = requests.get(f"{API}/models?key={key}&pageSize=200", timeout=30)
            for m in res.json().get("models", []):
                name = m.get("name", "").split("/")[-1]
                low = name.lower()
                if "generateContent" in m.get("supportedGenerationMethods", []) and "flash" in low and not any(
                        x in low for x in ("tts", "image", "embedding", "computer", "robotics", "live")):
                    found.append(name)
        except Exception as ex:
            _CEK["why"] = f"daftar model: {ex}"

        def rank(n):
            v = re.search(r"(\d+(?:\.\d+)?)", n)
            return (-(float(v.group(1)) if v else 0), "lite" in n, "preview" in n or "exp" in n, len(n))

        found.sort(key=rank)
        _CEK["models"] = list(dict.fromkeys(found + ["gemini-flash-latest", "gemini-2.5-flash", "gemini-2.0-flash"]))
    return _CEK["models"]


def _bocor(text, mp3, key):
    """Is any English direction spoken in this take? Asks a Gemini text model for a transcript. Returns the
    leaked words, an empty list when clean, or None when no model could listen (the length check still holds)."""
    with open(mp3, "rb") as f:
        audio = base64.b64encode(f.read()).decode()
    body = {"contents": [{"parts": [
        {"inlineData": {"mimeType": "audio/mp3", "data": audio}},
        {"text": "Transcribe exactly every word spoken in this audio, in the language it is spoken. "
                 "Output only the transcript."}]}],
        "generationConfig": {"temperature": 0}}
    own = set(re.findall(r"[a-z]+", text.lower()))
    models = _cek_models(key)
    for model in list(models)[:5]:
        try:
            res = requests.post(f"{API}/models/{model}:generateContent?key={key}", json=body, timeout=90)
            if res.status_code != 200:
                _CEK["why"] = f"{model}: HTTP {res.status_code} {res.text[:120]}"
                if res.status_code in (404, 400) or "quota" in res.text.lower():
                    models.remove(model)         # this model cannot listen with this key: skip it next time
                continue
            parts = res.json()["candidates"][0]["content"]["parts"]
            said = " ".join(p.get("text", "") for p in parts)
        except Exception as ex:
            _CEK["why"] = f"{model}: {ex}"
            continue
        models[:] = [model] + [m for m in models if m != model]
        words = set(re.findall(r"[a-z]+", said.lower()))
        return sorted((words & _ARAH_KATA) - own)
    return None


def _gemini_line(text, mood, out_mp3, key, models):
    """One line of Gemini speech. A take far longer than the line needs (the direction read aloud, or a sleepy
    reading) is thrown away and tried again; after a few bad takes the caller falls back to edge-tts."""
    voice = MOOD_VOICE.get(mood, (NARRATOR,))[0]
    style = STYLE.get(mood, STYLE["happy"])
    cfg = {"responseModalities": ["AUDIO"],
           "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}
    forms = [("arah", {"contents": [{"parts": [{"text": f"{style}: {text}"}]}], "generationConfig": cfg})]
    limit = max(3.0, _expected(text, mood) * 1.45)
    last = None
    for attempt in range(3):
        for model in [m for m in models if m not in _HABIS]:
            for form, body in forms:
                try:
                    res = requests.post(f"{API}/models/{model}:generateContent?key={key}", json=body, timeout=180)
                    if res.status_code != 200:
                        last = f"{model}/{form}: HTTP {res.status_code} {res.text[:160]}"
                        if res.status_code == 429 and "quota" in res.text.lower():
                            _HABIS.add(model)        # this model's quota is used up today: try the next model
                        elif res.status_code == 429:
                            time.sleep(15)
                        continue
                    part = res.json()["candidates"][0]["content"]["parts"][0]["inlineData"]
                    pcm = base64.b64decode(part["data"])
                    rate = int((re.search(r"rate=(\d+)", part.get("mimeType", "")) or [None, "24000"])[1])
                    raw = out_mp3 + ".pcm"
                    with open(raw, "wb") as f:
                        f.write(pcm)
                    # trim the silence Gemini leaves at both ends, and shorten long pauses inside, then encode
                    trim = ("silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
                            "silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
                            "silenceremove=stop_periods=-1:stop_duration=0.5:stop_threshold=-45dB:stop_silence=0.3")
                    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "s16le", "-ar", str(rate), "-ac", "1",
                                    "-i", raw, "-af", trim, "-ar", "44100", "-b:a", "160k", out_mp3], check=True)
                    os.remove(raw)
                    dur = _dur(out_mp3)
                    if dur > limit:
                        last = f"{model}/{form}: {dur:.1f} s untuk baris yang cukup {limit / 1.45:.1f} s"
                        log("  suara terlalu panjang, ulang:", last)
                        continue
                    leak = _bocor(text, out_mp3, key)
                    if leak and len(leak) >= 2:
                        last = f"{model}/{form}: arahan bahasa Inggris ikut terbaca ({', '.join(leak[:5])})"
                        log("  suara bocor, ulang:", last)
                        continue
                    if leak is None:
                        log("  (info) cek ucapan tidak bisa jalan, hanya cek panjang:", _CEK["why"][:200])
                    want = _expected(text, mood) * 1.15
                    if dur > want:                   # a slow take: speed it up a little, never more than 1.25x
                        tempo = min(1.25, dur / want)
                        fast = out_mp3 + ".cepat.mp3"
                        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", out_mp3, "-af",
                                        f"atempo={tempo:.3f}", "-b:a", "160k", fast], check=True)
                        os.replace(fast, out_mp3)
                        dur = _dur(out_mp3)
                    log(f"  {model}/{form} {dur:.1f} s: {text[:50]}")
                    models[:] = [model] + [m for m in models if m != model]
                    return
                except Exception as ex:
                    last = f"{model}/{form}: {ex}"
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
    for k, v in EDGE_EMOSI.items():
        kokbeda.MOODS.setdefault(k, v)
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
