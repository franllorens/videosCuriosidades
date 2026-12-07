// Biblioteca de escenas reutilizables. Cada una: S.tipo = (lt, d, p) => svg
//   lt = tiempo local en segundos, d = duración de la escena, p = parámetros de guion.json ("params").
// Países por ISO3 (motor/paises.json). Las marcas del guion se leen con M("nombre", segundosPorDefecto).
// Catálogo con parámetros y ejemplos: .claude/skills/video-datos-latam/referencias/escenas.md

const CIELOS = {
  dia: ["#9AD8FF", "#E8F7FF", "#FFE066", "#8BD17C"],
  tarde: ["#FF9F5A", "#FFE3B3", "#FFD166", "#E0B070"],
  noche: ["#1B2A4A", "#3E5C8A", "#F4F1DE", "#3D5A40"],
  gris: ["#4A4E5A", "#7C808C", "#C9CED6", "#5E5448"],
};
const up = s => String(s).toUpperCase();

// ---------- duelo: dos personajes sobre pilas de monedas (ideal para el gancho) ----------
// p: {a, b, titulo, pregunta, monedas: [na, nb], cielo: dia|tarde|noche, gafas: true}
S.duelo = (lt, d, p) => {
  const [c1, c2, sun, gr] = CIELOS[p.cielo || "dia"];
  const [na, nb] = p.monedas || [14, 10];
  const pop = eob(prog(lt, 0, .45));
  let s = bgGrad("gh", c1, c2) + `<circle cx="900" cy="330" r="${90 + 6 * Math.sin(lt * 3)}" fill="${sun}"/>` + ground(gr);
  s += g(txt(540, 330, p.titulo || "", 230, "#fff", { stroke: OUT, sw: 18 }), `translate(540,250) scale(${pop}) translate(-540,-250)`);
  s += g(txt(540, 440, up(p.pregunta || ""), 74, "#FFCC00", { stroke: OUT, sw: 14 }), "", prog(lt, .4, .8));
  const k = prog(lt, .3, 2.2);
  s += coinStack(250, 1235, na, 1, k) + coinStack(830, 1235, nb, 1, k);
  const ha = clamp(k * na, 0, na) * 16, hb = clamp(k * nb, 0, nb) * 16;
  const aWins = na >= nb;
  s += person(250, 1250 - ha - 20, 0.95, { pais: p.a, mood: aWins ? "happy" : (lt > 2 ? "wow" : "happy"), glasses: aWins && p.gafas !== false && lt > 1.6, bounce: aWins ? Math.abs(Math.sin(lt * 6)) * 18 : 0, armL: 210, armR: -60 });
  s += person(830, 1250 - hb - 20, 0.95, { pais: p.b, mood: !aWins ? "happy" : (lt > 2 ? "wow" : "happy"), glasses: !aWins && p.gafas !== false && lt > 1.6, bounce: !aWins ? Math.abs(Math.sin(lt * 6)) * 18 : 0, armL: 150, armR: 30 });
  s += g(txt(250, 1345, up(nombrePais(p.a)), 62, colorPais(p.a), { stroke: OUT, sw: 12 }) + txt(830, 1345, up(nombrePais(p.b)), 62, colorPais(p.b), { stroke: OUT, sw: 12 }), "", prog(lt, 1, 1.4));
  return s;
};

