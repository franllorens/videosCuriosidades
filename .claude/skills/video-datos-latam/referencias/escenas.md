# Escenas

Lienzo de 1080×1920. Zonas: barra de progreso arriba (y < 10), títulos 200–450, acción 450–1300,
**subtítulo 1400–1530 (dejarlo libre)**, fuente 1880. La interfaz de YouTube Shorts tapa más o menos los
últimos 350 px y una columna a la derecha (x > 950) desde y = 900: no pongas datos clave ahí.
Países siempre por ISO3 (`motor/paises.json`).

## Biblioteca (`motor/escenas.js`)

| tipo | sirve para | params | marca |
|---|---|---|---|
| `duelo` | gancho: dos países frente a frente sobre pilas de monedas | `a`, `b`, `titulo` (p. ej. el año), `pregunta`, `monedas: [na, nb]` (más monedas = más rico; el que tiene más festeja con anteojos), `cielo`: dia\|tarde\|noche, `gafas` | — |
| `petroleo` | riqueza por un recurso: pozo, barriles, monedas a la bolsa | `pais`, `titulo`, `subtitulo`, `cielo` | — |
| `grafico` | líneas que avanzan año a año, se frenan en el año clave con un cartel | `series: [ISO3…]` (2–3), `fuente` (p. ej. `pib_pc`), `desde`, `hasta`, `pausa` (año clave), `etiqueta`, `unidad`, `miles`, `proyeccion` (año desde el que la serie es proyección: fondo sombreado, línea punteada y "PROYECCIÓN ONU") | `pausa`: llega al año clave |
| `hito` | un año que cambia todo (tratado, reforma, mundial) | `año`, `linea1`, `linea2`, `pais`, `decor`: estrellas\|confeti\|ninguno, `edificios`, `fondo: [color, color]` | — |
| `cifra` | un número grande que cuenta (caída o subida) y el personaje reacciona | `pais`, `valor` (negativo = caída, lluvia, cara triste; positivo = sol, festejo), `sufijo` ("%"), `dec` (decimales), `rango` ("2013 → 2022"), `etiqueta`, `aviso` (texto antes del golpe), `objeto`: pozo\|ninguno, `monedas: [desde, hasta]` | `cambio`: arranca la cuenta |
| `veces` | cierre: "X VECES MÁS…" con bolsas de dinero y pregunta | `ganador`, `perdedor`, `titulo` ("HOY"), `numero` ("6 veces"), `texto`, `pregunta`, `bolsas: [perdedor, ganador]` | `pregunta` |
| `barras` | comparar 3–7 países en un año | `titulo`, `subtitulo`, `items: [{pais, valor, texto?}]` (de `datos.py ranking`), `resaltar` (ISO3), `dec`, `prefijo`, `sufijo`, `fondo` | `resaltar` |
| `multitud` | población: dos grupos de personitas proporcionales | `a`, `b`, `valores: [va, vb]`, `titulo`, `año`, `unidad` ("MILLONES"), `divisor` (1e6), `dec` | `cuenta` |
| `podio` | ranking 1-2-3 con personajes | `titulo`, `subtitulo`, `items: [1.º, 2.º, 3.º]`, `pregunta` (cartel para comentar), `textos` opcionales (caen en la zona del subtítulo: evitalos) | `pregunta` |
| `calendario` | paso del tiempo entre dos años | `desde`, `hasta`, `texto`, `pais` opcional | — |

Los valores de `items`, `valores` y `valor` tienen que salir de `datos.json` (la validación lo controla).
`grafico` lee las series directo de `datos.json` (corré `datos.py serie` o `cruces` para esos países).

## Escenas propias ya hechas (copiables a otro video)

