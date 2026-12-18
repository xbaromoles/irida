#!/usr/bin/env python3
"""IRIDA · muntatge del vídeo (versió 2).

Ús:
    python3 video/muntatge.py <VIDEO.IRIDA.mov> <sortida.mp4> [--preview] [--musica fitxer.wav]

Relat (textos de la memòria del projecte):
    2056 → la multitud vigilada (la IA marca persones) → una noia escanejada
    (deu estats fins a «Amenaça potencial») → IRIDA, l'objecte, amb rètols
    → l'ull llegit → el veredicte al mòbil → «el més greu és el que té menys
    confiança» → les banyes: «el nostre propi diable» → lema → IRIDA no està a la venda.

Tot va a velocitat real (sense càmera ràpida ni lenta). Els canvis són de
muntatge: fosos, salts de pla, zooms lents, grafisme i format cinema 2:1.
"""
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

W, H, FPS = 1920, 1080, 30
BAR = 60                      # franges de cinema (format 2:1)
RED = (226, 48, 42)
INK = (17, 17, 16)
PAPER = (245, 245, 242)
CARD = (251, 251, 250)        # el blanc del fons de la diadema
BLACK = (8, 8, 8)


# ------------------------------------------------------------------ corbes
def clamp(u):
    return max(0.0, min(1.0, u))


def ease_io(u):
    u = clamp(u)
    return u * u * (3 - 2 * u)


def ease_out(u):
    u = clamp(u)
    return 1 - (1 - u) ** 3


def ease_in(u):
    u = clamp(u)
    return u ** 3


def win(lt, a, b, fin=0.45, fout=0.35):
    """Entrada a `a` i sortida a `b` (temps local), 0..1."""
    return ease_out((lt - a) / fin) * (1 - ease_in((lt - (b - fout)) / fout))


# ------------------------------------------------------------------ línia de temps
# Cada pla: src = tros de l'original (s), dur = durada, x = encadenat amb l'anterior.
PLANS = []


def pla(name, dur, src=None, x=0.0, **kw):
    t0 = (PLANS[-1]["t0"] + PLANS[-1]["dur"] - x) if PLANS else 0.0
    PLANS.append(dict(name=name, dur=dur, src=src, x=x, t0=t0, **kw))


pla("any", 2.2, bg=BLACK)
pla("multitud", 8.0, src=(3.2, 11.2), x=0.8, z=(1.0, 1.08), c=(960, 560))
pla("noia_a", 3.0, src=(12.4, 15.4), x=0.6, z=(1.0, 1.03), c=(960, 540))
pla("noia_b", 4.0, src=(17.0, 21.0), z=(1.55, 1.62), c=(965, 470))
pla("noia_c", 5.0, src=(21.6, 26.6), z=(1.08, 1.16), c=(940, 540))
pla("diadema", 5.6, src=(28.4, 34.0), z=(1.0, 1.0), c=(960, 540))
pla("camera", 4.4, src=(34.0, 38.4), x=0.5, z=(1.05, 1.15), c=(620, 640))
pla("ull_a", 1.6, src=(44.0, 45.6), x=0.5, z=(1.3, 1.36), c=(1330, 420))
pla("ull_b", 0.9, src=(46.6, 47.5), x=0.3, z=(1.7, 1.75), c=(1330, 400))
pla("ull_c", 1.0, src=(55.4, 56.4), x=0.3, z=(1.9, 2.0), c=(1310, 390))
pla("mobil", 8.2, src=(58.2, 66.4), z=(1.0, 2.3), c=(990, 520), zt=(2.4, 8.2))
pla("veredicte", 4.6, x=0.6, bg=BLACK)
pla("banyes", 5.7, src=(69.6, 75.3), z=(1.0, 1.12), c=(960, 600))
pla("lema", 3.6, x=0.6, bg=CARD)
pla("final", 4.4, x=0.5, bg=CARD)

TOTAL = PLANS[-1]["t0"] + PLANS[-1]["dur"]


def t_de(name):
    return next(p["t0"] for p in PLANS if p["name"] == name)


# ------------------------------------------------------------------ text
_fc = {}


def font(path, size):
    if (path, size) not in _fc:
        _fc[(path, size)] = ImageFont.truetype(path, size)
    return _fc[(path, size)]