// ---------- petroleo: pozo, barriles y monedas que entran (riqueza por un recurso) ----------
// p: {pais, titulo: "PETRÓLEO", subtitulo: "= DINERO QUE ENTRA", cielo: tarde}
S.petroleo = (lt, d, p) => {
  const [c1, c2, sun, gr] = CIELOS[p.cielo || "tarde"];
  let s = bgGrad("gp", c1, c2) + `<circle cx="540" cy="560" r="170" fill="${sun}" opacity=".8"/>` + ground(gr, 1300);
  s += g(txt(540, 300, up(p.titulo || "PETRÓLEO"), 150, "#1F1F1F", { stroke: "#fff", sw: 16 }), `translate(540,250) scale(${eob(prog(lt, 0, .4))}) translate(-540,-250)`);
  s += g(txt(540, 400, up(p.subtitulo || "= DINERO QUE ENTRA"), 66, "#fff", { stroke: OUT, sw: 12 }), "", prog(lt, 1.2, 1.6));
  s += pumpJack(360, 1110, 16 * Math.sin(lt * 3.2), 1.05);
  for (let i = 0; i < 4; i++) { const q = ((lt * 0.45 + i * 0.25) % 1); s += barrel(470 + q * 500, 1240, q * 360, 0.75); }
  for (let i = 0; i < 6; i++) {
    const q = ((lt * 0.7 + i / 6) % 1);
    const cx = lerp(700, 880, q), cy = 1180 - Math.sin(q * Math.PI) * 420 - q * 40;
    s += `<g opacity="${q < .9 ? 1 : (1 - q) * 10}"><ellipse cx="${cx}" cy="${cy}" rx="${30 * Math.abs(Math.cos(lt * 8 + i))}" ry="30" fill="#FFC83D" stroke="${OUT}" stroke-width="5"/></g>`;
  }
  s += moneyBag(880, 1180, 0.9 + 0.35 * prog(lt, 0, d));
  s += person(150, 1310, 0.62, { pais: p.pais, mood: "happy", bounce: Math.abs(Math.sin(lt * 7)) * 14, armL: 230, armR: -50 });
  return s;
};

