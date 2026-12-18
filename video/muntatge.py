#!/usr/bin/env python3
"""Muntatge nou del vídeo d'IRIDA: més curt i dinàmic, sense veu.

Ús:  python3 video/muntatge.py <VIDEO.IRIDA.mov> <sortida.mp4> [--es|--ca] [--preview]

Cada pla agafa un tros del vídeo original, el pot accelerar (speed ramp)
i hi fa un zoom suau. Els textos es dibuixen amb Elisava Sans (la tipografia
del projecte) i JetBrains Mono per a les etiquetes tipus interfície.
"""
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
FONTS = HERE.parent / "memoria" / "fonts"
F_BOLD = str(FONTS / "ElisavaSans-Bold.ttf")
F_REG = str(FONTS / "ElisavaSans-Regular.ttf")
F_MONO = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Medium.ttf"
if not Path(F_MONO).exists():
    F_MONO = str(HERE / "fonts" / "JetBrainsMono-Medium.ttf")

W, H, FPS = 1920, 1080, 30
RED = (226, 48, 42)
INK = (17, 17, 16)
PAPER = (245, 245, 242)
CARD = (251, 251, 250)  # el blanc del fons de la diadema

args = [a for a in sys.argv[1:] if not a.startswith("--")]
SRC, OUT = args[0], args[1]
LANG = "ca" if "--ca" in sys.argv else "es"
PREVIEW = "--preview" in sys.argv

SLOGAN = {
    "es": ("Usa la tecnología,", "que no te use a ti."),
    "ca": ("Fes servir la tecnologia,", "que no et faci servir a tu."),
}[LANG]


# ---------------------------------------------------------------- easings
def lin(u):
    return u


def ease_io(u):
    return u * u * (3 - 2 * u)


def ease_out(u):
    return 1 - (1 - u) ** 3


def ease_in(u):
    return u ** 3


def ramp(u):
    """Ràpid al principi, frena al final (speed ramp)."""
    return 1 - (1 - u) ** 2.2


# ---------------------------------------------------------------- plans
# src: (inici, final) en segons del vídeo original
# dur: durada al muntatge nou
# z:   (zoom inicial, zoom final)   c: (cx, cy) centre del zoom a l'original
# tm:  corba de temps (com es recorre el tros)
# base: zoom fix extra (p. ex. per treure les franges negres)
SHOTS = [
    # 0 · multitud accelerada (a partir de 3,1 s: abans hi ha el «2056» antic gravat)
    dict(name="crowd", src=(3.1, 11.2), dur=3.2, z=(1.0, 1.14), c=(960, 560), tm=lin),
    # 1 · noia frontal
    dict(name="girl_front", src=(12.9, 14.3), dur=1.2, z=(1.07, 1.10), c=(960, 540), tm=lin),
    # 2 · apropament a la cara quan surt el làser
    dict(name="girl_close", src=(17.4, 19.2), dur=1.3, z=(1.75, 1.9), c=(965, 470), tm=lin),
    # 3 · gir de perfil, accelerat
    dict(name="girl_turn", src=(21.4, 26.6), dur=2.1, z=(1.12, 1.24), c=(930, 560), tm=ease_io),
    # 4 · diadema fosca, pla general
    dict(name="band_wide", src=(28.8, 31.8), dur=1.5, z=(1.0, 1.08), c=(960, 560), tm=lin),
    # 5 · diadema fosca, cop de zoom cap a la càmera
    dict(name="band_close", src=(34.4, 38.4), dur=1.6, z=(1.25, 1.75), c=(560, 640), tm=ramp),
    # 6-7 · l'ull dins l'objectiu (només els moments enfocats)
    dict(name="eye_1", src=(44.0, 45.4), dur=0.9, z=(1.25, 1.35), c=(1330, 420), tm=lin),
    dict(name="eye_3", src=(55.4, 56.4), dur=1.3, z=(1.9, 2.1), c=(1310, 390), tm=lin),
    # 9-11 · el mòbil amb l'informe
    dict(name="phone_wide", src=(59.0, 60.6), dur=1.4, z=(1.0, 1.06), c=(990, 560), tm=lin),
    dict(name="phone_eye", src=(60.6, 62.4), dur=1.5, z=(2.5, 2.7), c=(990, 330), tm=lin),
    dict(name="phone_threat", src=(62.4, 65.4), dur=2.2, z=(2.6, 2.8), c=(990, 560), tm=lin),
    # 12 · diadema blanca, frontal (abans que surti la frase gravada a l'original)
    dict(name="white_band", src=(69.8, 75.3), dur=3.0, z=(1.0, 1.12), c=(960, 600), tm=ease_io),
    # 13 · lema (cartell blanc)
    dict(name="slogan", card=True, dur=3.2),
    # 14 · tancament: IRIDA
    dict(name="end", card=True, dur=2.8),
]

