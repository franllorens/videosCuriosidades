// Escenas propias de "Corea vs Argentina"

// Balanza: el país rico pesa (y baja) con su pila de monedas; el pobre queda arriba con casi nada.
// p: {pesado, liviano, titulo, subtitulo}. Marca "veces": aparece el subtítulo.
S.balanza = (lt, d, p) => {
  let s = bgGrad("gbz", "#FDE2E4", "#FFF1E6") + ground("#E9C46A", 1290);
  s += g(txt(540, 330, p.titulo, 230, "#fff", { stroke: OUT, sw: 18 }), `translate(540,250) scale(${eob(prog(lt, 0, .45))}) translate(-540,-250)`);
  const sv = M("veces", 2.6);
  s += g(txt(540, 450, (p.subtitulo || "").toUpperCase(), 72, colorPais(p.pesado), { stroke: OUT, sw: 14 }), `translate(540,425) scale(${eob(prog(lt, sv, sv + .35))}) translate(-540,-425)`, prog(lt, sv, sv + .1));
  const k = eob(prog(lt, .5, 1.6)), a = -13 * k + 1.2 * Math.sin(lt * 2.2) * k;   // se inclina hacia el pesado
  const PX = 540, PY = 760, L = 330, rad = a * Math.PI / 180;
  // pie
  s += `<path d="M${PX - 120} 1290 L${PX} ${PY} L${PX + 120} 1290 Z" fill="#8D6E63" stroke="${OUT}" stroke-width="7" stroke-linejoin="round"/>`;
  const ends = [-1, 1].map(sg => [PX + sg * L * Math.cos(rad), PY + sg * L * Math.sin(rad)]);
  s += `<line x1="${ends[0][0]}" y1="${ends[0][1]}" x2="${ends[1][0]}" y2="${ends[1][1]}" stroke="${OUT}" stroke-width="34" stroke-linecap="round"/>
        <line x1="${ends[0][0]}" y1="${ends[0][1]}" x2="${ends[1][0]}" y2="${ends[1][1]}" stroke="#B0BEC5" stroke-width="20" stroke-linecap="round"/>
        <circle cx="${PX}" cy="${PY}" r="22" fill="#FFCC00" stroke="${OUT}" stroke-width="6"/>`;
  const lados = [[ends[0], p.pesado, 14, "happy"], [ends[1], p.liviano, 1, lt > 1.2 ? "wow" : "happy"]];
  for (const [[ex, ey], code, n, mood] of lados) {
    const py = ey + 170;
    s += `<line x1="${ex}" y1="${ey}" x2="${ex - 100}" y2="${py}" stroke="${OUT}" stroke-width="5"/><line x1="${ex}" y1="${ey}" x2="${ex + 100}" y2="${py}" stroke="${OUT}" stroke-width="5"/>`;
    s += `<path d="M${ex - 120} ${py} Q${ex} ${py + 50} ${ex + 120} ${py} Z" fill="#90A4AE" stroke="${OUT}" stroke-width="6"/>`;
    s += coinStack(ex, py, n, .8, prog(lt, .2, 1.2));
    s += person(ex, py - n * 13 - 14, .42, { pais: code, mood, glasses: n > 5 && lt > 1.4, bounce: n > 5 ? Math.abs(Math.sin(lt * 6)) * 14 : 0, armL: n > 5 ? 215 : 150, armR: n > 5 ? -45 : 30 });
    s += txt(ex, 1380, nombrePais(code).toUpperCase(), 54, colorPais(code), { stroke: OUT, sw: 10 });
  }
  return s;
};