// ---------- grafico: líneas que avanzan año a año, con pausa en el año clave ----------
// p: {series: [ISO3, ISO3, ...], fuente?, desde, hasta, pausa: año, etiqueta: "1983: ESPAÑA PASA ADELANTE",
//     unidad: "INGRESO POR PERSONA (US$ DE 2011)", miles: true (eje en "k")}
// Marca opcional "pausa": cuándo llega al año clave (por defecto 1,3 s).
S.grafico = (lt, d, p) => {
  const codes = p.series, desde = p.desde, hasta = p.hasta, pausa = p.pausa || Math.round((desde + hasta) / 2);
  const ser = codes.map(c => SERIE(c, p.fuente).filter(([y]) => y >= desde && y <= hasta));
  let s = `<rect width="1080" height="1920" fill="#0E1A2B"/>`;
  const t1 = M("pausa", 1.3), t2 = t1 + 1.3;
  const yr = lt < t1 ? lerp(desde, pausa, eio(lt / t1)) : lt < t2 ? pausa : lerp(pausa, hasta, eio(prog(lt, t2, d - .6)));
  const X0 = 110, X1 = 900, Y0 = 1240, Y1 = 600;
  const vmax0 = Math.max(...ser.flat().map(q => q[1]));
  const mag = Math.pow(10, Math.floor(Math.log10(vmax0))), step = vmax0 / mag > 5 ? mag * 2 : vmax0 / mag > 2 ? mag : mag / 2;
  const VMAX = Math.ceil(vmax0 * 1.08 / step) * step;
  const px = y => X0 + (y - desde) / (hasta - desde) * (X1 - X0), py = v => Y0 - v / VMAX * (Y0 - Y1);
  const lab = v => p.miles === false ? num(v) : v >= 1e6 ? num(v / 1e6) + "M" : v >= 1000 ? num(v / 1000) + "k" : num(v);
  for (let v = step; v < VMAX; v += step) s += `<line x1="${X0}" x2="${X1}" y1="${py(v)}" y2="${py(v)}" stroke="#22324A" stroke-width="3"/>` + txt(X0 - 14, py(v) + 10, lab(v), 30, "#7D8BA3", { font: "Fira Sans", anchor: "end" });
  const ystep = (hasta - desde) > 50 ? 20 : (hasta - desde) > 20 ? 10 : 5;
  for (let y = Math.ceil(desde / ystep) * ystep; y <= hasta; y += ystep) s += txt(px(y), Y0 + 50, y, 30, "#7D8BA3", { font: "Fira Sans" });
  // proyección (opcional): desde ese año el fondo se sombrea y las líneas van punteadas
  const pr = p.proyeccion;
  if (pr && yr >= pr) {
    const kp = prog(yr, pr, pr + 4);
    s += `<rect x="${px(pr)}" y="${Y1 - 40}" width="${X1 - px(pr)}" height="${Y0 - Y1 + 40}" fill="#ffffff" opacity="${.06 * kp}"/>` +
      `<line x1="${px(pr)}" x2="${px(pr)}" y1="${Y1 - 40}" y2="${Y0}" stroke="#7D8BA3" stroke-width="3" stroke-dasharray="10 10" opacity="${kp}"/>` +
      g(txt(px(pr) + 16, Y0 - 18, "PROYECCIÓN ONU", 30, "#AFC3E0", { anchor: "start", font: "Fira Sans", weight: 700 }), "", kp);
  }
  const heads = ser.map((arr, k) => {
    const col = colorClaro(codes[k]);
    let path = "", dash = "", last = null;
    for (const [y, v] of arr) {
      if (y > yr) break;
      const pt = `${px(y)} ${py(v)}`;
      if (pr && y >= pr) dash += `${dash ? "L" : "M"}${pt}`;
      if (!pr || y <= pr) path += `${path ? "L" : "M"}${pt}`;
      last = [y, v];
    }
    if (last && yr > last[0]) { const v = valorEn(arr, yr), pt = `L${px(yr)} ${py(v)}`; if (pr && yr > pr) dash += dash ? pt : `M${px(last[0])} ${py(last[1])}${pt}`; else path += pt; last = [yr, v]; }
    if (!last) last = arr[0];
    s += `<path d="${path}" fill="none" stroke="${col}" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>`;
    if (dash) s += `<path d="${dash}" fill="none" stroke="${col}" stroke-width="10" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="4 18"/>`;
    return { x: px(last[0]), y: py(last[1]), v: last[1], col, code: codes[k] };
  });
  for (const h of heads) s += flag(h.code, h.x + 18, h.y - 16, 48, 32) + `<circle cx="${h.x}" cy="${h.y}" r="14" fill="${h.col}" stroke="#0E1A2B" stroke-width="5"/>`;
  if (p.etiqueta && lt > t1 - .1 && lt < t2 + .8) {
    const k = prog(lt, t1 - .1, t1 + .3), cx = clamp(px(pausa), 340, 740);
    const cy = Math.min(...ser.map(a => py(valorEn(a, pausa))));
    s += `<circle cx="${px(pausa)}" cy="${cy}" r="${30 + 60 * k}" fill="none" stroke="#fff" stroke-width="6" opacity="${1 - k * .6}"/>`;
    s += g(`<rect x="${cx - 320}" y="${cy - 230}" width="640" height="110" rx="24" fill="${heads[heads.length - 1].col}" stroke="#fff" stroke-width="6"/>` + txt(cx, cy - 155, up(p.etiqueta), 46, "#fff", { stroke: OUT, sw: 6 }), "", prog(lt, t1, t1 + .3) * (1 - prog(lt, t2 + .5, t2 + .8)));
  }
  s += txt(540, 330, Math.floor(yr), 200, "#fff", { stroke: "#0E1A2B", sw: 1 });
  s += txt(540, 420, up(p.unidad || ""), 44, "#7D8BA3");
  const xs = heads.length === 2 ? [300, 780] : heads.map((_, i) => 180 + i * 720 / Math.max(1, heads.length - 1));
  heads.forEach((h, i) => { s += txt(xs[i], 1400, up(nombrePais(h.code)) + " " + (h.v >= 1e6 ? num(h.v / 1e6, 1) + " M" : num(Math.round(h.v))), heads.length > 2 ? 40 : 52, h.col); });
  return s;
};

