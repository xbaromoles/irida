#!/usr/bin/env python3
"""Veu de prova (sintètica) del guió, col·locada als temps de muntatge.py.

Ús:  python3 video/veu_prova.py <model piper .onnx> <sortida.wav>

Serveix per comprovar que el text hi cap. Després es substitueix per la veu real:
grava cada frase de guio.py i posa-la al temps que indica GUIO.md.
"""
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import muntatge as M  # noqa: E402
from guio import FRASES  # noqa: E402

SR = 48000


def main():
    model, out = sys.argv[1], sys.argv[2]
    pista = np.zeros(int((M.TOTAL + 1) * SR), np.float32)
    with tempfile.TemporaryDirectory() as tmp:
        for k, txt in FRASES:
            f = Path(tmp) / f"{k}.wav"
            subprocess.run([sys.executable, "-m", "piper", "-m", model, "--length-scale", "1.12",
                            "-f", str(f)], input=txt.encode(), check=True, capture_output=True)
            r = Path(tmp) / f"{k}_48.wav"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(f), "-ar", str(SR), "-ac", "1",
                            str(r)], check=True)
            w = wave.open(str(r))
            a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
            i = int(M.VEU[k] * SR)
            pista[i:i + len(a)] += a[: len(pista) - i]
            print(f"{k}: {M.VEU[k]:5.1f}–{M.VEU[k] + len(a) / SR:5.1f} s")
    pista = pista / max(1e-6, np.abs(pista).max()) * 0.9
    with wave.open(out, "w") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((pista * 32767).astype(np.int16).tobytes())


if __name__ == "__main__":
    main()