// Fábrica que manda cajas por una cinta hasta un barco; contador de exportaciones.
// p: {pais, titulo, valor0, valor1, rango, etiqueta}. Marca "sube": arranca el contador.
S.fabrica = (lt, d, p) => {
  let s = bgGrad("gfa", "#BDE0FE", "#E7F5FF");
  s += `<rect x="0" y="1290" width="700" height="630" fill="#A3B18A"/><rect x="700" y="1250" width="380" height="670" fill="#1E6F9F"/>`;
  for (let i = 0; i < 6; i++) s += `<path d="M${700 + i * 70} ${1262 + 6 * Math.sin(lt * 3 + i)} q17 -10 35 0 t35 0" stroke="#7EC8E3" stroke-width="5" fill="none"/>`;
  // fábrica con techo de sierra y chimenea
  s += `<rect x="40" y="940" width="400" height="350" fill="#E76F51" stroke="${OUT}" stroke-width="7"/>`;
  for (let i = 0; i < 4; i++) s += `<path d="M${40 + i * 100} 940 L${40 + i * 100} 860 L${140 + i * 100} 940 Z" fill="#F4A261" stroke="${OUT}" stroke-width="7" stroke-linejoin="round"/>`;
  s += `<rect x="330" y="720" width="60" height="220" fill="#6D6875" stroke="${OUT}" stroke-width="7"/>`;
  for (let i = 0; i < 5; i++) { const q = (lt * .5 + i / 5) % 1; s += `<circle cx="${360 + q * 120}" cy="${700 - q * 380}" r="${26 + q * 50}" fill="#fff" opacity="${.85 * (1 - q)}"/>`; }
  for (let i = 0; i < 3; i++) s += `<rect x="${80 + i * 115}" y="1020" width="80" height="80" rx="8" fill="#FFE066" stroke="${OUT}" stroke-width="5"/>`;
  s += `<rect x="190" y="1160" width="90" height="130" fill="#264653" stroke="${OUT}" stroke-width="6"/>`;
  // cinta
  s += `<rect x="430" y="1180" width="360" height="26" rx="13" fill="#495057" stroke="${OUT}" stroke-width="6"/>`;
  for (let i = 0; i < 6; i++) s += `<circle cx="${450 + i * 64}" cy="1193" r="7" fill="#ADB5BD" transform="rotate(${lt * 300} ${450 + i * 64} 1193)"/>`;
  const cols = ["#E63946", "#FFCC00", "#2EC27E", "#5BC0EB"];
  for (let i = 0; i < 4; i++) { const q = (lt * .35 + i / 4) % 1; s += `<rect x="${440 + q * 330}" y="1130" width="56" height="50" rx="6" fill="${cols[i]}" stroke="${OUT}" stroke-width="5"/>`; }
  // barco que se va llenando
  const sb = M("sube", 2.2), kk = eio(prog(lt, sb, sb + 1.2));
  const bx = 900, by = 1250 + 8 * Math.sin(lt * 2);
  let carga = "";
  const n = Math.round(lerp(1, 9, kk));
  for (let i = 0; i < n; i++) carga += `<rect x="${-120 + (i % 3) * 80}" y="${-70 - Math.floor(i / 3) * 52}" width="76" height="48" fill="${cols[i % 4]}" stroke="${OUT}" stroke-width="4"/>`;
  s += g(carga + `<path d="M-160 -20 L160 -20 L120 50 L-130 50 Z" fill="#3C4A5C" stroke="${OUT}" stroke-width="7"/>`, `translate(${bx},${by})`);
  // textos
  s += g(txt(540, 260, (p.titulo || "").toUpperCase(), 92, "#fff", { stroke: OUT, sw: 14 }), "", prog(lt, 0, .3));
  const v = lerp(p.valor0, p.valor1, kk);
  s += g(txt(540, 500, `${num(v)}%`, 190, "#2EC27E", { stroke: "#fff", sw: 14 }), `translate(540,440) scale(${0.85 + 0.15 * eob(prog(lt, sb, sb + .4))}) translate(-540,-440)`, prog(lt, sb - .3, sb));
  s += g(txt(540, 590, (p.etiqueta || "").toUpperCase(), 40, "#1b1b2f", { font: "Fira Sans", weight: 600 }) + txt(540, 660, p.rango || "", 56, "#1b1b2f"), "", prog(lt, sb, sb + .4));
  s += person(560, 1290, .45, { pais: p.pais, mood: "happy", bounce: Math.abs(Math.sin(lt * 6)) * 12, armL: 220, armR: -40 });
  return s;
};

