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


pla("any", 2.0, bg=BLACK)
pla("multitud", 8.4, src=(3.1, 11.5), x=0.8, z=(1.0, 1.10), c=(960, 560))
pla("noia_a", 5.1, src=(11.9, 17.0), x=0.6, z=(1.0, 1.08), c=(960, 520))
pla("ull_a", 6.5, src=(41.1, 47.6), x=0.6, z=(1.25, 1.45), c=(1330, 420))
pla("ull_b", 6.5, src=(50.0, 56.5), x=0.4, z=(1.6, 1.95), c=(1310, 395))
pla("diadema", 5.6, src=(28.4, 34.0), z=(1.0, 1.0), c=(960, 540))
pla("camera", 6.8, src=(34.0, 40.8), x=0.5, z=(1.05, 1.12), c=(620, 640))
pla("banyes", 5.7, src=(69.6, 75.3), x=0.5, z=(1.0, 1.14), c=(960, 600))
pla("noia_b", 4.4, src=(17.0, 21.4), z=(1.55, 1.65), c=(965, 470))
pla("noia_c", 5.2, src=(21.4, 26.6), z=(1.08, 1.18), c=(940, 540))
pla("mobil", 8.6, src=(58.0, 66.6), z=(1.0, 2.3), c=(990, 520), zt=(3.4, 8.6))
pla("veredicte", 4.4, x=0.4, bg=BLACK)
pla("multitud2", 8.2, src=(3.3, 11.5), x=0.5, z=(1.25, 1.45), c=(1000, 520))
pla("lema", 3.8, x=0.6, bg=CARD)
pla("final", 4.2, x=0.5, bg=CARD)

TOTAL = PLANS[-1]["t0"] + PLANS[-1]["dur"]


def t_de(name):
    return next(p["t0"] for p in PLANS if p["name"] == name)


# On entra cada frase de la veu (guio.py), en segons del vídeo.
VEU = {
    "v1": t_de("multitud") + 0.4,
    "v2": t_de("noia_a") - 0.3,
    "v3": t_de("noia_a") + 3.3,
    "v4": t_de("ull_b") + 1.9,
    "v5": t_de("diadema") + 0.7,
    "v6": t_de("camera") + 2.7,
    "v7": t_de("noia_b") + 0.4,
    "v8": t_de("mobil") + 0.6,
    "v9": t_de("mobil") + 4.6,
    "v10": t_de("veredicte") + 0.6,
    "v11": t_de("multitud2") + 1.0,
    "v12": t_de("multitud2") + 6.5,
}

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

    def dibuixa(self, img, quota, marca, tots=0.0):
        """quota: part de la gent marcada (0..1). marca: una persona en vermell.
        tots: part de la gent que passa a vermell (0..1)."""
        d = ImageDraw.Draw(img, "RGBA")
        f = font(F_MONO, 15)
        if marca and self.marcat not in self.tracks:
            cands = [(np.hypot(t["x"] - 960, t["y"] - 520), k) for k, t in self.tracks.items()
                     if t["age"] > 10]
            self.marcat = min(cands)[1] if cands else None
        for tid, t in self.tracks.items():
            if t["age"] < 4 or t["y"] < BAR + 30 or t["y"] > H - BAR - 30:
                continue
            h = ((tid * 2654435761) % 1000) / 1000
            if h > quota and not (marca and tid == self.marcat):
                continue
            red = (marca and tid == self.marcat) or (((tid * 40503) % 997) / 997 < tots)
            gran = marca and tid == self.marcat
            s = max(44, t["s"] + 22) * (1.5 if gran else 1)
            x0, y0 = t["x"] - s / 2, t["y"] - s / 2
            col = RED + (255,) if red else (20, 20, 20, 170)
            L = s * 0.28
            for (x, y, sx, sy) in [(x0, y0, 1, 1), (x0 + s, y0, -1, 1), (x0, y0 + s, 1, -1),
                                   (x0 + s, y0 + s, -1, -1)]:
                d.line([(x, y), (x + sx * L, y)], fill=col, width=3 if red else 2)
                d.line([(x, y), (x, y + sy * L)], fill=col, width=3 if red else 2)
            if gran:
                fr = font(F_MONO, 20)
                tw = fr.getlength("SUJETO #0417")
                d.rectangle([x0, y0 - 34, x0 + tw + 16, y0 - 4], fill=RED + (255,))
                d.text((x0 + 8, y0 - 31), "SUJETO #0417", font=fr, fill=(255, 255, 255, 255))
            else:
                d.text((x0, y0 - 20), f"{(tid * 37) % 9000 + 1000}", font=f, fill=col)


# ------------------------------------------------------------------ grafisme de cada pla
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
        anc = "l" if side == "l" else "r"
        posa(img, mono(label, 24, PAPER, 3), lx, ly - 40, u2, u2, anc)
        posa(img, mono(sub, 20, (170, 170, 165), 2), lx, ly + 12, u2 * 0.9, u2, anc)


def v(k):
    return VEU[k]