t = 0.0
for s in SHOTS:
    s["t0"] = t
    t += s["dur"]
TOTAL = t


def shot(name):
    return next(s for s in SHOTS if s["name"] == name)


# ---------------------------------------------------------------- lectura
class Reader:
    """Llegeix un tros de l'original fotograma a fotograma (sempre endavant)."""

    def __init__(self, t0, t1):
        self.t0 = t0
        self.p = subprocess.Popen(
            ["ffmpeg", "-v", "error", "-ss", f"{t0:.3f}", "-i", SRC,
             "-t", f"{t1 - t0 + 0.5:.3f}", "-an", "-f", "rawvideo",
             "-pix_fmt", "rgb24", "-r", str(FPS), "-"],
            stdout=subprocess.PIPE, bufsize=W * H * 3 * 2)
        self.idx = -1
        self.cur = None

    def at(self, t):
        want = max(0, int(round((t - self.t0) * FPS)))
        while self.idx < want:
            buf = self.p.stdout.read(W * H * 3)
            if len(buf) < W * H * 3:
                break
            self.cur = buf
            self.idx += 1
        return Image.frombuffer("RGB", (W, H), self.cur, "raw", "RGB", 0, 1)

    def close(self):
        self.p.stdout.close()
        self.p.kill()


def zoom(im, z, cx, cy):
    hw, hh = W / (2 * z), H / (2 * z)
    cx = min(max(cx, hw), W - hw)
    cy = min(max(cy, hh), H - hh)
    return im.transform((W, H), Image.AFFINE,
                        (1 / z, 0, cx - hw, 0, 1 / z, cy - hh),
                        resample=Image.BICUBIC)


# ---------------------------------------------------------------- text
_fc = {}


def font(path, size):
    k = (path, size)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(path, size)
    return _fc[k]


def text_w(txt, f, track):
    return sum(f.getlength(ch) for ch in txt) + track * (len(txt) - 1)


def draw_text(img, xy, txt, f, fill, track=0, alpha=1.0, anchor="l"):
    """Text amb espaiat entre lletres i opacitat."""
    if alpha <= 0:
        return
    x, y = xy
    w = text_w(txt, f, track)
    if anchor == "c":
        x -= w / 2
    elif anchor == "r":
        x -= w
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    a = int(255 * max(0, min(1, alpha)))
    for ch in txt:
        d.text((x, y), ch, font=f, fill=fill + (a,))
        x += f.getlength(ch) + track
    img.alpha_composite(layer)


def appear(lt, start, dur=0.35):
    """0→1 amb sortida suau a partir de `start` (temps local del pla)."""
    u = (lt - start) / dur
    return ease_out(max(0.0, min(1.0, u)))


def brackets(img, box, col, alpha, L=46, wdt=3):
    a = int(255 * alpha)
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    x0, y0, x1, y1 = box
    c = col + (a,)
    for (x, y, sx, sy) in [(x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)]:
        d.line([(x, y), (x + sx * L, y)], fill=c, width=wdt)
        d.line([(x, y), (x, y + sy * L)], fill=c, width=wdt)
    img.alpha_composite(layer)