// ---------- hito: un año clave que cambia todo (entrada a un bloque, reforma, descubrimiento) ----------
// p: {año, linea1, linea2, pais, decor: "estrellas" | "confeti" | "ninguno", edificios: true, fondo: ["#1B3FA0", "#3E6BE0"]}
S.hito = (lt, d, p) => {
  const [b1, b2] = p.fondo || ["#1B3FA0", "#3E6BE0"];
  let s = bgGrad("ge", b1, b2) + ground("#2A2F5A", 1290);
  if (p.edificios !== false) {
    const B = [[60, 120, 330], [190, 110, 460], [310, 140, 380], [460, 120, 560], [590, 130, 420], [730, 120, 510], [860, 160, 360]];
    B.forEach(([x, w, h], i) => {
      const hh = h * eob(prog(lt, .6 + i * .12, 1.4 + i * .12));
      s += `<rect x="${x}" y="${1290 - hh}" width="${w}" height="${hh}" fill="#22306E" stroke="${OUT}" stroke-width="5"/>`;
      for (let wy = 1290 - hh + 30; wy < 1270; wy += 60) for (let wx = x + 22; wx < x + w - 30; wx += 44) s += `<rect x="${wx}" y="${wy}" width="22" height="30" fill="#FFE066" opacity=".75"/>`;
    });
  }
  const decor = p.decor || "estrellas";
  if (decor === "estrellas") for (let i = 0; i < 12; i++) {
    const a = i / 12 * 2 * Math.PI - Math.PI / 2, k = eob(prog(lt, .1 + i * .07, .7 + i * .07));
    s += star(lerp(540 + Math.cos(a) * 900, 540 + Math.cos(a) * 210, k), lerp(620 + Math.sin(a) * 900, 620 + Math.sin(a) * 210, k), 34, "#FFCC00", lt * 40);
  }
  if (decor === "confeti") for (let i = 0; i < 40; i++) {
    const x = (i * 137) % 1080, y = ((lt * 500 + i * 211) % 1500) - 100, c = ["#FFCC00", "#E63946", "#5BC0EB", "#7BC67E"][i % 4];
    s += `<rect x="${x}" y="${y}" width="18" height="30" fill="${c}" transform="rotate(${lt * 200 + i * 30} ${x + 9} ${y + 15})"/>`;
  }
  s += g(txt(540, 660, p.año, 120, "#fff", { stroke: OUT, sw: 12 }), `translate(540,620) scale(${eob(prog(lt, .9, 1.3))}) translate(-540,-620)`);
  s += g(txt(540, 230, up(p.linea1 || ""), 70, "#fff", { stroke: OUT, sw: 12 }) + txt(540, 315, up(p.linea2 || ""), 70, "#FFCC00", { stroke: OUT, sw: 12 }), "", prog(lt, 1.4, 1.8));
  s += person(540, 1300, 0.78, { pais: p.pais, mood: "happy", bounce: Math.abs(Math.sin(lt * 6)) * 40, armL: 220, armR: -40 });
  return s;
};

// ---------- cifra: un número grande que cuenta (caída o subida) con personaje que reacciona ----------
// p: {pais, valor: -71, sufijo: "%", rango: "2013 → 2022", etiqueta: "INGRESO POR PERSONA", aviso: "TODO DEPENDÍA DEL PETRÓLEO",
//     clima: lluvia|sol, objeto: "pozo" | "ninguno", monedas: [18, 5]}
// Marca "cambio": cuándo arranca la cuenta (por defecto 3,6 s). Acepta también la marca "caida" (compatibilidad).
S.cifra = (lt, d, p) => {
  const baja = p.valor < 0, lluvia = (p.clima || (baja ? "lluvia" : "sol")) === "lluvia";
  const [c1, c2, , gr] = CIELOS[lluvia ? "gris" : "dia"];
  let s = bgGrad("gc", c1, c2) + ground(gr, 1290);
  if (lluvia) for (let i = 0; i < 40; i++) {
    const x = (i * 97) % 1080, y = ((lt * 900 + i * 173) % 1400) + 100;
    s += `<line x1="${x}" y1="${y}" x2="${x - 12}" y2="${y + 50}" stroke="#AFC6DD" stroke-width="4" opacity=".5"/>`;
  } else s += `<circle cx="900" cy="980" r="${90 + 8 * Math.sin(lt * 3)}" fill="#FFE066"/>`;   // abajo a la derecha: no tapa textos
  if ((p.objeto || "ninguno") === "pozo") s += pumpJack(760, 1150, baja ? 22 : 16 * Math.sin(lt * 3), 0.8, baja);
  const b = M("cambio", M("caida", 3.6));
  const k = eio(prog(lt, b, Math.max(b + 1.5, d - 1.0)));
  const [m0, m1] = p.monedas || (baja ? [18, 5] : [5, 18]);
  const n = Math.round(lerp(m0, m1, k));
  s += coinStack(300, 1290, n, 1);
  s += person(300, 1290 - n * 16 - 24, 0.8, { pais: p.pais, mood: lt > b + .2 ? (baja ? "sad" : "happy") : "wow", armL: baja ? 120 : 220, armR: baja ? 60 : -40, bounce: !baja && lt > b ? Math.abs(Math.sin(lt * 6)) * 20 : 0 });
  if (p.rango) s += g(txt(540, 330, p.rango, 90, "#fff", { stroke: OUT, sw: 12 }), "", prog(lt, b - .2, b + .2));
  const dec = p.dec ?? 0, v = Math.round(Math.abs(p.valor) * k * 10 ** dec) / 10 ** dec, sign = baja ? "−" : "+";
  s += g(txt(540, 640, `${sign}${num(v, dec)}${p.sufijo ?? "%"}`, 260, baja ? "#FF4D5E" : "#2EC27E", { stroke: "#fff", sw: 16 }), `translate(540,560) scale(${0.8 + 0.2 * eob(prog(lt, b, b + .4))}) translate(-540,-560)`, prog(lt, b, b + .3));
  if (p.etiqueta) s += g(txt(540, 740, up(p.etiqueta), 56, "#fff", { stroke: OUT, sw: 10 }), "", prog(lt, b + .2, b + .6));
  if (p.aviso) s += g(txt(540, 330, up(p.aviso), 64, "#FFCC00", { stroke: OUT, sw: 12 }), "", prog(lt, 0.2, .5) * (1 - prog(lt, b - .4, b - .2)));
  return s;
};

