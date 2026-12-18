#!/usr/bin/env python3
"""IRIDA · música de fons (banda sonora sintetitzada, en re menor).

Ús:  python3 video/musica.py <sortida.wav>

Tota la música es genera aquí (sense mostres de ningú) i segueix els talls de
muntatge.py: dron i rellotge a la multitud, piano i batec a la noia, un «braam»
quan apareix la diadema, ostinato de cordes fins al veredicte, silenci al negre,
i el clímax amb les banyes fins a IRIDA.
"""
import sys
from pathlib import Path

import numpy as np
from pedalboard import (Compressor, Distortion, HighpassFilter, Limiter, LowpassFilter,
                        Pedalboard, Reverb)
from pedalboard.io import AudioFile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import muntatge as M  # noqa: E402

SR = 48000
TOTAL = M.TOTAL + 0.5
N = int(TOTAL * SR)
rng = np.random.default_rng(2056)


def T(name):
    return M.t_de(name)


# cues que surten del muntatge
C_MULTITUD = T("multitud")
C_NOIA = T("noia_a")
C_ULL = T("ull_a")
C_ULL_B = T("ull_b")
C_DIADEMA = T("diadema")
C_CAMERA = T("camera")
C_IRIDA = M.VEU["v6"] + 2.0          # quan la veu diu «Irida»
C_BANYES = T("banyes")
C_ESCANEIG = T("noia_b")
C_ESTATS = [C_ESCANEIG + e[0] for e in M.ESTATS]
C_AMENACA = C_ESTATS[-1]
C_MOBIL = T("mobil")
C_NEGRE = T("veredicte") + 0.4
C_41 = T("veredicte") + 0.4
C_MULTI2 = T("multitud2")
C_LEMA = T("lema")
C_FINAL = T("final")
FI = M.TOTAL

# trossos on parla la veu (estimació: 2,4 paraules per segon), per abaixar-hi la música
from guio import FRASES  # noqa: E402
PARLA = [(M.VEU[k], M.VEU[k] + len(txt.split()) / 2.4) for k, txt in FRASES]


