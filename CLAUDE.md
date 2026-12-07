# Canal de YouTube: datos de Latinoamérica explicados con animación

Contexto para Claude Code. Este proyecto viene de una conversación en claude.ai (7 dic 2026).

## Qué es
Canal automatizado de Shorts verticales (1080×1920, 30 fps, ~35–40 s) sobre datos de Latinoamérica:
comparaciones sorprendentes entre países (ingreso, población, etc.). Todo lo visual lo genera Claude con
código; la voz se genera con TTS.

## Decisiones tomadas
- **Nicho:** datos animados de Latinoamérica, en español. Ganchos polémicos y verificables
  ("En 1970 un venezolano era más rico que un español").
- **Formato ganador (el que le gustó a Francisco):** `cartoon/` — narración + personajes dibujados en SVG +
  escenas de ejemplo (petróleo, Europa, la caída) + un solo tramo de gráfico + subtítulos grandes sincronizados
  + barra de progreso + música sintetizada que baja con la voz + whoosh en cada corte.
  Variar el estilo de escena entre videos (no siempre gráficos).
- **Voz (decidido 7 dic 2026):** tiene que ser **gratis y sin límite**, porque el canal se automatiza y se hacen
  muchos videos por día. **Nada de ElevenLabs, Kie ni APIs pagas o con cuota diaria.** Kokoro se descartó por
  sonar artificial. Se usa **Chatterbox Multilingual** (Resemble AI, licencia MIT, corre local) clonando una voz de
  referencia de dominio público con acento latino neutro (`voces/`, ver `voces/CREDITOS.md`). Whisper local
  (faster-whisper) verifica que la voz dijo el guion (reintenta si no coincide ≥ 88 %) y da los tiempos por
  palabra para los subtítulos.
- **Datos:** siempre verificados contra la fuente y citados en pantalla. Nada de cifras de memoria.
- **Política de YouTube (jul 2026):** no se monetiza contenido genérico o repetitivo, ni el que incomoda al
  espectador, ni personajes de IA hablando de temas sensibles. Por eso cada video tiene que
  variar escenas y tener un guion con sustancia.

## Estructura
- `cartoon/` — formato animado con narración (el bueno).
  - `tts.py` genera `voice.wav` + `timings.json` (inicio y duración de cada escena + subtítulos con tiempos reales
    por palabra en `caps`). `python3 tts.py [voz]` (voz = archivo en `voces/`, por defecto `pineda`).
    En CPU tarda ~4–5 s por segundo de audio (un Short ≈ 3–4 min); con GPU NVIDIA usa CUDA solo.
  - `scene.html` dibuja cada frame en SVG (`renderFrame(t)`): personajes, monedas, pozo petrolero,
    barriles, estrellas, edificios, gráfico. Las escenas están en el objeto `S` por clave.
  - `capture.py` abre `scene.html` con Playwright, saca un JPEG por frame, arma el MP4 con ffmpeg
    y mezcla voz + música + whoosh. `python3 capture.py preview 2.5,12` para ver cuadros sueltos;
    `python3 capture.py render "salida.mp4"` para el video completo. `CHROME_PATH` opcional para usar otro Chrome.
- `shorts/` — formato solo datos (gráficos de líneas, barras, duelo de columnas), sin voz. 4 videos hechos.
  `python3 shorts.py venezuela|corea|panama|poblacion render`
- `short1/` — el primer Short (PBI Argentina vs vecinos).
- `data/` — CSVs (bajar con `setup.sh`).

## Ganchos verificados (Maddison Project Database 2023 vía Our World in Data, PBI per cápita PPP)
- Argentina fue 1.ª entre Argentina, Uruguay, Chile, México y Brasil de forma continua 1955–1994; en 2022 es 3.ª.
- Venezuela > España en ingreso por persona 1950–1982; España la pasa en 1983 y no vuelve a perder.
  Venezuela: pico en 2013, −71 % a 2022. España/Venezuela en 2022: 6,4×.
- Corea del Sur pasa a Brasil (1983), a México (1986) y a Argentina (1988). 1950→2022: Corea ×39, Argentina ×2,35.
- Panamá pasa a Argentina en 2016. En 1950 Argentina era 3,0× más rica.
- Rep. Dominicana pasa a Brasil en 2017.
- Población (Banco Mundial): Colombia pasa a Argentina (1992) y a España (2014); Perú pasa a Venezuela (2016),
  Venezuela pierde habitantes desde 2016.

## Requisitos
Python 3.11+, ffmpeg, Google Chrome (o `playwright install chromium`), fuentes **Anton** y **Fira Sans**
instaladas en el sistema. `pip install -r requirements.txt` (conviene un venv: Chatterbox fija su versión de torch;
la primera corrida baja ~3 GB de modelos de Hugging Face).

## Siguiente trabajo
1. ~~Voz natural gratis en `cartoon/tts.py`~~ (hecho: Chatterbox + Whisper).
2. ~~Volver a renderizar "Venezuela vs España" con la voz nueva~~ (hecho). Elegir voz definitiva del canal.
3. Convertir el pipeline en una skill: tema → investigar y verificar datos → guion → elegir escenas → voz → MP4.
4. Producir los demás videos de la prueba (Corea, Panamá, Población, sueldo mínimo) en el formato animado.
