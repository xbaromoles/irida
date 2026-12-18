# Vídeo d'IRIDA

Muntatge nou del vídeo original (`VIDEO.IRIDA.mov`), pensat per a la veu en off del guió (`GUIO.md`, `guio.py`): 80 s, a velocitat real, amb música de cine i format 2:1.

```bash
python3 video/musica.py video/out/IRIDA_musica.wav
python3 video/muntatge.py VIDEO.IRIDA.mov video/out/IRIDA_video.mp4 --musica video/out/IRIDA_musica.wav
python3 video/veu_prova.py es_ES-davefx-medium.onnx video/out/IRIDA_veu_prova.wav   # veu sintètica de prova (piper)
python3 video/muntatge.py VIDEO.IRIDA.mov video/out/prova.mp4 --preview            # render ràpid
```

Cal `ffmpeg`, Python 3 amb Pillow, numpy, scipy i pedalboard (i `piper-tts` per a la veu de prova), les fonts de `memoria/fonts/` (Elisava Sans) i JetBrains Mono.

## Fitxers

- `guio.py`: les frases de la veu. `GUIO.md`: on entra cada frase i fins on hi cap.
- `muntatge.py`: els plans (`pla(...)`), on entra cada frase (`VEU`) i el grafisme de cada pla.
- `musica.py`: la banda sonora. Llegeix els temps del muntatge i abaixa la música quan parla la veu.
- `veu_prova.py`: una veu sintètica per comprovar que el text hi cap.

## Ordre

2056 → multitud vigilada → rostre (rostro, imágenes, datos) → l'ull (la mirada) → la diadema amb rètols → IRIDA → diadema blanca → noia escanejada (Nervioso, Agotado, Hipervigilante… Amenaza potencial) → el mòbil → 41 % → la multitud sencera marcada en vermell → «Usa la tecnología, que no te use a ti.» → IRIDA, no està a la venda.

Per moure una frase, canvia el seu temps a `VEU`; per allargar un pla, la seva `dur` (i, si cal, `src`). La música segueix els canvis sola.

L'original té gravats el «2056» antic (fins als 3 s) i la frase final (des dels 75,5 s): aquests trossos no es fan servir.
