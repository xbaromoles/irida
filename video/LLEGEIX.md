# Vídeo d'IRIDA: muntatge nou

`muntatge.py` torna a muntar el vídeo original (`VIDEO.IRIDA.mov`, 81 s) en una versió de ~27 s, sense so, perquè s'hi pugui posar la veu nova.

```bash
python3 video/muntatge.py VIDEO.IRIDA.mov video/out/IRIDA_muntatge_es.mp4          # lema en castellà
python3 video/muntatge.py VIDEO.IRIDA.mov video/out/IRIDA_muntatge_ca.mp4 --ca     # lema en català
python3 video/muntatge.py VIDEO.IRIDA.mov video/out/prova.mp4 --preview            # render ràpid
```

Cal `ffmpeg`, Python 3 amb Pillow i numpy, i les fonts de `memoria/fonts/` (Elisava Sans) i JetBrains Mono.

Per canviar els temps, edita la llista `SHOTS`: cada pla diu quin tros de l'original agafa (`src`), quant dura al muntatge (`dur`) i el zoom (`z`, `c`).

| temps | pla |
|---|---|
| 0,0–3,2 | multitud accelerada · «2056» que compta des de 2026 |
| 3,2–7,8 | noia: frontal, cop de zoom a la cara amb el làser, gir de perfil · interfície (SUBJECTE #18, amenaça 0→41 %) |
| 7,8–10,9 | diadema fosca: general i zoom a la càmera |
| 10,9–13,1 | l'ull dins l'objectiu (només els trossos enfocats) · flaix blanc |
| 13,1–18,2 | mòbil: general, zoom a l'ull de la pantalla, zoom a «AMENAÇA POTENCIAL 41 %» |
| 18,2–21,2 | diadema blanca frontal |
| 21,2–24,4 | lema en dues línies |
| 24,4–27,2 | IRIDA i fos a negre |