def hz(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


# re menor: noms → midi
D1, A1, D2, F2, A2, Bb1, G1, C2, E2 = 26, 33, 38, 41, 45, 34, 31, 36, 40
D3, F3, A3, C3, Bb2, G2 = 50, 53, 57, 48, 46, 43
D4, E4, F4, G4, A4, Bb4, C5, D5, E5, F5, A5 = 62, 64, 65, 67, 69, 70, 72, 74, 76, 77, 81

BUS = {k: np.zeros((2, N), np.float32) for k in
       ("dron", "pad", "ost", "piano", "perc", "fx", "braam")}


def seg(t0, dur):
    a = int(t0 * SR)
    n = int(dur * SR)
    return a, n


def add(bus, t0, sig):
    a = int(t0 * SR)
    if sig.ndim == 1:
        sig = np.vstack([sig, sig])
    b = min(N, a + sig.shape[1])
    if b > a >= 0:
        BUS[bus][:, a:b] += sig[:, : b - a]


def env(n, att, rel, sus=1.0):
    e = np.full(n, sus, np.float32)
    na, nr = int(att * SR), int(rel * SR)
    if na:
        e[:na] = np.linspace(0, sus, na) ** 2
    if nr:
        e[-nr:] *= np.linspace(1, 0, nr) ** 2
    return e


def saw(f, n, phase=None):
    ph = (np.arange(n) * f / SR + (rng.random() if phase is None else phase)) % 1.0
    return (2 * ph - 1).astype(np.float32)


def sine(f, n):
    if np.isscalar(f):
        return np.sin(2 * np.pi * f * np.arange(n) / SR).astype(np.float32)
    return np.sin(2 * np.pi * np.cumsum(f) / SR).astype(np.float32)


def filt(sig, board):
    if sig.ndim == 1:
        sig = np.vstack([sig, sig])
    return board(sig.astype(np.float32), SR)


def lp(sig, cut):
    return filt(sig, Pedalboard([LowpassFilter(cut)]))


def hp(sig, cut):
    return filt(sig, Pedalboard([HighpassFilter(cut)]))


# ------------------------------------------------------------------ instruments
def pad(t0, dur, notes, amp=0.06, cut=1400, att=1.5, rel=1.8):
    a, n = seg(t0, dur)
    L = np.zeros(n, np.float32)
    R = np.zeros(n, np.float32)
    for m in notes:
        f = hz(m)
        for c, side in ((-9, 0), (0, 2), (9, 1)):
            v = saw(f * 2 ** (c / 1200), n)
            if side in (0, 2):
                L += v
            if side in (1, 2):
                R += v
    e = env(n, att, rel)
    sig = np.vstack([L * e, R * e]) * amp / max(1, len(notes))
    add("pad", t0, lp(sig, cut))


def dron(t0, dur, root, amp=0.22):
    a, n = seg(t0, dur)
    t = np.arange(n) / SR
    sub = sine(hz(root), n) * 0.35 + sine(hz(root + 12), n) * 0.35
    body = saw(hz(root + 12), n) + saw(hz(root + 12) * 1.004, n) + saw(hz(root + 19), n) * 0.5
    # el filtre «respira»: barregem una versió fosca i una de més oberta
    lfo = (0.5 + 0.5 * np.sin(2 * np.pi * t / 7.0)).astype(np.float32)
    dark = lp(body, 220)
    open_ = lp(body, 700)
    b = dark * (1 - lfo) + open_ * lfo
    e = env(n, 2.5, 2.0)
    add("dron", t0, (np.vstack([sub, sub]) * 0.6 + b * 0.25) * e * amp)


def vidre(t0, dur, notes, amp=0.012):
    a, n = seg(t0, dur)
    t = np.arange(n) / SR
    L = np.zeros(n, np.float32)
    R = np.zeros(n, np.float32)
    for i, m in enumerate(notes):
        trem = 0.6 + 0.4 * np.sin(2 * np.pi * (0.23 + i * 0.07) * t + i)
        v = sine(hz(m), n) * trem
        (L if i % 2 == 0 else R)[:] += v
        (R if i % 2 == 0 else L)[:] += v * 0.4
    e = env(n, 3.0, 2.0)
    add("pad", t0, np.vstack([L, R]) * e * amp)


def piano(t0, m, vel=0.5, dur=4.0, pan=0.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = hz(m)
    s = np.zeros(n, np.float32)
    for k in range(1, 8):
        fk = f * k * np.sqrt(1 + 0.0004 * k * k)
        s += np.sin(2 * np.pi * fk * t) * (1 / k ** 1.6) * np.exp(-t * (0.9 + 0.7 * k))
    click = rng.standard_normal(n) * np.exp(-t * 400) * 0.05
    s = (s + click) * vel * 0.18
    gl, gr = np.sqrt(0.5 * (1 - pan)), np.sqrt(0.5 * (1 + pan))
    add("piano", t0, np.vstack([s * gl, s * gr]).astype(np.float32))


def ostinato(t0, t1, roots, bpm=90, amp=0.05, cut=1500, pattern=(0, 0, 12, 0, 7, 0, 12, 0)):
    """Corda en semicorxeres; `roots` = un acord per compàs."""
    step = 60 / bpm / 2
    bar = step * 8
    t = t0
    i = 0
    while t < t1 - 0.01:
        root = roots[int((t - t0) / bar) % len(roots)]
        m = root + pattern[i % len(pattern)]
        n = int(step * 1.6 * SR)
        f = hz(m)
        v = saw(f, n) + saw(f * 1.006, n) * 0.7
        e = env(n, 0.006, step * 1.2) * np.exp(-np.arange(n) / SR * 5)
        acc = 1.0 if i % 4 == 0 else 0.7
        pan = 0.35 * np.sin(i * 0.9)
        sig = v * e * amp * acc
        add("ost", t, np.vstack([sig * (1 - pan), sig * (1 + pan)]))
        t += step
        i += 1
    a = int(t0 * SR)
    b = min(N, int((t1 + 0.6) * SR))
    BUS["ost"][:, a:b] = lp(BUS["ost"][:, a:b], cut)


def batec(t0, amp=0.5):
    for dt, a in ((0, 1.0), (0.17, 0.7)):
        n = int(0.35 * SR)
        t = np.arange(n) / SR
        f = 58 * np.exp(-t * 6) + 42
        s = sine(f, n) * np.exp(-t * 14) * amp * a
        add("perc", t0 + dt, s)


def tic(t0, amp=0.05, f=3200):
    n = int(0.03 * SR)
    t = np.arange(n) / SR
    s = (sine(f, n) * 0.6 + rng.standard_normal(n).astype(np.float32) * 0.4) * np.exp(-t * 260)
    add("perc", t0, hp(s * amp, 1500))


def blip(t0, amp=0.03):
    n = int(0.06 * SR)
    t = np.arange(n) / SR
    f = rng.choice([1760, 2093, 2349, 2637])
    s = sine(f, n) * np.exp(-t * 60) * amp
    pan = rng.uniform(-0.8, 0.8)
    add("fx", t0, np.vstack([s * (1 - pan), s * (1 + pan)]))


def impacte(t0, amp=0.9, sub=True):
    n = int(3.5 * SR)
    t = np.arange(n) / SR
    s = np.zeros(n, np.float32)
    if sub:
        f = 70 * np.exp(-t * 3) + 30
        s += sine(f, n) * np.exp(-t * 1.4) * 0.9
    noise = rng.standard_normal(n).astype(np.float32) * np.exp(-t * 9) * 0.35
    s2 = lp(noise, 2500)
    add("perc", t0, (np.vstack([s, s]) + s2) * amp)


def braam(t0, notes=(D1, D2, A2, D3), dur=4.5, amp=0.16):
    n = int(dur * SR)
    t = np.arange(n) / SR
    v = np.zeros(n, np.float32)
    for m in notes:
        for c in (-12, -4, 0, 5, 11):
            v += saw(hz(m) * 2 ** (c / 1200), n)
    v /= len(notes) * 5
    bright = lp(v, 1800)
    dark = lp(v, 260)
    k = np.exp(-t * 1.6).astype(np.float32)
    s = bright * k + dark * (1 - k)
    s = filt(s, Pedalboard([Distortion(drive_db=14), LowpassFilter(3000)]))
    e = env(n, 0.03, 1.8) * (0.35 + 0.65 * np.exp(-t * 0.8))
    add("braam", t0, s * e * amp)
    impacte(t0, 0.8)


def riser(t0, t1, amp=0.18):
    n = int((t1 - t0) * SR)
    u = np.linspace(0, 1, n).astype(np.float32)
    noise = rng.standard_normal(n).astype(np.float32)
    lo = lp(noise, 1200)
    hi = hp(noise, 3000)
    s = lo * (1 - u) + hi * u
    f = 180 * (2 ** (u * 2.6))
    tone = sine(f, n) * 0.5 + sine(f * 1.5, n) * 0.25
    s = (s * 0.6 + np.vstack([tone, tone])) * (u ** 2.4) * amp
    add("fx", t0, s)


def reverse(t1, dur=1.2, amp=0.25):
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = rng.standard_normal(n).astype(np.float32) * np.exp(-t * 3.5)
    s = lp(s[::-1].copy(), 5000) * amp
    add("fx", t1 - dur, s)


# ------------------------------------------------------------------ partitura
beat = 60 / 90

# A · 2056 i la multitud: dron, vidre i un rellotge que compta
dron(0.0, C_DIADEMA - 0.05, D1, 0.10)
vidre(0.4, C_DIADEMA - 0.6, [A4, D5, E5])
t = C_MULTITUD + 0.6
while t < C_NOIA:
    tic(t, 0.045)
    t += beat
for _ in range(26):
    blip(rng.uniform(C_MULTITUD + 2.0, C_NOIA))

# B · el rostre i l'ull: piano, i un batec que creix fins a la diadema
for dt, m, v in ((0.0, D5, 0.55), (1.3, C5, 0.4), (2.0, A4, 0.45), (3.4, F4, 0.4),
                 (4.7, E4, 0.35), (5.4, D4, 0.5)):
    piano(C_NOIA + dt, m, v, pan=-0.2 if m > A4 else 0.2)
pad(C_NOIA, C_ULL - C_NOIA + 0.6, [D3, F3, A3], amp=0.05, cut=900, att=2.0, rel=0.6)
pad(C_ULL, C_DIADEMA - C_ULL, [Bb2, D3, F3], amp=0.05, cut=1000, att=1.0, rel=0.3)
for _ in range(14):
    blip(rng.uniform(C_ULL + 1.0, C_ULL_B), 0.02)
t = C_ULL_B
while t < C_DIADEMA - 0.4:
    batec(t, 0.5)
    t += beat
riser(C_DIADEMA - 3.0, C_DIADEMA - 0.08, 0.16)

# C · la diadema i IRIDA: braam i ostinato de cordes
braam(C_DIADEMA)
dron(C_DIADEMA, C_ESCANEIG - C_DIADEMA, D1, 0.09)
ostinato(C_DIADEMA + 1.8, C_BANYES, [D2, D2, Bb1, A1], amp=0.05, cut=1100)
pad(C_DIADEMA + 1.0, C_CAMERA - C_DIADEMA, [D3, A3], amp=0.045, cut=1000)
pad(C_CAMERA, C_BANYES - C_CAMERA + 0.3, [Bb2, D3, F3], amp=0.05, cut=1200)
impacte(C_IRIDA, 0.45)
reverse(C_BANYES, 1.2, 0.22)
pad(C_BANYES, C_ESCANEIG - C_BANYES + 0.3, [D3, F3, A3, E4], amp=0.07, cut=2200, att=0.3)
vidre(C_BANYES, C_ESCANEIG - C_BANYES, [A5, D5 + 12, E5])
ostinato(C_BANYES, C_ESCANEIG, [D2, Bb1, F2, C2], amp=0.055, cut=1800)

# D · l'escaneig de la noia: batec i un clic per cada estat
pad(C_ESCANEIG, C_MOBIL - C_ESCANEIG, [A2, C3 + 1, E4], amp=0.05, cut=1500)  # La major: tensió
t = C_ESCANEIG
while t < C_MOBIL - 0.4:
    batec(t, 0.55)
    t += beat
for k, tc in enumerate(C_ESTATS):
    final = k == len(C_ESTATS) - 1
    tic(tc, 0.12 if final else 0.07, 1200 if final else 2400)
impacte(C_AMENACA, 0.5)
piano(C_AMENACA, D3, 0.6, 5)
reverse(C_MOBIL, 1.4, 0.3)

# E · el mòbil: flaix, ostinato més ple, pujada; després el negre del 41 %
impacte(C_MOBIL, 0.7)
dron(C_MOBIL, C_MULTI2 - C_MOBIL, D1, 0.08)
ostinato(C_MOBIL, C_NEGRE - 0.3, [D2, Bb1, G1, A1], amp=0.06, cut=2200,
         pattern=(0, 12, 7, 12, 0, 12, 15, 12))
pad(C_MOBIL, C_NEGRE - C_MOBIL, [D3, F3, A3, D4], amp=0.055, cut=1800, att=0.8, rel=0.3)
t = C_MOBIL
while t < C_NEGRE - 0.3:
    batec(t, 0.5)
    t += beat
riser(C_NEGRE - 3.0, C_NEGRE - 0.1, 0.2)
impacte(C_41, 0.6)
piano(C_41, D3, 0.5, 5)
piano(C_41 + 1.2, A4, 0.3, 5, 0.2)
piano(C_41 + 2.2, F4, 0.28, 5, -0.2)
reverse(C_MULTI2, 1.6, 0.3)

# F · la multitud en vermell: clímax
braam(C_MULTI2, notes=(D1, A1, D2, F2, A2), dur=5.5, amp=0.2)
dron(C_MULTI2, C_LEMA - C_MULTI2 + 0.5, D1, 0.1)
pad(C_MULTI2, C_LEMA - C_MULTI2 + 0.5, [D3, F3, A3, E4, A4], amp=0.11, cut=2600, att=0.4)
ostinato(C_MULTI2, C_LEMA, [D2, Bb1, F2, C2], amp=0.08, cut=3000,
         pattern=(0, 12, 7, 12, 0, 12, 15, 12))
t = C_MULTI2
while t < C_LEMA - 0.3:
    batec(t, 0.6)
    t += beat
vidre(C_MULTI2, FI - C_MULTI2, [A5, D5 + 12, E5])

# G · el lema i IRIDA: resolució
pad(C_LEMA, C_FINAL - C_LEMA + 0.4, [Bb2, D3, F3, A3], amp=0.09, cut=2200, att=0.6)
for dt, m in ((0.3, D5), (1.1, F5), (1.9, E5), (2.7, C5)):
    piano(C_LEMA + dt, m, 0.4, 4)
impacte(C_FINAL, 0.6)
pad(C_FINAL, FI - C_FINAL + 0.4, [D2, A2, D3, F3, A3], amp=0.1, cut=1800, att=0.2, rel=3.0)
piano(C_FINAL, D3, 0.55, 6)
piano(C_FINAL, D4, 0.4, 6)
piano(C_FINAL + 1.4, A4, 0.3, 5)
dron(C_FINAL, FI - C_FINAL + 0.4, D1, 0.08)

# ------------------------------------------------------------------ mescla
def main():
    out = sys.argv[1]
    sala = Pedalboard([Reverb(room_size=0.92, damping=0.4, wet_level=0.45, dry_level=0.7,
                              width=1.0)])
    sala_seca = Pedalboard([Reverb(room_size=0.6, damping=0.5, wet_level=0.18, dry_level=0.9)])
    mix = (sala(BUS["pad"] + BUS["piano"] * 1.0 + BUS["ost"] * 0.9 + BUS["fx"] * 0.8, SR)
           + sala_seca(BUS["dron"] + BUS["perc"] + BUS["braam"], SR))
    # arc de volum (dB) al llarg del vídeo
    punts = [(0, -6), (C_NOIA, -5), (C_DIADEMA - 0.3, -3), (C_DIADEMA, 0), (C_ESCANEIG, -1),
             (C_MOBIL, 0), (C_NEGRE - 0.3, 0), (C_NEGRE + 0.3, -6), (C_MULTI2 - 0.3, -5),
             (C_MULTI2, 2), (C_LEMA, 0), (FI, -1)]
    tt = np.arange(mix.shape[1]) / SR
    g = np.interp(tt, [p[0] for p in punts], [p[1] for p in punts])
    # la música baixa 6 dB quan parla la veu
    parla = np.zeros(mix.shape[1], np.float32)
    for a, b in PARLA:
        parla[int(a * SR):int(b * SR)] = 1
    k = np.ones(int(0.4 * SR), np.float32) / int(0.4 * SR)
    parla = np.convolve(parla, k, mode="same")
    g = g - 6 * parla
    mix = mix * (10 ** (g / 20)).astype(np.float32)
    # fos final
    a = int((FI - 1.6) * SR)
    mix[:, a:] *= np.linspace(1, 0, mix.shape[1] - a) ** 2
    master = Pedalboard([HighpassFilter(34), Compressor(threshold_db=-18, ratio=2.5,
                                                         attack_ms=20, release_ms=250),
                         Limiter(threshold_db=-1.5)])
    mix = master(mix.astype(np.float32), SR)
    mix /= max(1e-6, np.abs(mix).max()) / 0.89
    with AudioFile(out, "w", SR, 2) as f:
        f.write(mix.astype(np.float32))
    print(f"música: {mix.shape[1] / SR:.1f} s → {out}")


if __name__ == "__main__":
    main()
