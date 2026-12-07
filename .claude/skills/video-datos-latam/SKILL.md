---
name: video-datos-latam
description: Produce un Short animado del canal de datos de Latinoamérica de punta a punta (tema → datos verificados → guion → escenas → voz → MP4 + descripción). Usala siempre que haya que hacer, rehacer o planificar un video del canal, aunque solo se diga el tema ("hacé el de Corea vs Argentina", "un video sobre sueldo mínimo", "el próximo video"), o para sumar escenas, países o fuentes de datos al pipeline.
---

# Video animado de datos de Latinoamérica

Cada video vive en `videos/<slug>/` y sale con un solo comando una vez que hay datos y guion. Lo que
hace que el canal funcione (y se pueda monetizar) es lo que no se automatiza: **un gancho verificable que
sorprenda, datos sacados de la fuente y escenas que varían de un video a otro**. Ahí va el esfuerzo.

## 0. Preparar el entorno (una vez por máquina)

```bash
bash setup.sh            # venv .venv con Chatterbox, Whisper y Playwright + Chromium
source .venv/bin/activate
```
Fuentes Anton y Fira Sans instaladas en el sistema (sin ellas el texto sale con otra letra). La primera corrida
de la voz baja ~3 GB de modelos. Si Playwright no encuentra el navegador: `export CHROME_PATH=/ruta/a/chrome`.

## 1. Tema y gancho

- Elegí un gancho que se pueda decir en una frase y que dé ganas de saber qué pasó:
  "En 1970 un venezolano era más rico que un español". Comparaciones entre países, alguien que pasa a otro,
  caídas o subidas enormes, rankings que se dan vuelta.
- Mirá `CLAUDE.md` (ganchos ya verificados) y `videos/*/guion.json` (qué temas y escenas ya se usaron:
  no repetir tema ni la misma secuencia de escenas).
- Evitá temas que incomoden (tragedias, violencia, política partidaria) y que un personaje "opine" sobre temas
  sensibles: la política de YouTube no monetiza eso. Los datos cuentan la historia; la voz no toma partido.
- `slug` corto en minúsculas: `corea-argentina`, `poblacion-colombia`.

## 2. Datos verificados (nada de cifras de memoria)

Todo número que se vea o se diga sale de `motor/datos.py`, que baja la fuente, calcula y lo anota en
`videos/<slug>/datos.json`. Siempre con `--video videos/<slug>`:

```bash
D="python3 motor/datos.py"; V=videos/<slug>
$D cruces   pib_pc VEN ESP --desde 1950 --video $V     # en qué año uno pasa al otro
$D comparar pib_pc VEN ESP 1970 --video $V             # valores y cuántas veces más
$D cambio   pib_pc VEN 2013 2022 --video $V            # variación % entre dos años
$D resumen  pib_pc VEN --desde 1950 --video $V         # máximo, mínimo, caída desde el máximo
$D ranking  pib_pc 2022 ARG CHL URY MEX BRA --video $V # orden y valores (para barras / podio)
$D serie    poblacion COL ARG --desde 1960 --video $V  # serie completa (para el gráfico)
```
Fuentes: `pib_pc` (Maddison 2023 vía OWID), `poblacion` (Banco Mundial), `owid:<slug-del-gráfico>` (cualquier
gráfico de ourworldindata.org/grapher/…; con `#col1,col2` se eligen columnas), `poblacion_onu` (ONU WPP 2024: estimación
hasta 2023 y proyección 2024–2100; **si se usan años futuros, la voz tiene que decir que son proyecciones** y el gráfico
lleva `proyeccion: 2024`) y `wb:<código>` (cualquier indicador del Banco Mundial: esperanza de
vida `wb:SP.DYN.LE00.IN`, exportaciones de combustibles `wb:TX.VAL.FUEL.ZS.UN`, etc.).
`sueldo_min_usd` / `sueldo_min_local` / `sueldo_min_ppa` (sueldo mínimo mensual de la OIT) y `ilo:<dataset>[:<clasif>]`
(cualquier dataset de ILOSTAT).
- **Dólares y países con inflación alta:** la OIT pasa a US$ el sueldo de diciembre con el cambio **promedio del año**.
  Con inflación alta (Argentina, Venezuela) eso lo infla mucho: no los compares en dólares; explicalo en la descripción.

