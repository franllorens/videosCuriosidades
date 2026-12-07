// Escenas propias de "Población 2100"

const casaOrden = n => [...Array(n).keys()].sort((a, b) => ((a * 7919) % 31) - ((b * 7919) % 31));  // qué casas se vacían primero (salteadas)

// Pueblo: casas con la luz prendida en proporción a los habitantes. Pasa por varios años (puntos) y, cuando baja,
// las casas se apagan. p: {pais, titulo, puntos: [{año, valor}], proyeccion (año desde el que es proyección), pregunta}.
// Marcas: "p1", "p2"… pasan al punto 1, 2…; "pregunta" muestra el cartel.
S.pueblo = (lt, d, p) => {
  const P = p.puntos, vmax = Math.max(...P.map(q => q.valor));
  let v = P[0].valor, yr = P[0].año;
  for (let i = 1; i < P.length; i++) {
    // cada paso dura 1,6 s, o menos si la marca siguiente llega antes (así no salta)
    const ti = M("p" + i, i * 3), tn = i + 1 < P.length ? M("p" + (i + 1), (i + 1) * 3) : 1e9;
    const k = eio(prog(lt, ti, ti + Math.max(.4, Math.min(1.6, tn - ti - .05))));
    if (k > 0) { v = lerp(P[i - 1].valor, P[i].valor, k); yr = lerp(P[i - 1].año, P[i].año, k); }
  }
  const late = p.proyeccion && yr >= p.proyeccion;
  let s = bgGrad("gpu", late ? "#5B6C8F" : "#8ECAE6", late ? "#C9B79C" : "#E9F5FB");
  s += `<path d="M0 700 Q270 600 540 680 T1080 660 L1080 1920 L0 1920 Z" fill="#95C47A"/><path d="M0 900 Q300 830 600 890 T1080 870 L1080 1920 L0 1920 Z" fill="#7FB069"/>`;
  s += `<rect y="1265" width="1080" height="70" fill="#B0A18A"/><rect y="1296" width="1080" height="6" fill="#E7DCC8"/>`;
  s += g(txt(540, 250, Math.round(yr), 160, "#fff", { stroke: OUT, sw: 16 }), `translate(540,200) scale(${eob(prog(lt, 0, .4))}) translate(-540,-200)`);
  s += g(txt(540, 350, `${num(v / 1e6, 1)} MILLONES DE HABITANTES`, 54, OUT, { stroke: "#fff", sw: 8 }), "", prog(lt, .2, .5));
  if (late) s += g(`<rect x="370" y="380" width="340" height="56" rx="28" fill="${OUT}"/>` + txt(540, 420, "PROYECCIÓN ONU", 34, "#FFD60A", { font: "Fira Sans", weight: 800 }), "", prog(yr, p.proyeccion, p.proyeccion + 6));
  // casas: 3 filas (las de atrás más chicas)
  const N = 21, lit = Math.round(N * v / vmax), orden = casaOrden(N), apagada = new Set(orden.slice(lit));
  const ROWS = [[6, 800, .95], [7, 1010, 1.1], [8, 1240, 1.25]];
  let idx = 0;
  ROWS.forEach(([n, y, sc], r) => {
    for (let i = 0; i < n; i++, idx++) {
      const x = 540 + (i - (n - 1) / 2) * (1000 / n) + (r % 2 ? 22 : -22), off = apagada.has(idx);
      const a = eob(prog(lt, .1 + idx * .02, .5 + idx * .02));
      const wall = off ? "#A7A9AC" : ["#F4A261", "#E9C46A", "#E76F51", "#F6BD60", "#84A59D"][idx % 5], roof = off ? "#6C757D" : ["#9D0208", "#6A4C93", "#264653"][idx % 3];
      const win = off ? "#495057" : "#FFE066";
      const house = `<rect x="-44" y="-70" width="88" height="70" fill="${wall}" stroke="${OUT}" stroke-width="5"/>` +
        `<path d="M-56 -68 L0 -118 L56 -68 Z" fill="${roof}" stroke="${OUT}" stroke-width="5" stroke-linejoin="round"/>` +
        `<rect x="-32" y="-56" width="22" height="22" fill="${win}" stroke="${OUT}" stroke-width="4"/><rect x="10" y="-56" width="22" height="22" fill="${win}" stroke="${OUT}" stroke-width="4"/>` +
        `<rect x="-11" y="-30" width="22" height="30" fill="${off ? "#5C5F63" : "#7F5539"}" stroke="${OUT}" stroke-width="4"/>` +
        (off ? "" : `<circle cx="-21" cy="-45" r="16" fill="#FFE066" opacity=".25"/><circle cx="21" cy="-45" r="16" fill="#FFE066" opacity=".25"/>`);
      s += g(house, `translate(${x},${y}) scale(${sc * a})`, off ? .8 : 1);
    }
  });
  // gente en la calle, en proporción
  const np = Math.max(1, Math.round(6 * v / vmax));
  for (let i = 0; i < np; i++) {
    const x = 120 + ((i * 173 + lt * (i % 2 ? 40 : -40)) % 840 + 840) % 840;
    s += person(x, 1300, .2, { pais: p.pais, mood: "happy", bounce: Math.abs(Math.sin(lt * 7 + i)) * 5, armL: 160 + Math.sin(lt * 7 + i) * 15, armR: 20 - Math.sin(lt * 7 + i) * 15 });
  }
  s += flag(p.pais, 50, 1340, 84, 56) + txt(150, 1388, nombrePais(p.pais).toUpperCase(), 48, "#fff", { anchor: "start", stroke: OUT, sw: 8 });
  if (p.pregunta) {
    const tq = M("pregunta", d - 3), kq = eob(prog(lt, tq, tq + .4));
    s += g(`<rect x="90" y="470" width="900" height="120" rx="30" fill="${OUT}"/>` + txt(540, 552, p.pregunta, 58, "#FFD60A"),
      `translate(540,530) scale(${kq}) translate(-540,-530)`, prog(lt, tq, tq + .1));
  }
  return s;
};