_lc = {}


def linia(txt, path, size, color, track=0):
    """Una línia de text en RGBA, amb espaiat entre lletres (en caché)."""
    k = (txt, path, size, color, track)
    if k in _lc:
        return _lc[k]
    f = font(path, size)
    asc, desc = f.getmetrics()
    w = int(sum(f.getlength(ch) for ch in txt) + track * max(0, len(txt) - 1)) + 4
    im = Image.new("RGBA", (max(w, 1), asc + desc + 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x = 2
    for ch in txt:
        d.text((x, 2), ch, font=f, fill=color + (255,))
        x += f.getlength(ch) + track
    _lc[k] = im
    return im


def posa(img, li, x, y, a=1.0, rise=0.0, anchor="l"):
    """Posa una línia. `rise` 0..1: la línia puja des d'una màscara (revelat de cinema)."""
    if a <= 0.01:
        return
    w, h = li.size
    if anchor == "c":
        x -= w / 2
    elif anchor == "r":
        x -= w
    x, y = int(round(x)), int(round(y))
    src = li
    if rise < 1:
        off = int(h * (1 - ease_out(rise)) * 0.9)
        src = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        src.paste(li.crop((0, 0, w, h - off)), (0, off))
    if a < 1:
        src = src.copy()
        src.putalpha(src.getchannel("A").point(lambda v: int(v * a)))
    if x < 0 or y < 0:
        src = src.crop((max(0, -x), max(0, -y), w, h))
        x, y = max(0, x), max(0, y)
    img.alpha_composite(src, (x, y))


def titol(img, lines, x, y, lt, a, b, gap, stagger=0.12, anchor="l"):
    """Bloc de línies que entren una darrere l'altra i surten juntes."""
    for i, li in enumerate(lines):
        s = a + i * stagger
        r = clamp((lt - s) / 0.55)
        alpha = ease_out((lt - s) / 0.35) * (1 - ease_in((lt - (b - 0.35)) / 0.35))
        posa(img, li, x, y + i * gap, alpha, r, anchor)


def mono(txt, size=24, color=PAPER, track=3):
    return linia(txt, F_MONO, size, color, track)


def bold(txt, size, color, track=0):
    return linia(txt, F_BOLD, size, color, track)


def reg(txt, size, color, track=0):
    return linia(txt, F_REG, size, color, track)


# ------------------------------------------------------------------ lectura de l'original
class Lector:
    def __init__(self, src, t0, t1):
        self.t0 = t0
        self.p = subprocess.Popen(
            ["ffmpeg", "-v", "quiet", "-ss", f"{t0:.3f}", "-i", src, "-t", f"{t1 - t0 + 0.5:.3f}",
             "-an", "-f", "rawvideo", "-pix_fmt", "rgb24", "-r", str(FPS), "-"],
            stdout=subprocess.PIPE, bufsize=W * H * 3 * 2)
        self.idx, self.cur, self.nou = -1, None, False

    def a(self, t):
        want = max(0, int(round((t - self.t0) * FPS)))
        self.nou = False
        while self.idx < want:
            buf = self.p.stdout.read(W * H * 3)
            if len(buf) < W * H * 3:
                break
            self.cur, self.idx, self.nou = buf, self.idx + 1, True
        return Image.frombuffer("RGB", (W, H), self.cur, "raw", "RGB", 0, 1)

    def tanca(self):
        self.p.stdout.close()
        self.p.kill()


def zoom(im, z, cx, cy):
    if abs(z - 1) < 1e-4:
        return im
    hw, hh = W / (2 * z), H / (2 * z)
    cx = min(max(cx, hw), W - hw)
    cy = min(max(cy, hh), H - hh)
    return im.transform((W, H), Image.AFFINE, (1 / z, 0, cx - hw, 0, 1 / z, cy - hh),
                        resample=Image.BICUBIC)


# ------------------------------------------------------------------ seguiment de la multitud
class Seguidor:
    """Troba les persones (taques fosques sobre el terra clar) i les segueix entre fotogrames."""

    def __init__(self):
        self.tracks = {}
        self.nid = 0
        self.marcat = None

    def actualitza(self, im):
        from scipy import ndimage
        a = np.asarray(im.convert("L").resize((480, 270)), dtype=np.float32)
        m = a < 105
        lab, n = ndimage.label(m)
        objs = ndimage.find_objects(lab)
        dets = []
        for i, sl in enumerate(objs):
            if sl is None:
                continue
            area = (lab[sl] == i + 1).sum()
            if 8 <= area <= 320:
                y0, y1, x0, x1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
                dets.append(((x0 + x1) / 2 * 4, (y0 + y1) / 2 * 4, (x1 - x0) * 4, (y1 - y0) * 4))
        used = set()
        for tid, tr in list(self.tracks.items()):
            best, bd = None, 60.0
            for j, d in enumerate(dets):
                if j in used:
                    continue
                dd = np.hypot(d[0] - tr["x"], d[1] - tr["y"])
                if dd < bd:
                    best, bd = j, dd
            if best is None:
                tr["miss"] += 1
                if tr["miss"] > 4:
                    del self.tracks[tid]
                continue
            used.add(best)
            d = dets[best]
            k = 0.5
            tr["x"] += (d[0] - tr["x"]) * k
            tr["y"] += (d[1] - tr["y"]) * k
            tr["s"] += (max(d[2], d[3]) - tr["s"]) * 0.2
            tr["age"] += 1
            tr["miss"] = 0
        for j, d in enumerate(dets):
            if j not in used:
                self.nid += 1
                self.tracks[self.nid] = dict(x=d[0], y=d[1], s=max(d[2], d[3]), age=0, miss=0)

    def dibuixa(self, img, quota, marca):
        d = ImageDraw.Draw(img, "RGBA")
        f = font(F_MONO, 15)
        if marca and self.marcat not in self.tracks:
            cands = [(np.hypot(t["x"] - 960, t["y"] - 520), k) for k, t in self.tracks.items()
                     if t["age"] > 10]
            self.marcat = min(cands)[1] if cands else None
        for tid, t in self.tracks.items():
            if t["age"] < 4 or t["y"] < BAR + 30 or t["y"] > H - BAR - 30:
                continue
            red = marca and tid == self.marcat
            if not red and ((tid * 2654435761) % 1000) / 1000 > quota:
                continue
            s = max(44, t["s"] + 22) * (1.5 if red else 1)
            x0, y0 = t["x"] - s / 2, t["y"] - s / 2
            col = RED + (255,) if red else (20, 20, 20, 170)
            L = s * 0.28
            for (x, y, sx, sy) in [(x0, y0, 1, 1), (x0 + s, y0, -1, 1), (x0, y0 + s, 1, -1),
                                   (x0 + s, y0 + s, -1, -1)]:
                d.line([(x, y), (x + sx * L, y)], fill=col, width=3 if red else 2)
                d.line([(x, y), (x, y + sy * L)], fill=col, width=3 if red else 2)
            if red:
                fr = font(F_MONO, 20)
                tw = fr.getlength("SUBJECTE #0417")
                d.rectangle([x0, y0 - 34, x0 + tw + 16, y0 - 4], fill=RED + (255,))
                d.text((x0 + 8, y0 - 31), "SUBJECTE #0417", font=fr, fill=(255, 255, 255, 255))
            else:
                d.text((x0, y0 - 20), f"{(tid * 37) % 9000 + 1000}", font=f, fill=col)


# ------------------------------------------------------------------ grafisme de cada pla
ESTATS = [("Cooperatiu", 87), ("Distret", 82), ("Esgotat", 85), ("Desconfiat", 70),
          ("Nerviós", 76), ("Evasiu", 67), ("Desorientat", 61), ("Hipervigilant", 59),
          ("Irritat", 72), ("Amenaça potencial", 41)]


def interp(a, b, u):
    return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)


def retol(img, anchor, label, sub, lx, ly, p, side="l"):
    """Rètol amb punt, línia i text (la línia es dibuixa i després surt el text)."""
    if p <= 0:
        return
    d = ImageDraw.Draw(img, "RGBA")
    a = int(255 * clamp(p * 3))
    ax, ay = anchor
    d.ellipse([ax - 6, ay - 6, ax + 6, ay + 6], outline=PAPER + (a,), width=2)
    d.ellipse([ax - 2, ay - 2, ax + 2, ay + 2], fill=PAPER + (a,))
    u = ease_out(p * 1.6)
    ex, ey = ax + (lx - ax) * u, ay + (ly - ay) * u
    d.line([(ax, ay), (ex, ey)], fill=PAPER + (int(a * 0.8),), width=2)
    if p > 0.45:
        u2 = ease_out((p - 0.45) / 0.5)
        hx = lx + (300 if side == "l" else -300) * u2
        d.line([(lx, ly), (hx, ly)], fill=PAPER + (int(a * 0.8),), width=2)
        x = lx if side == "l" else lx
        anc = "l" if side == "l" else "r"
        posa(img, mono(label, 24, PAPER, 3), x, ly - 40, u2, u2, anc)
        posa(img, mono(sub, 20, (170, 170, 165), 2), x, ly + 12, u2 * 0.9, u2, anc)


def grafisme(img, p, lt, estat):
    n = p["name"]
    if n == "any":
        titol(img, [bold("2056", 150, PAPER, 2)], W / 2, H / 2 - 95, lt, 0.35, 2.6, 0, anchor="c")

    elif n == "multitud":
        seg = estat["seg"]
        quota = ease_io((lt - 1.2) / 4.0)
        seg.dibuixa(img, quota, marca=lt > 6.0)
        titol(img, [bold("Un futur policial.", 84, INK, -1)], 110, 735, lt, 0.9, 5.6, 0)
        titol(img, [mono("FORCES DE SEGURETAT + INTEL·LIGÈNCIA ARTIFICIAL", 22, INK, 3)],
              114, 840, lt, 1.3, 5.6, 0)

    elif n in ("noia_a", "noia_b", "noia_c"):
        g = p["t0"] + lt - t_de("noia_a")          # temps del bloc de la noia
        a = ease_out((g - 0.8) / 0.4)
        posa(img, bold("IRIDA", 26, INK, 4), 110, BAR + 46, a, 1)
        blink = 1.0 if int(g * 3) % 2 == 0 else 0.3
        posa(img, mono("SUBJECTE #0417 · LECTURA EN CURS", 20, INK, 2), 110, BAR + 84, a, 1)
        posa(img, mono("● REC", 20, RED, 2), W - 110, BAR + 46, a * blink, 1, "r")
        # deu estats que van passant fins a «Amenaça potencial»
        g0 = t_de("noia_b") - t_de("noia_a") + 0.3
        if g > g0:
            k = int((g - g0) / 0.72)
            final = k >= len(ESTATS) - 1
            nom, conf = ESTATS[min(k, len(ESTATS) - 1)]
            col = RED if final else INK
            y = H - BAR - 190
            ae = ease_out((g - g0) / 0.3)
            posa(img, mono("ESTAT DETECTAT", 20, col, 3), 110, y, ae, 1)
            posa(img, bold(nom, 72, col, -1), 106, y + 26, ae, 1)
            posa(img, mono(f"CONFIANÇA DE LA IA  {conf} %", 20, col, 2), 110, y + 118, ae, 1)
            d = ImageDraw.Draw(img, "RGBA")
            d.rectangle([110, y + 152, 110 + 360, y + 156], fill=col + (60,))
            d.rectangle([110, y + 152, 110 + 360 * conf / 100, y + 156], fill=col + (255,))
        if n == "noia_b":
            d = ImageDraw.Draw(img, "RGBA")
            ab = int(255 * ease_out((lt - 0.2) / 0.3))
            x0, y0, x1, y1 = 640, 160, 1300, 940
            L = 60
            for (x, y, sx, sy) in [(x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)]:
                d.line([(x, y), (x + sx * L, y)], fill=RED + (ab,), width=3)
                d.line([(x, y), (x, y + sy * L)], fill=RED + (ab,), width=3)

    elif n == "diadema":
        u = clamp(lt / p["dur"])
        titol(img, [bold("IRIDA", 150, PAPER, 26)], W - 110, H - BAR - 300, lt, 0.5, 2.9, 0,
              anchor="r")
        titol(img, [mono("SISTEMA DE LECTURA OCULAR", 22, PAPER, 4)], W - 114, H - BAR - 120,
              lt, 0.9, 2.9, 0, anchor="r")
        # punts de la diadema (la càmera es mou una mica: interpolem)
        forat = interp((560, 680), (430, 712), u)
        banya = interp((982, 205), (905, 180), u)
        cinta = interp((1590, 560), (1545, 600), u)
        out = 1 - ease_in((lt - (p["dur"] - 0.4)) / 0.4)
        retol(img, forat, "CÀMERA · 3 MP", "A L'ALÇADA DE LA MIRADA", 180, 930,
              clamp((lt - 3.0) / 1.0) * out)
        retol(img, banya, "DUES BANYES", "UNA IRONIA INTENCIONADA", 1250, 150,
              clamp((lt - 3.25) / 1.0) * out)
        retol(img, cinta, "PLA GRIS · CINTA ELÀSTICA", "180 × 90 × 176 mm", 1810, 880,
              clamp((lt - 3.5) / 1.0) * out, side="r")

    elif n == "camera":
        titol(img, [bold("Una càmera al front.", 84, PAPER, -1)], 110, H - BAR - 210, lt, 0.6,
              p["dur"], 0)
        titol(img, [mono("ESP32-CAM · OV3660", 22, PAPER, 4)], 114, H - BAR - 100, lt, 0.9,
              p["dur"], 0)

    elif n in ("ull_a", "ull_b", "ull_c"):
        g = p["t0"] + lt - t_de("ull_a")
        a = ease_out((g - 0.3) / 0.4)
        titol(img, [bold("Llegeix els teus ulls.", 84, PAPER, -1)], 110, H - BAR - 210, g, 0.35,
              9, 0)
        k = ease_io((g - 0.4) / 2.4)
        posa(img, mono(f"PUPIL·LA   {3.0 + 1.6 * k:.1f} mm".replace(".", ","), 22, PAPER, 3),
             W - 110, BAR + 50, a, 1, "r")
        posa(img, mono(f"DILATACIÓ  +{int(53 * k)} %", 22, PAPER, 3), W - 110, BAR + 86, a, 1, "r")
        posa(img, mono("MIRADA     ESQUIVA", 22, RED, 3), W - 110, BAR + 122,
             a * ease_out((g - 1.6) / 0.3), 1, "r")

    elif n == "mobil":
        titol(img, [bold("Un veredicte", 84, PAPER, -1), bold("al mòbil.", 84, PAPER, -1)],
              110, BAR + 60, lt, 0.5, 3.2, 92, stagger=0.15)
        titol(img, [mono("DE LA MIRADA A L'INFORME:", 22, PAPER, 3),
                    mono("MENYS DE 10 s", 22, PAPER, 3)], 114, BAR + 270, lt, 0.8, 3.2, 34)

    elif n == "veredicte":
        titol(img, [bold("El veredicte més greu", 84, PAPER, -1),
                    bold("és el que té menys confiança.", 84, PAPER, -1)],
              W / 2, H / 2 - 130, lt, 0.5, p["dur"] - 0.2, 100, stagger=0.35, anchor="c")
        titol(img, [reg("I tots són inventats.", 44, RED, 0)], W / 2, H / 2 + 110, lt, 2.4,
              p["dur"] - 0.2, 0, anchor="c")

    elif n == "banyes":
        titol(img, [bold("Allò que semblava protegir-nos", 60, INK, -1),
                    bold("podria ser el nostre propi diable.", 60, INK, -1)],
              W / 2, BAR + 52, lt, 1.0, p["dur"], 72, stagger=0.3, anchor="c")

    elif n == "lema":
        titol(img, [bold("Fes servir la tecnologia,", 92, INK, -1),
                    bold("no deixis que et faci servir a tu.", 92, RED, -1)],
              W / 2, H / 2 - 118, lt, 0.35, p["dur"] - 0.1, 112, stagger=0.7, anchor="c")

    elif n == "final":
        titol(img, [bold("IRIDA", 170, INK, 32)], W / 2 + 16, H / 2 - 190, lt, 0.4, 9, 0,
              anchor="c")
        titol(img, [reg("No està a la venda.", 40, INK, 0),
                    reg("I esperem que no ho estigui mai.", 40, INK, 0)],
              W / 2, H / 2 + 40, lt, 1.2, 9, 54, stagger=0.5, anchor="c")
        titol(img, [mono("ELISAVA · DATA · 2026", 18, (120, 120, 115), 4)], W / 2,
              H - 120, lt, 2.0, 9, 0, anchor="c")


# ------------------------------------------------------------------ render
def fotograma(p, t, estat, src):
    lt = t - p["t0"]
    u = clamp(lt / p["dur"])
    if p["src"] is None:
        base = Image.new("RGB", (W, H), p["bg"])
    else:
        if "lector" not in estat:
            estat["lector"] = Lector(src, *p["src"])
            if p["name"] == "multitud":
                estat["seg"] = Seguidor()
        s0, s1 = p["src"]
        im = estat["lector"].a(s0 + u * (s1 - s0))
        if p["name"] == "multitud" and estat["lector"].nou:
            estat["seg"].actualitza(im)
        zt = p.get("zt")
        zu = ease_io((lt - zt[0]) / (zt[1] - zt[0])) if zt else ease_io(u)
        z = p["z"][0] + zu * (p["z"][1] - p["z"][0])
        if p["name"] == "multitud":   # els requadres van sobre la imatge, abans del zoom
            im = im.convert("RGBA")
            grafisme(im, p, lt, estat)
            base = zoom(im.convert("RGB"), z, *p["c"])
        else:
            base = zoom(im, z, *p["c"])
    img = base.convert("RGBA")
    if p["name"] != "multitud":
        grafisme(img, p, lt, estat)
    if p["src"] is not None:
        d = ImageDraw.Draw(img)
        d.rectangle([0, 0, W, BAR - 1], fill=(0, 0, 0, 255))
        d.rectangle([0, H - BAR, W, H], fill=(0, 0, 0, 255))
    # flaix blanc: l'ull «dispara» i apareix el mòbil
    if p["name"] == "ull_c" and lt > p["dur"] - 0.1:
        img = Image.blend(img, Image.new("RGBA", (W, H), (255, 255, 255, 255)), 0.9)
    if p["name"] == "mobil" and lt < 0.3:
        img = Image.blend(Image.new("RGBA", (W, H), (255, 255, 255, 255)), img, ease_out(lt / 0.3))
    return img


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    src, out_path = args[0], args[1]
    preview = "--preview" in sys.argv
    musica = sys.argv[sys.argv.index("--musica") + 1] if "--musica" in sys.argv else None
    if musica in args:
        args.remove(musica)

    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    if musica:
        cmd += ["-i", musica, "-c:a", "aac", "-b:a", "256k", "-shortest"]
    cmd += ["-vf", "noise=alls=5:allf=t,format=yuv420p", "-c:v", "libx264",
            "-preset", "veryfast" if preview else "slow", "-crf", "23" if preview else "21",
            "-maxrate", "14M", "-bufsize", "28M", "-movflags", "+faststart", out_path]
    enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)

    estats = [dict() for _ in PLANS]
    n = int(round(TOTAL * FPS))
    print(f"durada {TOTAL:.1f} s · {n} fotogrames")
    for i in range(n):
        t = i / FPS
        actius = [k for k, p in enumerate(PLANS) if p["t0"] <= t < p["t0"] + p["dur"]]
        imgs = [fotograma(PLANS[k], t, estats[k], src) for k in actius]
        img = imgs[0]
        if len(imgs) > 1:
            nou = PLANS[actius[-1]]
            img = Image.blend(imgs[0], imgs[-1], ease_io((t - nou["t0"]) / max(nou["x"], 1e-3)))
        if t > TOTAL - 1.2:                       # fos a negre final
            img = Image.blend(img, Image.new("RGBA", (W, H), (0, 0, 0, 255)),
                              ease_in((t - (TOTAL - 1.2)) / 1.2))
        enc.stdin.write(img.convert("RGB").tobytes())
        for k, p in enumerate(PLANS):              # tanca els lectors acabats
            if "lector" in estats[k] and t >= p["t0"] + p["dur"]:
                estats[k]["lector"].tanca()
                del estats[k]["lector"]
        if i % 150 == 0:
            print(f"  {t:5.1f} s")
    enc.stdin.close()
    enc.wait()


if __name__ == "__main__":
    main()