- **Verificá también las frases sin números** ("dependía del petróleo para casi todo") con un indicador.
- Un hecho que no sale de una serie (fecha de un tratado, una reforma) va como nota, **solo después de
  confirmarlo en una fuente primaria** (buscalo en la web):
  `$D nota --video $V "España entra a la CEE" 1986 --cita "Acta de adhesión, DO L 302, en vigor 1/1/1986"`
- Cuidado con el máximo/pico: el comando dice el año real (Venezuela tuvo su máximo en 2012, no en 2013).
  Si el guion dice "desde 2013", respaldalo con `cambio … 2013 2022`, no con el pico.
- Redondeá hacia abajo o al entero más cercano, nunca hacia arriba para exagerar (6,48 → "6 veces").

## 3. Guion (`videos/<slug>/guion.json`)

Leé `referencias/guion.md` (formato completo, estructura y cómo escribir para el oído). Resumen:
5–7 escenas, 35–50 s, ~100 palabras. Por escena: `tipo` + `params` (qué se dibuja), `voz` (lo que se dice,
números en palabras), `texto` (subtítulo, con cifras), `marcas` opcionales. `tomas` de a dos escenas.
`fuente_pantalla` obligatoria. Gancho en los primeros 3 segundos; cierre con pregunta que invite a comentar.

## 4. Escenas

Elegí de la biblioteca (`referencias/escenas.md`: duelo, petroleo, grafico, hito, cifra, veces, barras,
multitud, podio, calendario) y **escribí al menos una escena propia del video** en `videos/<slug>/escenas.js`
que ilustre algo concreto del tema (una fábrica, un barco con contenedores, una casa, un aula…). Reglas:
- al menos 4 tipos distintos por video y un solo tramo de gráfico;
- no repitas la secuencia de tipos de otro video (mirá `videos/*/guion.json`);
- cada escena tiene que ilustrar lo que dice la voz en ese momento; con `marcas` sincronizás el golpe visual
  con la palabra (la caída arranca en "desde", la pregunta aparece en "cómo").

## 5. Validar, voz, revisar, render

```bash
python3 motor/hacer_video.py $V --solo validar   # escenas, países, marcas y cifras contra datos.json
python3 motor/hacer_video.py $V --solo voz       # ~4-5 min en CPU; mirá que cada toma coincida ≥ 90 %
python3 motor/hacer_video.py $V --preview 1,6,12,18,25,32,40   # cuadros en $V/preview/
python3 motor/hacer_video.py $V --solo render    # ~3 min -> $V/video.mp4
python3 motor/hacer_video.py $V --solo descripcion   # $V/descripcion.txt (fuentes + crédito de la voz)
```
(Sin `--solo` hace todo seguido.) La validación **frena** si una cifra en pantalla no está en `datos.json`:
no la saltees con `--forzar` para un video que se va a publicar.

**Revisá los previews antes del render** (abrí las imágenes): un cuadro en el medio de cada escena y uno
justo después de cada marca. Buscá textos que se pisan o que tapan el subtítulo (zona y = 1400–1530),
banderas o personajes cortados, números que no coinciden con lo que dice la voz en ese momento.
**La voz nunca se puede trabar.** `voz.py` descarta solo las tomas donde Whisper oye una traba ("TRABA:" en el log)
y solo mete o saca pausas en silencios reales; igual, escuchá cada toma o mirá el log antes del render.
Si algo de la voz suena mal (una toma con AVISO o coincidencia baja), cambiá la puntuación o partí la frase
y volvé a generar solo la voz.

## 6. Entregar

Mandá `video.mp4` y `descripcion.txt` al usuario. La descripción ya trae las fuentes y la atribución de la voz
(CC BY-SA 4.0, obligatoria). Si hay que publicar varios, mantené `videos/` ordenado: un slug por video.

## Si algo falla

- `Escena desconocida` / `país X no está`: agregá la escena en `videos/<slug>/escenas.js` o el país en
  `motor/paises.json` (bandera con franjas + extras; ver los existentes).
- Voz que se come una palabra o mete ruido: `motor/voz.py` reintenta y limpia solo; si persiste, reescribí esa
  frase más corta.
- Error de la página en el render: el mensaje dice el segundo; mirá el preview de ese segundo.