// ---------- veces: "X VECES MÁS..." con bolsas de dinero y pregunta final (cierre) ----------
// p: {ganador, perdedor, titulo: "HOY", numero: "6 VECES", texto: "MÁS RICO EL ESPAÑOL", pregunta: "¿CÓMO PUDO PASAR?", bolsas: [1, 6]}
// Marca "pregunta": cuándo aparece la pregunta (por defecto 2,3 s).
S.veces = (lt, d, p) => {
  let s = bgGrad("gf", "#FFF4E0", "#FFE2B8") + ground("#F4C27A", 1290);
  const [bp, bg] = p.bolsas || [1, 6];
  s += g(txt(540, 360, up(p.titulo || "HOY"), 110, "#1b1b2f"), "", prog(lt, 0, .3));
  s += g(txt(540, 560, up(p.numero), 200, "#E63946", { stroke: OUT, sw: 14 }), `translate(540,480) scale(${eob(prog(lt, .4, .9))}) translate(-540,-480)`);
  s += g(txt(540, 650, up(p.texto || ""), 66, "#1b1b2f"), "", prog(lt, .7, 1));
  for (let i = 0; i < bg; i++) s += g(moneyBag(0, 0, .55), `translate(${480 + (i % 3) * 120},${1290 - Math.floor(i / 3) * 110}) scale(${eob(prog(lt, .6 + i * .12, 1 + i * .12))})`);
  for (let i = 0; i < bp; i++) s += g(moneyBag(0, 0, .55), `translate(${200},${1290 - i * 110}) scale(${eob(prog(lt, .5, .9))})`);
  s += person(200, 1290 - bp * 110, 0.55, { pais: p.perdedor, mood: "sad", armL: 120, armR: 60 });
  s += person(900, 1290, 0.55, { pais: p.ganador, mood: "wow", bounce: Math.abs(Math.sin(lt * 5)) * 16, armL: 210, armR: -30 });
  const q = M("pregunta", 2.3), ck = prog(lt, q, q + .4);
  if (p.pregunta) s += g(`<rect x="140" y="760" width="800" height="120" rx="30" fill="#1b1b2f"/>` + txt(540, 842, up(p.pregunta), 70, "#FFCC00"), `translate(540,820) scale(${eob(ck)}) translate(-540,-820)`, ck > 0 ? 1 : 0);
  return s;
};