// Tubos de ensayo que se llenan según el valor de cada país.
// p: {titulo, subtitulo, items: [{pais, valor, texto}], max}. Marcas con el nombre de cada país en minúscula ("corea", "argentina").
S.laboratorio = (lt, d, p) => {
  let s = `<rect width="1080" height="1920" fill="#14213D"/>`;
  for (let i = 0; i < 18; i++) s += `<circle cx="${(i * 173) % 1080}" cy="${(i * 311) % 1300 + 100}" r="3" fill="#fff" opacity="${.2 + .2 * Math.sin(lt * 2 + i)}"/>`;
  s += g(txt(540, 260, (p.titulo || "").toUpperCase(), 100, "#fff", { stroke: OUT, sw: 14 }), `translate(540,230) scale(${eob(prog(lt, 0, .4))}) translate(-540,-230)`);
  s += g(txt(540, 340, (p.subtitulo || "").toUpperCase(), 38, "#9FB3D1", { font: "Fira Sans", weight: 600 }), "", prog(lt, .3, .6));
  const vmax = p.max || Math.max(...p.items.map(i => i.valor)) * 1.3;
  const TOP = 470, BOT = 1150, W = 190;
  s += `<rect x="60" y="${BOT + 40}" width="960" height="40" rx="10" fill="#6C584C" stroke="${OUT}" stroke-width="6"/>`;
  p.items.forEach((it, i) => {
    const cx = 300 + i * 420, col = colorPais(it.pais);
    const t0 = M(nombrePais(it.pais).toLowerCase().split(" ")[0], .6 + i * 1.2), k = eio(prog(lt, t0, t0 + 1.4));
    const h = (BOT - TOP) * it.valor / vmax * k, ly = BOT - h;
    const tube = `M${cx - W / 2} ${TOP} L${cx - W / 2} ${BOT - W / 2} A${W / 2} ${W / 2} 0 0 0 ${cx + W / 2} ${BOT - W / 2} L${cx + W / 2} ${TOP}`;
    const id = "tb" + i;
    s += `<defs><clipPath id="${id}"><path d="${tube} Z"/></clipPath></defs>`;
    s += `<path d="${tube} Z" fill="#ffffff" opacity=".12"/>`;
    s += `<g clip-path="url(#${id})"><rect x="${cx - W / 2}" y="${ly}" width="${W}" height="${h + 10}" fill="${col}"/>`;
    for (let b = 0; b < 6; b++) { const q = (lt * .6 + b / 6) % 1; if (h > 40) s += `<circle cx="${cx - 50 + (b * 37) % 100}" cy="${BOT - q * h}" r="${6 + (b % 3) * 3}" fill="#fff" opacity=".45"/>`; }
    s += `</g><path d="${tube}" fill="none" stroke="#E9ECEF" stroke-width="10" stroke-linecap="round"/><rect x="${cx - W / 2 - 20}" y="${TOP - 16}" width="${W + 40}" height="22" rx="11" fill="#E9ECEF"/>`;
    if (k > 0) s += txt(cx, Math.min(ly - 30, BOT - 40), it.texto, 84, "#fff", { stroke: OUT, sw: 12, op: prog(lt, t0, t0 + .3) });
    s += flag(it.pais, cx - 45, BOT + 95, 90, 60) + txt(cx, BOT + 210, nombrePais(it.pais).toUpperCase(), 44, "#fff", { stroke: col, sw: 8 });
  });
  return s;
};

// Torres de monedas: cada país arranca con 1 moneda (el año base) y crece hasta "valor" monedas, con su
// personaje subido arriba. p: {titulo, subtitulo, items: [{pais, valor, texto, marca}]}. Cada torre crece
// desde su marca (M(item.marca)).
S.torres = (lt, d, p) => {
  let s = bgGrad("gto", "#0B1D33", "#1D3557");
  for (let i = 0; i < 14; i++) s += `<circle cx="${(i * 211) % 1080}" cy="${(i * 137) % 900 + 120}" r="3" fill="#fff" opacity="${.15 + .15 * Math.sin(lt * 2 + i)}"/>`;
  s += `<rect x="0" y="1250" width="1080" height="670" fill="#2B2D42"/>`;
  s += g(txt(540, 250, (p.titulo || "").toUpperCase(), 100, "#fff", { stroke: OUT, sw: 14 }), `translate(540,220) scale(${eob(prog(lt, 0, .4))}) translate(-540,-220)`);
  s += g(txt(540, 330, (p.subtitulo || "").toUpperCase(), 38, "#9FB3D1", { font: "Fira Sans", weight: 600 }), "", prog(lt, .3, .6));
  const SC = .85, STEP = 16 * SC;
  p.items.forEach((it, i) => {
    const cx = 320 + i * 440, col = colorPais(it.pais);
    const t0 = M(it.marca, .8 + i * 2.5), k = eio(prog(lt, t0, t0 + 1.1));
    const n = Math.max(1, Math.round(lerp(1, it.valor, k)));
    s += coinStack(cx, 1250, n, SC, 1);
    const top = 1250 - n * STEP - 10;
    const wow = k > .95 && it.valor > 10;
    s += person(cx, top, .34, { pais: it.pais, mood: k > .95 ? (wow ? "wow" : "sad") : "happy", glasses: wow,
      bounce: wow ? Math.abs(Math.sin(lt * 6)) * 10 : 0, armL: wow ? 215 : 160, armR: wow ? -45 : 20 });
    const mult = lerp(1, it.valor, k);
    const lab = k >= 1 ? it.texto : "×" + num(mult, mult < 10 ? 1 : 0);
    s += txt(cx, top - 190, lab, 110, k >= 1 ? "#FFCC00" : "#fff", { stroke: OUT, sw: 14 });
    s += flag(it.pais, cx - 45, 1280, 90, 60) + txt(cx, 1395, nombrePais(it.pais).toUpperCase(), 44, "#fff", { stroke: col, sw: 8 });
  });
  return s;
};