`balanza`, `fabrica`, `torres`, `laboratorio` (videos/corea-argentina) · `tabla` (ranking en papel viejo), `canal`
(videos/panama-argentina) · `familias` (hijos por mujer, videos/poblacion-colombia) · `billetes` (sueldo del mes),
`carrera` (carrera de barras año a año desde una serie, videos/sueldo-minimo) · `camino` (carriles con los años de
vida sobre una regla), `cien` (grilla de 100 personas, antes y después; videos/esperanza-vida) · `pueblo` (casas que se prenden o apagan
según los habitantes, varios años con marcas p1, p2…), `cumbres` (línea del tiempo con banderas en el año de cada
máximo), `hijos20` (grilla de 20 fichas con umbral; videos/poblacion-2100). Si una se repite mucho, pasala a la
biblioteca, pero cambiale algo al reusarla para que los videos no se vean iguales.

## Escenas propias del video (`videos/<slug>/escenas.js`)

Cada video tiene que tener al menos una escena dibujada para ese tema. Se escribe igual que las de la
biblioteca y se usa con `"tipo": "<nombre>"` en el guion. Ejemplo:

```js
// Barco que se va cargado de contenedores (exportaciones)
S.barco = (lt, d, p) => {
  let s = bgGrad("gb", "#7EC8E3", "#D6F0FA") + `<rect y="1150" width="1080" height="770" fill="#1E6F9F"/>`;
  const x = lerp(-300, 1300, prog(lt, .5, d));                     // cruza la pantalla en toda la escena
  const n = Math.round(lerp(1, 12, prog(lt, 0, M("carga", 1.5))));  // se carga hasta la palabra marcada
  let carga = "";
  for (let i = 0; i < n; i++) carga += `<rect x="${-180 + (i % 6) * 60}" y="${-80 - Math.floor(i / 6) * 50}" width="56" height="46" fill="${["#E63946", "#FFCC00", "#2EC27E"][i % 3]}" stroke="${OUT}" stroke-width="4"/>`;
  s += g(`<path d="M-220 0 L220 0 L180 80 L-180 80 Z" fill="#3C4A5C" stroke="${OUT}" stroke-width="7"/>` + carga, `translate(${x},${1150 + 8 * Math.sin(lt * 2)})`);
  s += g(txt(540, 330, (p.titulo || "").toUpperCase(), 110, "#fff", { stroke: OUT, sw: 14 }), "", prog(lt, 0, .3));
  s += person(200, 1140, 0.6, { pais: p.pais, mood: "happy", armL: 220, armR: -40, bounce: Math.abs(Math.sin(lt * 6)) * 16 });
  return s;
};
```

Herramientas disponibles (`motor/motor.js`):
- Tiempo: `prog(t, a, b)` (0→1 entre a y b), `eio` (suave), `eob` (rebote al aparecer), `lerp`, `clamp`, `M(marca, defecto)`.
- Dibujo: `txt(x, y, texto, tamaño, color, {font: "Anton"|"Fira Sans", stroke, sw, anchor, op, weight})`,
  `g(svg, transform, opacidad)`, `bgGrad(id, color1, color2)`, `ground(color, y)`, `star(cx, cy, r, color, rot)`.
- Objetos: `person(x, y, escala, {pais, mood: happy|sad|wow|angry, bounce, armL, armR, glasses})` (origen en
  los pies; mide ~460 px a escala 1), `flag(ISO3, x, y, w, h)`, `coinStack(x, y, n, escala, aparición)`,
  `moneyBag(x, y, escala)`, `pumpJack(x, y, ángulo, escala, roto)`, `barrel(x, y, rot, escala)`.
- Color: `colorPais(ISO3)`; `colorClaro(ISO3)` lo aclara si es muy oscuro (para fondos oscuros).
- Datos: `SERIE(ISO3, fuente)` → `[[año, valor]…]`, `valorEn(serie, año)`, `nombrePais`, `colorPais`, `num(v, dec)`, `fmt`.
- Estilo: contorno `OUT` (#1b1b2f) de 5–8 px en todo, colores planos y saturados, textos en Anton con borde.
  Todo se mueve un poco (rebote, balanceo): una escena quieta se siente muerta.

Probá siempre con `--preview` en varios segundos de la escena antes del render.
