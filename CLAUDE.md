# Canal de YouTube: datos de Latinoamérica explicados con animación

Contexto para Claude Code. Este proyecto viene de una conversación en claude.ai (7 dic 2026).

## Qué es
Canal automatizado de Shorts verticales (1080×1920, 30 fps, ~35–40 s) sobre datos de Latinoamérica:
comparaciones sorprendentes entre países (ingreso, población, etc.). Todo lo visual lo genera Claude con
código; la voz se genera con TTS.

## Decisiones tomadas
- **Nicho:** datos animados de Latinoamérica, en español. Ganchos polémicos y verificables
  ("En 1970 un venezolano era más rico que un español").
- **Formato ganador (el que le gustó a Francisco):** el animado (`motor/` + `videos/`) — narración + personajes dibujados en SVG +
  escenas de ejemplo (petróleo, Europa, la caída) + un solo tramo de gráfico + subtítulos grandes sincronizados
  + barra de progreso + música sintetizada que baja con la voz + whoosh en cada corte.
  Variar el estilo de escena entre videos (no siempre gráficos).
- **Voz (decidido 7 dic 2026):** tiene que ser **gratis y sin límite**, porque el canal se automatiza y se hacen
  muchos videos por día. **Nada de ElevenLabs, Kie ni APIs pagas o con cuota diaria.** Kokoro se descartó por
  sonar artificial. Se usa **Chatterbox Multilingual** (Resemble AI, licencia MIT, corre local) clonando una voz de
  referencia con acento latino neutro. **Voz del canal: `voces/co_h1.wav`** (elegida por Francisco el 7 dic 2026;
  hablante colombiano del dataset de Google, CC BY-SA 4.0 → poner la atribución de `voces/CREDITOS.md` en la
  descripción de cada video). `pineda` y `tux` quedan como alternativas. Whisper local
  (faster-whisper) verifica que la voz dijo el guion (reintenta si no coincide ≥ 88 %) y da los tiempos por
  palabra para los subtítulos.
- **Datos:** siempre verificados contra la fuente y citados en pantalla. Nada de cifras de memoria.
- **Política de YouTube (jul 2026):** no se monetiza contenido genérico o repetitivo, ni el que incomoda al
  espectador, ni personajes de IA hablando de temas sensibles. Por eso cada video tiene que
  variar escenas y tener un guion con sustancia.

## Estructura
**Para hacer un video, usar la skill `video-datos-latam`** (`.claude/skills/video-datos-latam/SKILL.md`):
tema → datos verificados → guion → escenas → voz → MP4 + descripción.
- `motor/` — el pipeline, común a todos los videos.
  - `datos.py` — única fuente de cifras: baja Maddison/OWID, Banco Mundial y OIT (ILOSTAT) (caché en `data/cache/`), calcula
    cruces, comparaciones, cambios, rankings y anota todo con su cita en `videos/<slug>/datos.json`.
  - `hacer_video.py` — valida (escenas, países, marcas y **cada cifra en pantalla contra datos.json**), genera la
    voz, renderiza y escribe `descripcion.txt` (fuentes + atribución de la voz).
  - `voz.py` — Chatterbox + Whisper por tomas; rearma pausas según la puntuación y borra ruidos entre frases
    (verificando con Whisper que ningún recorte se coma una palabra). **La voz nunca se puede trabar:** las pausas solo se
    insertan o recortan dentro de un silencio real (≥ 70 ms, medido por energía, no por los tiempos de Whisper, que caen
    adentro de las palabras), y una toma donde Whisper oye una traba ("ar argentina", palabra repetida) se descarta.
    ~4–5 s de CPU por segundo de audio.
  - `render.py` — arma la página (`pagina.html` + `motor.js` + `escenas.js` + escenas del video), saca un JPEG por
    cuadro con Playwright, arma el MP4 y mezcla voz + música (cambia por video) + whoosh. `CHROME_PATH` opcional.
  - `motor.js` — primitivas de dibujo, personaje y bandera de cualquier país, subtítulos, fuente en pantalla.
  - `escenas.js` — biblioteca: duelo, petroleo, grafico, hito, cifra, veces, barras, multitud, podio, calendario.
  - `paises.json` — 37 países: nombre, alias, bandera (franjas + formas) y aspecto del personaje.