// ---------- barras: compara varios países con barras que crecen ----------
// p: {titulo, subtitulo, items: [{pais, valor, texto?}], resaltar: ISO3, dec: 0, prefijo: "", sufijo: "", fondo: "#14213D"}
// Las barras se ordenan de mayor a menor. Marca "resaltar": cuándo se destaca el país (por defecto al terminar de crecer).
S.barras = (lt, d, p) => {
  const items = [...p.items].sort((a, b) => b.valor - a.valor);
  const n = items.length, vmax = Math.max(...items.map(i => i.valor));
  let s = `<rect width="1080" height="1920" fill="${p.fondo || "#14213D"}"/>`;
  s += g(txt(540, 260, up(p.titulo || ""), 84, "#fff", { stroke: OUT, sw: 12 }), `translate(540,230) scale(${eob(prog(lt, 0, .4))}) translate(-540,-230)`);
  if (p.subtitulo) s += g(txt(540, 340, up(p.subtitulo), 40, "#9FB3D1", { font: "Fira Sans", weight: 600 }), "", prog(lt, .3, .7));
  const top = 470, bottom = 1330, rowH = Math.min(150, (bottom - top) / n), barH = rowH * .52;
  const X0 = 300, X1 = 900, hl = M("resaltar", .8 + n * .25 + .6);
  items.forEach((it, i) => {
    const y = top + i * rowH, k = eio(prog(lt, .6 + i * .25, 1.6 + i * .25));
    const w = (X1 - X0) * it.valor / vmax * k, col = colorPais(it.pais);
    const dim = p.resaltar && it.pais !== p.resaltar && lt > hl ? .45 : 1;
    const pulse = p.resaltar === it.pais && lt > hl ? 1 + .05 * Math.sin((lt - hl) * 8) : 1;
    s += g(flag(it.pais, 40, y + barH / 2 - 26, 78, 52) + txt(285, y + barH / 2 + 14, up(nombrePais(it.pais)), nombrePais(it.pais).length > 10 ? 30 : 38, "#fff", { anchor: "end" }), "", dim);
    s += g(`<rect x="${X0}" y="${y}" width="${Math.max(0, w)}" height="${barH}" rx="12" fill="${col}" stroke="${OUT}" stroke-width="5"/>`
      + (k > 0 ? txt(X0 + w + 14, y + barH / 2 + 18, (p.prefijo || "") + (it.texto || num(it.valor * k, p.dec || 0)) + (p.sufijo || ""), 50, "#fff", { anchor: "start", stroke: OUT, sw: 8 }) : ""),
      `translate(${X0},${y + barH / 2}) scale(${pulse}) translate(${-X0},${-(y + barH / 2)})`, dim);
  });
  return s;
};

// ---------- multitud: dos grupos de personas proporcionales a la población ----------
// p: {a, b, valores: [va, vb], titulo, año, unidad: "MILLONES", divisor: 1e6, dec: 1}
// Marca "cuenta": cuándo arrancan los contadores (por defecto 0,8 s).
S.multitud = (lt, d, p) => {
  const [va, vb] = p.valores, vmax = Math.max(va, vb), div = p.divisor || 1e6;
  let s = bgGrad("gm", "#2B2D42", "#4A4E69") + ground("#22223B", 1250);
  s += g(txt(540, 260, up(p.titulo || ""), 80, "#fff", { stroke: OUT, sw: 12 }), "", prog(lt, 0, .3));
  if (p.año) s += g(txt(540, 400, p.año, 130, "#FFCC00", { stroke: OUT, sw: 12 }), `translate(540,360) scale(${eob(prog(lt, .2, .6))}) translate(-540,-360)`);
  const c0 = M("cuenta", .8);
  [[p.a, va, 270], [p.b, vb, 810]].forEach(([code, v, cx]) => {
    const total = Math.max(1, Math.round(36 * v / vmax)), col = colorPais(code), P = PAISES[code] || {};
    const shown = Math.floor(total * eio(prog(lt, c0, c0 + 2.2)));
    for (let i = 0; i < shown; i++) {
      const r = Math.floor(i / 6), c = i % 6, x = cx - 200 + c * 80 + (r % 2) * 20, y = 1120 - r * 70;
      const pop = eob(prog(lt, c0 + i * 2.2 / total, c0 + i * 2.2 / total + .25));
      s += g(`<path d="M-30 30 Q-30 -5 0 -5 Q30 -5 30 30 Z" fill="${col}" stroke="${OUT}" stroke-width="4"/><circle cx="0" cy="-22" r="20" fill="${P.piel || "#E8B48A"}" stroke="${OUT}" stroke-width="4"/><path d="M-20 -26 Q0 -50 20 -26 Q0 -36 -20 -26 Z" fill="${P.pelo || "#2A1B12"}"/>`, `translate(${x},${y}) scale(${pop})`);
    }
    s += flag(code, cx - 45, 1180, 90, 60);
    s += txt(cx, 1360, num(v / div * prog(lt, c0, c0 + 2.2), p.dec ?? 1), 64, "#fff", { stroke: OUT, sw: 10 });
    s += txt(cx, 1410, up(p.unidad || "MILLONES"), 34, "#C9CED6", { font: "Fira Sans", weight: 600 });
    s += txt(cx, 640, up(nombrePais(code)), 56, col, { stroke: OUT, sw: 10, op: prog(lt, .3, .6) });
  });
  return s;
};

