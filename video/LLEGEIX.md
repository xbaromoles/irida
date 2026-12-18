# Vídeo d'IRIDA

Muntatge nou del vídeo original (`VIDEO.IRIDA.mov`, 81 s) en una versió de 57 s amb música de fons i sense veu, perquè s'hi pugui posar la veu nova.

```bash
python3 video/musica.py video/out/IRIDA_musica.wav
python3 video/muntatge.py VIDEO.IRIDA.mov video/out/IRIDA_video.mp4 --musica video/out/IRIDA_musica.wav
python3 video/muntatge.py VIDEO.IRIDA.mov video/out/prova.mp4 --preview      # render ràpid, sense música
```

Cal `ffmpeg`, Python 3 amb Pillow, numpy, scipy i pedalboard (`pip install pedalboard scipy`), les fonts de `memoria/fonts/` (Elisava Sans) i JetBrains Mono.

## Relat

Tot va a velocitat real. Els canvis són de muntatge: fosos, salts de pla, zooms lents, grafisme i format cinema 2:1. Els textos surten de la memòria del projecte.

| temps | pla | grafisme | música |
|---|---|---|---|
| 0–2 | negre | «2056» | dron i notes de vidre |
| 1,4–9,4 | multitud | la IA marca persones amb requadres que les segueixen; una queda en vermell: SUBJECTE #0417 · «Un futur policial.» | rellotge i senyals |
| 8,8–20,8 | noia: frontal, apropament amb el làser i gir | interfície amb els deu estats (de «Cooperatiu 87 %» a «Amenaça potencial 41 %») | piano, batec i un clic per cada estat; pujada |
| 20,8–30,3 | diadema fosca i apropament a la càmera | «IRIDA · Sistema de lectura ocular», rètols (càmera, banyes, PLA i cinta) · «Una càmera al front.» | cop greu (braam) i ostinato de cordes |
| 29,8–32,7 | l'ull dins l'objectiu | «Llegeix els teus ulls.» i mesures de la pupil·la | |
| 32,7–40,9 | mòbil, zoom lent fins a la pantalla | «Un veredicte al mòbil.» | flaix, ostinato més ple, pujada |
| 40,3–44,9 | negre | «El veredicte més greu és el que té menys confiança.» «I tots són inventats.» | gairebé silenci i un cop |
| 44,9–50,6 | diadema blanca (les banyes) | «Allò que semblava protegir-nos podria ser el nostre propi diable.» | clímax |
| 50–53,6 | cartell | «Fes servir la tecnologia, no deixis que et faci servir a tu.» | |
| 53,1–57,5 | cartell | IRIDA · «No està a la venda. I esperem que no ho estigui mai.» | acord final i fos |

Per canviar els temps, edita les línies `pla(...)` de `muntatge.py`: cada pla diu quin tros de l'original agafa (`src`), quant dura (`dur`), el fos amb l'anterior (`x`) i el zoom (`z`, `c`). La música llegeix els temps del muntatge, així que segueix els canvis sola.

L'original té gravats el «2056» antic (fins als 3 s) i la frase final (des dels 75,5 s): aquests trossos no es fan servir.