- `videos/<slug>/` — un video: `guion.json`, `datos.json`, `escenas.js` (escenas propias), `timings.json`;
  generados y no versionados: `voice.wav`, `video.mp4`, `preview/`.
- `voces/` — voces de referencia (`co_h1` = voz del canal) y créditos.
- `shorts/`, `short1/` — formatos viejos solo-datos sin voz (necesitan `bash setup.sh --formatos-viejos`).

## Cómo escribir la `voz` para que suene fluida
- Frases cortas, como se habla; una idea por frase. Tomas de ~10–18 s (2 escenas).
- La puntuación manda las pausas: coma = respiro, punto = pausa, `...` = suspenso, `¿?` = cambio de tono.
- Números en palabras ("mil novecientos setenta"); en `texto` van en cifras.
- Vocabulario neutro latino: "dinero" (no plata/lana/pasta), "auto", evitar voseo y modismos.
- Conectores que encadenan escenas: "Pero...", "Tres años después...", "Mientras tanto...".

## Ganchos verificados (Maddison Project Database 2023 vía Our World in Data, PBI per cápita PPP)
- Argentina fue 1.ª entre Argentina, Uruguay, Chile, México y Brasil de forma continua 1955–1994; en 2022 es 3.ª.
- Venezuela > España en ingreso por persona 1950–1982; España la pasa en 1983 y no vuelve a perder.
  Venezuela: máximo en 2012 (18.486; 2013 = 18.484), 2013→2022 −71,5 %. España/Venezuela en 2022: 6,48×.
  Combustibles = 76–98 % de las exportaciones de bienes de Venezuela 1980–2013 (Banco Mundial).
- Corea del Sur pasa a Brasil (1983), a México (1986) y a Argentina (1988). 1950→2022: Corea ×41,4, Argentina ×2,30.
  En 1950 Argentina era 7,96× más rica que Corea; en 2022 Corea es 2,26× más rica. Exportaciones de Corea
  2,6 % → 27,7 % del PBI (1960→1980); I+D 2023: Corea 4,94 % vs Argentina 0,60 % (Banco Mundial).
- Panamá pasa a Argentina en **2014** (no 2016: Maddison 2023) y no vuelve a quedar atrás. En 1950 Argentina era 3,08×
  más rica y Panamá era 13.º de 20 países latinoamericanos; en 2022 es 1.º (Puerto Rico, territorio de EE. UU., queda afuera).
  Argentina 2011→2022: −8,6 % (su máximo fue 2011).
- Rep. Dominicana pasa a Brasil en **2016** (no 2017) y sigue arriba; en 1950 Brasil era 1,37× más rico, en 2022 RD es 1,21× más rica.
- Sueldo mínimo en US$ (OIT, ILOSTAT; cambio oficial promedio del año), entre URY, CHL, BRA, MEX, COL y PER:
  Uruguay último en 2002–2005 (2003: 42) y primero en 2023 (574, ×13,55). México último 2006–2022 (17 años);
  2018→2024 +196 %. Argentina queda afuera: con inflación alta, la conversión de la OIT la infla.
- Esperanza de vida (OWID: ONU WPP 2024): Chile 53,2 en 1950 (7.º de 20) → 81,2 en 2023 (1.º; Puerto Rico 81,7 queda
  afuera). Pasa a Argentina (1978), Uruguay (1987) y EE. UU. (1999), y no vuelve a quedar atrás. Mortalidad antes de los 5
  años en Chile: 23,8 de cada 100 (1950) → 0,69 (2023). Más años ganados 1950→2023: Guatemala +34,8, Nicaragua +34,3.
- Población (Banco Mundial): Colombia pasa a Argentina (1992) y a España (2014); Perú pasa a Venezuela (2016),
  Venezuela pierde habitantes desde 2016. España tenía 1,95× la población de Colombia en 1960; hijos por mujer
  1960 Colombia 6,74 vs España 2,86, 2024: 1,63 vs 1,10. Colombia es 2.º país de habla hispana en habitantes (2025).