# Estats que mostra la interfície sobre la noia: (segons des de l'inici de noia_b, estat, confiança)
def _horari_estats():
    b = t_de("noia_b")
    c = t_de("noia_c")
    h = [(v("v7") + 0.5 - b, "Nervioso", 76), (v("v7") + 2.4 - b, "Agotado", 85),
         (v("v7") + 4.2 - b, "Hipervigilante", 59)]
    for i, (e, conf) in enumerate([("Desconfiado", 70), ("Evasivo", 67), ("Desorientado", 61),
                                   ("Irritado", 72)]):
        h.append((c - b + 1.4 + i * 0.28, e, conf))
    h.append((c - b + 1.4 + 4 * 0.28, "Amenaza potencial", 41))
    return h


ESTATS = _horari_estats()


def grafisme(img, p, lt, estat):
    n = p["name"]
    t = p["t0"] + lt
    if n == "any":
        titol(img, [bold("2056", 150, PAPER, 2)], W / 2, H / 2 - 95, lt, 0.35, 2.4, 0, anchor="c")

    elif n == "multitud":
        seg = estat["seg"]
        seg.dibuixa(img, ease_io((lt - 1.0) / 4.0), marca=lt > 5.8)

    elif n == "multitud2":
        seg = estat["seg"]
        seg.dibuixa(img, ease_io((lt - 0.2) / 2.5), marca=False, tots=ease_io((lt - 1.5) / 4.5))

    elif n in ("noia_b", "noia_c"):
        g = t - t_de("noia_b")
        a = ease_out((g - 0.1) / 0.4)
        col_hud = INK
        posa(img, bold("IRIDA", 26, INK, 4), 110, BAR + 46, a, 1)
        posa(img, mono("SUJETO #0417 · LECTURA EN CURSO", 20, INK, 2), 110, BAR + 84, a, 1)
        blink = 1.0 if int(g * 3) % 2 == 0 else 0.3
        posa(img, mono("● REC", 20, RED, 2), W - 110, BAR + 46, a * blink, 1, "r")
        act = [e for e in ESTATS if e[0] <= g]
        y = H - BAR - 190
        if not act:
            dots = "." * (1 + int(g * 3) % 3)
            posa(img, mono("ANALIZANDO LA MIRADA" + dots, 22, INK, 3), 110, y + 60, a, 1)
        else:
            t_e, nom, conf = act[-1]
            final = nom == "Amenaza potencial"
            col = RED if final else col_hud
            ae = ease_out((g - t_e) / 0.18)
            posa(img, mono("ESTADO DETECTADO", 20, col, 3), 110, y, 1, 1)
            posa(img, bold(nom, 72, col, -1), 106, y + 26, ae, ae)
            posa(img, mono(f"CONFIANZA DE LA IA  {conf} %", 20, col, 2), 110, y + 118, 1, 1)
            d = ImageDraw.Draw(img, "RGBA")
            d.rectangle([110, y + 152, 110 + 360, y + 156], fill=col + (60,))
            d.rectangle([110, y + 152, 110 + 360 * conf / 100 * ae, y + 156], fill=col + (255,))
        if n == "noia_b":
            d = ImageDraw.Draw(img, "RGBA")
            ab = int(255 * ease_out((lt - 0.2) / 0.3))
            x0, y0, x1, y1 = 640, 160, 1300, 940
            L = 60
            for (x, yy, sx, sy) in [(x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)]:
                d.line([(x, yy), (x + sx * L, yy)], fill=RED + (ab,), width=3)
                d.line([(x, yy), (x, yy + sy * L)], fill=RED + (ab,), width=3)

    elif n in ("ull_a", "ull_b"):
        g = t - t_de("ull_a")
        a = ease_out((g - 0.6) / 0.4)
        k = ease_io((g - 1.0) / 9.0)
        posa(img, mono(f"PUPILA     {3.0 + 1.6 * k:.1f} mm".replace(".", ","), 22, PAPER, 3),
             W - 110, BAR + 50, a, 1, "r")
        posa(img, mono(f"DILATACIÓN +{int(53 * k)} %", 22, PAPER, 3), W - 110, BAR + 86, a, 1,
             "r")
        am = ease_out((t - (v("v4") + 2.4)) / 0.3)
        dots = "." * (1 + int(t * 3) % 3)
        posa(img, mono("MIRADA     ANALIZANDO" + dots, 22, RED, 3), W - 110, BAR + 122, am, 1,
             "r")

    elif n == "diadema":
        u = clamp(lt / p["dur"])
        forat = interp((560, 680), (430, 712), u)
        banya = interp((982, 205), (905, 180), u)
        cinta = interp((1590, 560), (1545, 600), u)
        out = 1 - ease_in((lt - (p["dur"] - 0.4)) / 0.4)
        k0 = v("v5") - p["t0"] + 2.0
        retol(img, forat, "CÁMARA · 3 MP", "A LA ALTURA DE LA MIRADA", 180, 930,
              clamp((lt - k0) / 1.0) * out)
        retol(img, banya, "DOS CUERNOS", "UNA IRONÍA INTENCIONADA", 1250, 150,
              clamp((lt - k0 - 0.3) / 1.0) * out)
        retol(img, cinta, "PLA GRIS · CINTA ELÁSTICA", "180 × 90 × 176 mm", 1810, 880,
              clamp((lt - k0 - 0.6) / 1.0) * out, side="r")

    elif n == "camera":
        k0 = v("v6") - p["t0"] + 2.0        # quan la veu diu «Irida»
        titol(img, [bold("IRIDA", 170, PAPER, 30)], W - 110, H - BAR - 300, lt, k0, 99, 0,
              anchor="r")

    elif n == "banyes":
        titol(img, [mono("IRIDA · PROTOTIPO ESPECULATIVO", 22, INK, 5)], W / 2, BAR + 60, lt,
              0.5, p["dur"] - 0.6, 0, anchor="c")

    elif n == "veredicte":
        titol(img, [bold("41 %", 230, RED, -4)], W / 2, H / 2 - 210, lt, 0.4, p["dur"], 0,
                  anchor="c")
        titol(img, [mono("AMENAZA POTENCIAL · CONFIANZA DE LA IA", 22, PAPER, 4)], W / 2,
              H / 2 + 80, lt, 0.9, p["dur"], 0, anchor="c")
        titol(img, [mono("RESULTADO SIMULADO · NO ES UNA EVALUACIÓN REAL", 16,
                         (130, 130, 125), 4)], W / 2, H - 130, lt, 1.6, p["dur"], 0, anchor="c")

    elif n == "lema":
        titol(img, [bold("Usa la tecnología,", 96, INK, -1),
                    bold("que no te use a ti.", 96, RED, -1)],
              W / 2, H / 2 - 118, lt, 0.9, p["dur"] - 0.1, 116, stagger=0.6, anchor="c")

    elif n == "final":
        titol(img, [bold("IRIDA", 170, INK, 32)], W / 2 + 16, H / 2 - 190, lt, 0.4, 9, 0,
              anchor="c")
        titol(img, [reg("No está a la venta.", 40, INK, 0),
                    reg("Y esperamos que no lo esté nunca.", 40, INK, 0)],
              W / 2, H / 2 + 40, lt, 1.0, 9, 54, stagger=0.5, anchor="c")
        titol(img, [mono("ELISAVA · DATA · 2026", 18, (120, 120, 115), 4)], W / 2,
              H - 120, lt, 1.8, 9, 0, anchor="c")