// Cumbres: una línea del tiempo que avanza y, en el año en que cada país llega a su máximo de habitantes,
// aparece su bandera (apiladas si caen cerca). p: {items: [{pais, año}], desde, hasta, titulo, subtitulo, destacar: [ISO3…]}.
// La línea arranca al empezar y llega a "hasta" en la marca "fin"; los destacados muestran su nombre y año.
S.cumbres = (lt, d, p) => {
  let s = bgGrad("gcu", "#1D3557", "#457B9D");
  s += `<path d="M0 1240 L140 1010 L260 1120 L420 900 L560 1080 L700 940 L860 1110 L1080 960 L1080 1240 Z" fill="#2B4C6F" opacity=".7"/>`;
  const tf = M("fin", d - 1.2), yr = lerp(p.desde, p.hasta, eio(prog(lt, .6, tf)));
  s += g(txt(540, 240, (p.titulo || "").toUpperCase(), 64, "#fff", { stroke: OUT, sw: 10 }), "", prog(lt, 0, .3));
  s += g(txt(540, 305, (p.subtitulo || "").toUpperCase(), 36, "#A8DADC", { font: "Fira Sans", weight: 700 }), "", prog(lt, .2, .5));
  const X0 = 110, X1 = 970, AY = 1230, px = y => X0 + (y - p.desde) / (p.hasta - p.desde) * (X1 - X0);
  s += `<line x1="${X0}" x2="${X1}" y1="${AY}" y2="${AY}" stroke="#fff" stroke-width="6"/>`;
  for (let y = Math.ceil(p.desde / 10) * 10; y <= p.hasta; y += 10)
    s += `<line x1="${px(y)}" x2="${px(y)}" y1="${AY}" y2="${AY + (y % 20 ? 12 : 22)}" stroke="#fff" stroke-width="5"/>` + (y % 20 ? "" : txt(px(y), AY + 62, y, 32, "#fff", { font: "Fira Sans", weight: 700 }));
  // cursor
  s += `<line x1="${px(yr)}" x2="${px(yr)}" y1="640" y2="${AY}" stroke="#FFD60A" stroke-width="4" stroke-dasharray="10 10"/>`;
  s += txt(540, 460, Math.floor(yr), 130, "#FFD60A", { stroke: OUT, sw: 10 });
  // banderas apiladas (beeswarm simple)
  const FW = 92, FH = 61, placed = [];
  const items = [...p.items].sort((a, b) => a.año - b.año);
  let ultimo = null;
  items.forEach(it => {
    const x = px(it.año);
    let lvl = 0;
    while (placed.some(q => q.lvl === lvl && Math.abs(q.x - x) < FW + 4)) lvl++;
    placed.push({ x, lvl });
    if (yr < it.año) return;
    const a = eob(prog(yr, it.año, it.año + 3)), y = AY - 20 - FH - lvl * (FH + 10), hl = (p.destacar || []).includes(it.pais);
    s += g(flag(it.pais, -FW / 2, -FH / 2, FW, FH) + (hl ? `<rect x="${-FW / 2 - 7}" y="${-FH / 2 - 7}" width="${FW + 14}" height="${FH + 14}" rx="8" fill="none" stroke="#FFD60A" stroke-width="6"/>` : ""),
      `translate(${x},${y + FH / 2}) scale(${a})`);
    if (hl) ultimo = it;
  });
  if (ultimo) {
    const k = eob(prog(yr, ultimo.año, ultimo.año + 2));
    s += g(`<rect x="190" y="520" width="700" height="96" rx="26" fill="${OUT}" stroke="#FFD60A" stroke-width="5"/>` +
      txt(540, 588, `${nombrePais(ultimo.pais).toUpperCase()}: ${ultimo.año}`, 58, "#fff"), `translate(540,568) scale(${k}) translate(-540,-568)`);
  }
  return s;
};