// ---------- podio: ranking 1-2-3 con personajes ----------
// p: {titulo, items: [ISO3 1.º, ISO3 2.º, ISO3 3.º], textos?: ["...", "...", "..."], fondo}
S.podio = (lt, d, p) => {
  let s = bgGrad("gpo", p.fondo || "#3A0CA3", "#7209B7") + ground("#240046", 1290);
  s += g(txt(540, 280, up(p.titulo || ""), 84, "#fff", { stroke: OUT, sw: 12 }), "", prog(lt, 0, .3));
  if (p.subtitulo) s += g(txt(540, 350, up(p.subtitulo), 40, "#E0C3FC", { font: "Fira Sans", weight: 600 }), "", prog(lt, .2, .5));
  if (p.pregunta) {
    const tq = M("pregunta", d - 3), kq = eob(prog(lt, tq, tq + .4));
    s += g(`<rect x="140" y="400" width="800" height="110" rx="30" fill="${OUT}"/>` + txt(540, 478, p.pregunta, 62, "#FFD60A"),
      `translate(540,455) scale(${kq}) translate(-540,-455)`, prog(lt, tq, tq + .1));
  }
  const pos = [[540, 380, 0], [230, 270, 1], [850, 190, 2]], cols = ["#FFD60A", "#CED4DA", "#CD7F32"];
  [2, 1, 0].forEach((rank, j) => {
    const [x, h] = pos[rank], code = p.items[rank]; if (!code) return;
    const k = eob(prog(lt, .4 + j * .5, 1 + j * .5)), hh = h * k;
    s += `<rect x="${x - 140}" y="${1290 - hh}" width="280" height="${hh}" fill="${cols[rank]}" stroke="${OUT}" stroke-width="7"/>`;
    s += g(txt(x, 1290 - hh + 110, rank + 1, 100, "#fff", { stroke: OUT, sw: 10 }), "", k);
    if (k > .6) {
      s += person(x, 1290 - hh, 0.6, { pais: code, mood: rank === 0 ? "happy" : "wow", bounce: rank === 0 ? Math.abs(Math.sin(lt * 6)) * 20 : 0, armL: rank === 0 ? 220 : 160, armR: rank === 0 ? -40 : 20 });
      s += txt(x, 1360, up(nombrePais(code)), 46, "#fff", { stroke: OUT, sw: 8 });
      if (p.textos) s += txt(x, 1420, p.textos[rank], 40, cols[rank], { stroke: OUT, sw: 8 });
    }
  });
  return s;
};

// ---------- calendario: el tiempo pasa de un año a otro ----------
// p: {desde, hasta, texto, pais?}
S.calendario = (lt, d, p) => {
  let s = bgGrad("gca", "#06D6A0", "#118AB2") + ground("#073B4C", 1290);
  const yr = Math.round(lerp(p.desde, p.hasta, eio(prog(lt, .3, Math.max(1, d - .8)))));
  const flip = (lt * 6) % 1;
  s += `<rect x="290" y="420" width="500" height="520" rx="40" fill="#fff" stroke="${OUT}" stroke-width="8"/><rect x="290" y="420" width="500" height="130" rx="40" fill="#E63946" stroke="${OUT}" stroke-width="8"/>`;
  for (const x of [380, 700]) s += `<rect x="${x - 14}" y="380" width="28" height="90" rx="14" fill="${OUT}"/>`;
  s += txt(540, 800, yr, 200, "#1b1b2f");
  if (yr !== p.hasta) s += `<path d="M300 ${560 + flip * 300} L780 ${560 + flip * 300}" stroke="#ddd" stroke-width="6" opacity="${1 - flip}"/>`;
  if (p.texto) s += g(txt(540, 270, up(p.texto), 70, "#fff", { stroke: OUT, sw: 12 }), "", prog(lt, .2, .6));
  if (p.pais) s += person(540, 1290, 0.55, { pais: p.pais, mood: "wow", armL: 200, armR: -20 });
  return s;
};