# ---------------------------------------------------------------- grafisme per pla
def overlay(img, s, lt):
    name = s["name"]
    mono = font(F_MONO, 26)

    if name == "crowd":
        # 2026 → 2056, comptador que frena
        k = appear(lt, 0.35, 0.9)
        year = 2026 + int(round(30 * k))
        a = appear(lt, 0.25, 0.3) * (1 - appear(lt, s["dur"] - 0.35, 0.3))
        big = font(F_BOLD, 168)
        draw_text(img, (W / 2, H / 2 - 120 + 14 * (1 - a)), str(year), big, INK,
                  track=-4, alpha=a, anchor="c")
        draw_text(img, (W / 2, H / 2 + 78), "VIGILÀNCIA PREDICTIVA"
                  if LANG == "ca" else "VIGILANCIA PREDICTIVA",
                  mono, INK, track=3, alpha=a * appear(lt, 1.0, 0.4), anchor="c")

    if name in ("girl_close", "girl_turn"):
        g = s["t0"] + lt - shot("girl_close")["t0"]  # temps des de l'inici del bloc
        a = appear(g, 0.05, 0.2)
        blink = 1.0 if int(g * 4) % 2 == 0 else 0.25
        draw_text(img, (96, 84), "IRIDA", font(F_BOLD, 26), INK, track=4, alpha=a)
        draw_text(img, (96, 122), "SUBJECTE #18", mono, INK, track=2, alpha=a)
        draw_text(img, (W - 96, 84), "● REC", mono, RED, track=2, alpha=a * blink, anchor="r")
        # risc que puja fins al 41 %
        total = shot("girl_close")["dur"] + shot("girl_turn")["dur"]
        r = int(round(41 * ease_out(min(1, g / total))))
        draw_text(img, (96, H - 176), "AMENAÇA POTENCIAL", mono, RED, track=2, alpha=a)
        draw_text(img, (92, H - 124), f"{r:02d} %", font(F_BOLD, 64), INK, track=0, alpha=a)
        if name == "girl_close":
            brackets(img, (700, 140, 1220, 900), RED, a)

    if name == "band_close":
        a = appear(lt, 0.25, 0.35) * (1 - appear(lt, s["dur"] - 0.2, 0.2))
        draw_text(img, (96, H - 128), "SENSOR OCULAR", mono, PAPER, track=2, alpha=a)

    if name == "eye_1":
        a = appear(lt, 0.1, 0.25)
        draw_text(img, (W / 2, H - 120), "LECTURA EN CURS ···", mono, PAPER, track=3,
                  alpha=a, anchor="c")

    if name == "slogan":
        big = font(F_BOLD, 92)
        a1 = appear(lt, 0.1, 0.4)
        a2 = appear(lt, 0.9, 0.4)
        out = 1 - appear(lt, s["dur"] - 0.3, 0.3)
        a1, a2 = a1 * out, a2 * out
        draw_text(img, (W / 2, H / 2 - 112 + 18 * (1 - a1)), SLOGAN[0], big, INK, track=-1,
                  alpha=a1, anchor="c")
        draw_text(img, (W / 2, H / 2 + 4 + 18 * (1 - a2)), SLOGAN[1], big, RED, track=-1,
                  alpha=a2, anchor="c")

    if name == "end":
        a = appear(lt, 0.5, 0.5)
        draw_text(img, (W / 2 + 15, H / 2 - 105 + 16 * (1 - a)), "IRIDA", font(F_BOLD, 150),
                  INK, track=30, alpha=a, anchor="c")


# ---------------------------------------------------------------- render
def main():
    vf = "noise=alls=5:allf=t,format=yuv420p"
    enc = ["-c:v", "libx264", "-preset", "veryfast" if PREVIEW else "slow",
           "-crf", "23" if PREVIEW else "19", "-maxrate", "24M", "-bufsize", "48M", "-movflags", "+faststart"]
    out = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-vf", vf, *enc, OUT],
        stdin=subprocess.PIPE)

    n_total = int(round(TOTAL * FPS))
    print(f"durada: {TOTAL:.1f} s, {n_total} fotogrames")
    for s in SHOTS:
        n = int(round(s["dur"] * FPS))
        rd = None if s.get("card") else Reader(*s["src"])
        for i in range(n):
            u = i / max(1, n - 1)
            lt = i / FPS
            if rd is None:
                base = Image.new("RGB", (W, H), CARD)
            else:
                st = s["src"][0] + s["tm"](u) * (s["src"][1] - s["src"][0])
                z = s["z"][0] + ease_io(u) * (s["z"][1] - s["z"][0])
                base = zoom(rd.at(st), z, *s["c"])
            img = base.convert("RGBA")
            overlay(img, s, lt)
            # entrada des de negre al principi de tot
            if s is SHOTS[0] and lt < 0.4:
                k = lt / 0.4
                img = Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 255)), img, ease_out(k))
            # flash blanc de 2 fotogrames abans del mòbil (l'ull "dispara")
            if s["name"] == "eye_3" and i >= n - 2:
                img = Image.blend(img, Image.new("RGBA", (W, H), (255, 255, 255, 255)), 0.85)
            # fos a blanc del lema cap al tancament i sortida a negre final
            if s is SHOTS[-1] and lt > s["dur"] - 0.5:
                k = (lt - (s["dur"] - 0.5)) / 0.5
                img = Image.blend(img, Image.new("RGBA", (W, H), (0, 0, 0, 255)), ease_in(k))
            out.stdin.write(img.convert("RGB").tobytes())
        if rd:
            rd.close()
        print(f"  {s['name']:13s} {s['t0']:5.2f}–{s['t0'] + s['dur']:5.2f}")
    out.stdin.close()
    out.wait()


if __name__ == "__main__":
    main()