def capa_global(img, t):
    """Grafisme que travessa plans: la llista del que entreguem (frase v3)."""
    t3 = v("v3")
    if not (t3 + 1.6 < t < t3 + 9.6):
        return
    col = INK if t < t_de("ull_a") + 0.3 else PAPER
    out = 1 - ease_in((t - (t3 + 9.2)) / 0.4)
    items = [(1.9, "ROSTRO", "CAPTURADO"), (3.0, "IMÁGENES", "1.284 ARCHIVOS"),
             (4.2, "DATOS PERSONALES", "COMPARTIDOS"), (6.2, "USO", "DESCONOCIDO")]
    for i, (dt, a, b) in enumerate(items):
        al = ease_out((t - (t3 + dt)) / 0.25) * out
        c = RED if a == "USO" else col
        posa(img, mono(f"{a:<18}{b}", 22, c, 3), 110, BAR + 50 + i * 38, al, al)


# ------------------------------------------------------------------ render
def fotograma(p, t, estat, src):
    lt = t - p["t0"]
    u = clamp(lt / p["dur"])
    if p["src"] is None:
        base = Image.new("RGB", (W, H), p["bg"])
    else:
        if "lector" not in estat:
            estat["lector"] = Lector(src, *p["src"])
            if p["name"].startswith("multitud"):
                estat["seg"] = Seguidor()
        s0, s1 = p["src"]
        im = estat["lector"].a(s0 + u * (s1 - s0))
        if p["name"].startswith("multitud") and estat["lector"].nou:
            estat["seg"].actualitza(im)
        zt = p.get("zt")
        zu = ease_io((lt - zt[0]) / (zt[1] - zt[0])) if zt else ease_io(u)
        z = p["z"][0] + zu * (p["z"][1] - p["z"][0])
        if p["name"].startswith("multitud"):   # els requadres van sobre la imatge, abans del zoom
            im = im.convert("RGBA")
            grafisme(im, p, lt, estat)
            base = zoom(im.convert("RGB"), z, *p["c"])
        else:
            base = zoom(im, z, *p["c"])
    img = base.convert("RGBA")
    if not p["name"].startswith("multitud"):
        grafisme(img, p, lt, estat)
    if p["src"] is not None:
        d = ImageDraw.Draw(img)
        d.rectangle([0, 0, W, BAR - 1], fill=(0, 0, 0, 255))
        d.rectangle([0, H - BAR, W, H], fill=(0, 0, 0, 255))
    # flaix blanc: l'ull «dispara» i apareix el mòbil
    if p["name"] == "noia_c" and lt > p["dur"] - 0.1:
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
        capa_global(img, t)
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