// Hijos por mujer en 20 países: una grilla de fichas ordenada de mayor a menor; en la marca "menos" se encienden
// las de menos de `umbral` y aparece el conteo. p: {items: [{pais, valor}], umbral, titulo, subtitulo, conteo, resaltar}.
// En la marca "resaltar" se marca un país.
const CORTO = { DOM: "R. DOMINICANA" };
S.hijos20 = (lt, d, p) => {
  let s = bgGrad("ghv", "#FFF8E7", "#FDE2C8");
  s += g(txt(540, 240, (p.titulo || "").toUpperCase(), 70, "#fff", { stroke: OUT, sw: 12 }), "", prog(lt, 0, .3));
  s += g(txt(540, 305, (p.subtitulo || "").toUpperCase(), 36, "#7F5539", { font: "Fira Sans", weight: 700 }), "", prog(lt, .2, .5));
  const tm = M("menos", 2.5), km = prog(lt, tm, tm + .5), tr = M("resaltar", d - 1.5);
  const items = [...p.items].sort((a, b) => b.valor - a.valor);
  items.forEach((it, i) => {
    const c = i % 4, r = Math.floor(i / 4), x0 = 45 + c * 252, y0 = 380 + r * 168, W = 236, H = 150;
    const a = eob(prog(lt, .2 + i * .04, .6 + i * .04)), bajo = it.valor < p.umbral;
    const fill = bajo ? `rgb(${lerp(255, 247, km)},${lerp(255, 127, km)},${lerp(255, 0, km)})` : "#fff";
    const op = bajo ? 1 : 1 - .45 * km;
    const hl = it.pais === p.resaltar && lt >= tr;
    let t = `<rect x="0" y="0" width="${W}" height="${H}" rx="22" fill="${fill}" stroke="${hl ? "#9D0208" : OUT}" stroke-width="${hl ? 10 : 5}"/>` +
      flag(it.pais, 16, 18, 78, 52) + txt(W - 16, 66, num(it.valor, 2), 56, bajo && km > .5 ? "#fff" : OUT, { anchor: "end", stroke: bajo && km > .5 ? OUT : "none", sw: bajo && km > .5 ? 6 : 0 }) +
      txt(W / 2, 124, CORTO[it.pais] || nombrePais(it.pais).toUpperCase(), 28, OUT, { font: "Fira Sans", weight: 800 });
    const pop = hl ? 1 + .08 * Math.sin(prog(lt, tr, tr + .5) * Math.PI) : 1;
    s += g(t, `translate(${x0 + W / 2},${y0 + H / 2}) scale(${a * pop}) translate(${-W / 2},${-H / 2})`, op);
  });
  s += g(`<rect x="160" y="1250" width="760" height="110" rx="30" fill="#F77F00" stroke="${OUT}" stroke-width="6"/>` +
    txt(540, 1328, p.conteo || "", 62, "#fff", { stroke: OUT, sw: 7 }), `translate(540,1305) scale(${eob(km)}) translate(-540,-1305)`, km > 0 ? 1 : 0);
  return s;
};
