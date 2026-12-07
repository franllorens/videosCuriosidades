# Cómo escribir el guion

## Formato de `videos/<slug>/guion.json`

```json
{
 "titulo": "En 1970, un venezolano era más rico que un español",
 "descripcion": "Dos o tres frases para YouTube. Sus cifras también se validan.",
 "hashtags": ["venezuela", "españa", "economia", "latinoamerica", "datos", "shorts"],
 "fuente_pantalla": "Fuente: Maddison Project Database 2023 (vía Our World in Data)",
 "musica": {"animo": "tensa"},
 "escenas": [
  {"key": "hook", "tipo": "duelo",
   "params": {"a": "VEN", "b": "ESP", "titulo": "1970", "pregunta": "¿Quién era más rico?", "monedas": [14, 10]},
   "voz": "En mil novecientos setenta, un venezolano promedio... era más rico que un español.",
   "texto": "En 1970, un venezolano promedio era más rico que un español."},
  {"key": "caida", "tipo": "cifra", "params": {"pais": "VEN", "valor": -71, "rango": "2013 → 2022"},
   "voz": "Y desde el dos mil trece, el ingreso por persona se desplomó: cayó un setenta y uno por ciento.",
   "texto": "Y desde 2013, el ingreso por persona se desplomó: cayó un 71%.",
   "marcas": {"cambio": "desde"}}
 ],
 "tomas": [["hook", "petroleo"], ["grafico", "europa"], ["caida", "final"]]
}
```

- `key`: nombre único de la escena. `tipo`: escena de la biblioteca o propia (si falta, se usa `key`).
- `voz`: lo que dice el narrador. **Números en palabras** ("mil novecientos ochenta y tres", "setenta y uno por
  ciento"). Whisper verifica que se diga exactamente esto.
- `texto`: el subtítulo. Mismo contenido que la voz, con cifras ("1983", "71%"). Se corta solo en trozos.
- `marcas`: `{"nombre": "palabra"}`: el segundo en que se dice esa palabra (la primera vez dentro de la escena)
  llega a la escena como `M("nombre", defecto)`. Las escenas de la biblioteca usan: `pausa` (grafico),
  `cambio` (cifra), `pregunta` (veces), `resaltar` (barras), `cuenta` (multitud).
- `tomas`: escenas que se leen en una sola generación para que la entonación fluya. De a dos, 10–18 s por toma.
  Tienen que cubrir todas las escenas en orden.
- `musica` (opcional): `animo` = alegre | epica | tensa | curiosa, `tempo` en bpm. Si falta, se elige según el slug.
- `fuente_pantalla`: obligatoria; se ve chica abajo durante todo el video.

## Estructura que funciona (35–50 s)

1. **Gancho (0–5 s)**: el dato sorprendente, dicho como afirmación. "En 1970, un venezolano promedio... era más
   rico que un español." Nada de "hola", ni "¿sabías que...?".
2. **Por qué (5–13 s)**: la causa o el contexto, con una imagen concreta (petróleo, fábricas, soja, turismo).
3. **El giro (13–20 s)**: el momento en que cambia todo, con el gráfico o el hito. "Pero en 1983..."
4. **Qué pasó después (20–35 s)**: uno o dos hechos que expliquen el giro.
5. **Hoy (35–45 s)**: el contraste final con una cifra fuerte ("6 veces") y una **pregunta para comentar**.

## Escribir para el oído

- Frases cortas, una idea por frase. Si una frase no se puede decir de un aliento, partila.
- La puntuación manda las pausas: coma = respiro (0,2 s), punto = pausa (0,4 s), `...` = suspenso (0,6 s),
  `¿?` = cambio de tono. Para dar énfasis antes de un dato, poné `...` antes.
- Conectores que encadenan escenas: "Pero...", "Tres años después...", "Mientras tanto...", "Y hoy...".
- Español neutro latino: "dinero" (no plata/lana/pasta), "auto", "computadora"; sin voseo ni modismos.
- Siglas: evitalas en la voz ("la Unión Europea", no "UE"; "el ingreso por persona", no "PBI per cápita").
- Redondeos honestos y con la misma palabra que el dato: "cayó un setenta y uno por ciento" (−71,5 %),
  "seis veces más" (6,48×). Si el dato es "PBI per cápita PPP", decí "ingreso por persona".
- Nada de afirmaciones causales que los datos no muestran. "Dependía del petróleo" está respaldado
  (combustibles = 98 % de las exportaciones); "por culpa de X gobierno" no.

## Título y descripción

- Título = el gancho, menos de 70 caracteres, sin clickbait falso.
- Descripción: 2–3 frases con las cifras clave (se validan contra `datos.json`). La lista de fuentes y la
  atribución de la voz se agregan solas.