- Proyecciones de población (ONU WPP 2024, variante media, `datos.py poblacion_onu`; son proyecciones, decirlo): los 20
  países de Latinoamérica llegan a su máximo antes de 2100. Cuba ya llegó (2012: 11,3 M) y en 2100 tendría 5,58 M, menos
  que en 1950 (5,92 M); Uruguay 2020; Brasil 2042 (219,3 M → 163,4 M en 2100, −25,5 %); México 2058; el último, Honduras
  2090. Hijos por mujer 2023: 11 de 20 por debajo de 2 (Chile 1,17, el más bajo; Haití 2,66, el más alto).

## Requisitos
Python 3.11+, ffmpeg, fuentes **Anton** y **Fira Sans** instaladas en el sistema. `bash setup.sh` crea `.venv`
con todo (Chatterbox fija su versión de torch; la primera corrida baja ~3 GB de modelos de Hugging Face).

## Siguiente trabajo
1. ~~Voz natural gratis~~ (`motor/voz.py`) (hecho: Chatterbox + Whisper).
2. ~~Volver a renderizar "Venezuela vs España" con la voz nueva~~ (hecho). ~~Elegir voz del canal~~ (co_h1).
3. ~~Convertir el pipeline en una skill~~ (hecho: `video-datos-latam`; Venezuela vs España migrado a `videos/`).
4. ~~Videos de la prueba~~: Venezuela, Corea, Panamá, Población (`videos/poblacion-colombia`) y Sueldo mínimo
   (`videos/sueldo-minimo`) hechos. Siguiente: la cola de ideas (hechos: Esperanza de vida `videos/esperanza-vida`, Población 2100 `videos/poblacion-2100`).

## Cola de ideas (lista de Francisco, 7 dic 2026)
Antes de usar cualquier cifra de la lista, verificarla con `motor/datos.py`: varias venían de datos viejos.
En la voz, sin voseo ("Mirá" → "Mira", "necesitás" → "necesitas").

Comparaciones (Maddison 2023):
1. ~~Venezuela vs España~~ (hecho). Ojo: 1970 = 15.289 (no 14.400); 2022 = 5.267.
2. ~~Argentina vs Corea~~ (hecho). Seguimiento posible: "Corea pasó a toda Latinoamérica" (Brasil 1983, México 1986, Argentina 1988).
3. ~~Panamá vs Argentina~~ (hecho). El cruce es 2014, no 2016.
4. Rep. Dominicana vs Brasil: el cruce es **2016** (no 2017). Datos listos en Maddison; público del Caribe y Brasil.

Dinero y bolsillo (falta fuente; hay que sumarla a `datos.py`):
5. Horas de sueldo mínimo para comprar un iPhone por país. Sueldo mínimo: `datos.py sueldo_min_local`. Precio del iPhone: tienda oficial
   de Apple donde exista; si no, no inventar (hace falta una fuente citable por país y fecha).
6. ~~Sueldo mínimo en dólares como carrera de barras~~ (hecho: `videos/sueldo-minimo`, sin Argentina; ver ganchos).
7. Cuánto valen $100 de 1990 en cada país: inflación del Banco Mundial (FP.CPI.TOTL). Ojo con cambios de moneda
   (Argentina, Brasil, Venezuela, Perú): explicarlo o elegir países sin redenominación.
8. Dólar blue vs oficial desde 2011: el blue no está en el Banco Mundial; fuente a decidir (p. ej. series
   históricas de Ámbito o Bluelytics) y citarla en pantalla. Tema solo argentino.

Gente y demografía (OWID / ONU, ya se pueden bajar con `datos.py owid:<slug>`):
9. ~~Países de Latinoamérica que pierden población antes de 2100~~ (hecho: `videos/poblacion-2100`).
10. ~~Esperanza de vida~~ (hecho: `videos/esperanza-vida`).
11. Dónde nacieron los latinoamericanos que viven en España o EE. UU. (ONU, International Migrant Stock; INE para
    España). Requiere una escena nueva de mapa con flujos.

Fútbol y cultura (no son series de OWID/Banco Mundial: cargar como `nota` con fuente):
12. Puntos acumulados en todos los Mundiales: Brasil, Argentina y Uruguay contra el resto (fuente: FIFA).
13. Goles de Messi vs Pelé con la curva de la carrera. Cuidado: el total de Pelé cambia según se cuenten amistosos
    (verificar ambas cifras en la fuente antes de usarlas), y Messi sigue jugando: decir la fecha del dato.
