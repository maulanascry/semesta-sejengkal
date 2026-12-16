"""The first second: a flash-forward to the best moment, a big question over it, then a rewind into the story.

In the Shorts feed the video itself is the thumbnail, so the first frame has to stop the thumb.
Teaser wraps any video object with .frame(t, words); `peek` is a second, fresh copy of the same video
(the frame() of these classes keeps state about the last cut, so it cannot jump back in time).

    obj = pembuka.Teaser(main_obj, peek_obj, peek_at, "Siapa yang ketawa terakhir? 😱")
    mix = pembuka.audio(mix, work)        # a whoosh, then the story's sound 1.4 s later
    total += pembuka.T0
"""
import math
import os
import subprocess

from PIL import Image, ImageDraw, ImageFilter

T0 = 1.4          # length of the teaser
REWIND = 0.3      # the last part of it, the "tape rewinding" cut back to the start


def _ease(x):
    return 1 - (1 - min(1.0, max(0.0, x))) ** 3


class Teaser:
    def __init__(self, main, peek, peek_at, hook):
        self.main, self.peek, self.peek_at, self.hook = main, peek, peek_at, hook

    def frame(self, t, words):
        if t >= T0:
            return self.main.frame(t - T0, words)
        return self._teaser(t, words)

    def _teaser(self, t, words):
        import mbahwowo as mw
        import pulau_render as pr
        img = self.peek.frame(self.peek_at + t * 0.6, words).convert("RGB")
        W, H = img.size
        # punch-in zoom
        z = 1.16 - 0.12 * _ease(t / 0.5)
        cw, ch = int(W / z), int(H / z)
        img = img.crop(((W - cw) // 2, (H - ch) // 2, (W + cw) // 2, (H + ch) // 2)).resize((W, H))
        # dark band at the bottom for the question; the moment itself stays bright
        shade = Image.new("L", (W, H), 0)
        sd = ImageDraw.Draw(shade)
        for y in range(int(H * 0.68), H):
            sd.line((0, y, W, y), fill=int(215 * min(1, (y - H * 0.68) / (H * 0.12))))
        img = Image.composite(Image.new("RGB", (W, H), (14, 8, 24)), img, shade)
        d = ImageDraw.Draw(img)
        rewinding = t > T0 - REWIND
        emo = "".join(c for c in self.hook if ord(c) > 0x2000 and not c.isalnum())
        word = "".join(c for c in self.hook if not (ord(c) > 0x2000 and not c.isalnum())).strip().upper()
        pop = _ease((t - 0.05) / 0.25)
        tag_y = H * 0.76
        if pop > 0 and not rewinding:
            from promosi import _lines
            size = 118
            while True:
                font = mw.fred(int(size * (0.75 + 0.25 * pop)))
                lines = _lines(d, word, font, W * 0.88)
                if len(lines) <= 2 or size <= 76:
                    break
                size -= 8
            lh = font.size * 1.1
            y0 = H * 0.87 - lh * len(lines) / 2
            tag_y = y0 - 130
            for i, line in enumerate(lines):
                tw = d.textlength(line, font=font)
                col = (255, 222, 40) if i == len(lines) - 1 else (255, 255, 255)
                d.text(((W - tw) / 2, y0 + i * lh), line, font=font, fill=col, stroke_width=14,
                       stroke_fill=(24, 14, 30))
            if emo:
                e = pr.emoji(emo[0], int(150 * pop))
                if e is not None:
                    img.paste(e, (int(W / 2 - e.width / 2), int(y0 - e.height - 20)), e)
        f = mw.fred(40)
        tag = "NANTI..."
        tw = d.textlength(tag, font=f)
        d.rounded_rectangle((60, tag_y, tw + 112, tag_y + 70), radius=35, fill=(235, 40, 40))  # in the dark band,
        d.text((86, tag_y + 12), tag, font=f, fill=(255, 255, 255))                           # clear of captions
        if rewinding:                             # rewind: glitch lines, a white flash
            img = self._rewind(img, (t - (T0 - REWIND)) / REWIND)
        return img

    @staticmethod
    def _rewind(img, k):
        W, H = img.size
        out = img.copy()
        band = max(8, int(60 * (1 - k)))
        for y in range(0, H, band * 3):
            shift = int((math.sin(y * 0.013 + k * 20) * 90) * k)
            row = img.crop((0, y, W, min(H, y + band)))
            out.paste(row, (shift, y))
        d = ImageDraw.Draw(out)
        f = None
        try:
            import mbahwowo as mw
            f = mw.fred(90)
        except Exception:
            pass
        if f:
            txt = "BALIK KE AWAL"
            tw = d.textlength(txt, font=f)
            d.text(((W - tw) / 2, H * 0.78), txt, font=f, fill=(255, 255, 255), stroke_width=10,
                   stroke_fill=(24, 14, 30))
        flash = Image.new("RGB", (W, H), (255, 255, 255))
        return Image.blend(out.filter(ImageFilter.GaussianBlur(2 * k)), flash, max(0.0, (k - 0.6) / 0.4) * 0.85)


def audio(mix, work):
    """A whoosh during the teaser, then the original mix, delayed by T0."""
    if not mix or not os.path.exists(mix):
        return mix
    out = os.path.join(work, "mix_pembuka.wav")
    ms = int(T0 * 1000)
    filt = (f"anoisesrc=d={T0}:c=pink:a=0.32:r=44100,highpass=f=300,lowpass=f=5000,"
            f"afade=t=in:d={T0 - 0.35},afade=t=out:st={T0 - 0.3}:d=0.3,aformat=channel_layouts=stereo[w];"
            f"[0:a]adelay=delays={ms}:all=1[m];[w][m]amix=inputs=2:duration=longest:normalize=0[a]")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", mix, "-filter_complex", filt, "-map", "[a]",
                    "-ar", "44100", "-ac", "2", out], check=True)
    return out
