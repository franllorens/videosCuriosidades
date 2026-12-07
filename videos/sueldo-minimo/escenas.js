// Escenas propias de "Sueldo mínimo"

// Un personaje con su sueldo del mes: billetes que caen a una pila y un contador en dólares.
// p: {pais, año, valor, titulo, etiqueta, billetes}. Marca "cuenta": arranca el contador y caen los billetes.
S.billetes = (lt, d, p) => {
  let s = bgGrad("gbl", "#D8F3DC", "#F1FAEE") + ground("#B7B7A4", 1250);
  const tc = M("cuenta", 1.2), k = eio(prog(lt, tc, tc + 1.6));
  s += g(txt(540, 260, (p.titulo || "").toUpperCase(), 64, "#1b4332", { stroke: "#fff", sw: 8 }), "", prog(lt, 0, .3));
  s += g(txt(540, 420, p.año, 160, "#fff", { stroke: OUT, sw: 16 }), `translate(540,360) scale(${eob(prog(lt, .1, .5))}) translate(-540,-360)`);
  // billetes: caen uno por uno sobre la mesa
  s += `<rect x="560" y="1110" width="380" height="24" rx="8" fill="#8D6E63" stroke="${OUT}" stroke-width="6"/><rect x="590" y="1134" width="18" height="116" fill="#6D4C41"/><rect x="892" y="1134" width="18" height="116" fill="#6D4C41"/>`;
  const n = p.billetes || 4;
  for (let i = 0; i < n; i++) {
    const a = clamp(k * n - i); if (a <= 0) break;
    const y = 1100 - i * 18 + (1 - eob(a)) * -500, rot = (i % 2 ? 4 : -5) * (1 - a) + (i % 3 - 1) * 3;
    s += g(`<rect x="-120" y="-30" width="240" height="60" rx="6" fill="#74C69D" stroke="${OUT}" stroke-width="5"/>` +
      `<circle cx="0" cy="0" r="20" fill="#B7E4C7" stroke="${OUT}" stroke-width="4"/>` + txt(0, 12, "$", 34, "#1b4332") +
      `<rect x="-105" y="-20" width="28" height="40" rx="4" fill="none" stroke="#2D6A4F" stroke-width="3"/><rect x="77" y="-20" width="28" height="40" rx="4" fill="none" stroke="#2D6A4F" stroke-width="3"/>`,
      `translate(750,${y}) rotate(${rot})`, Math.min(1, a * 3));
  }
  s += person(280, 1250, .85, { pais: p.pais, mood: lt > tc + 1.6 ? "sad" : "wow", armL: 150, armR: 30 });
  // contador
  const v = Math.round(p.valor * k);
  s += g(txt(540, 640, `US$ ${num(v)}`, 170, "#2D6A4F", { stroke: "#fff", sw: 14 }), `translate(540,580) scale(${.85 + .15 * eob(prog(lt, tc, tc + .4))}) translate(-540,-580)`, prog(lt, tc - .2, tc + .1));
  s += g(txt(540, 730, (p.etiqueta || "").toUpperCase(), 50, "#1b4332", { stroke: "#fff", sw: 8 }), "", prog(lt, tc + .2, tc + .6));
  s += txt(280, 1330, nombrePais(p.pais).toUpperCase(), 52, "#fff", { stroke: colorPais(p.pais), sw: 9 });
  return s;
};

// Carrera de barras: los países se reordenan año a año según una serie de datos.json.
// p: {items: [ISO3…], fuente, desde, hasta, titulo, subtitulo, prefijo, resaltar, max}.
// La carrera arranca al empezar la escena y llega a "hasta" en la marca "fin".
S.carrera = (lt, d, p) => {
  let s = `<rect width="1080" height="1920" fill="#14213D"/>`;
  const tf = M("fin", d - 1.5), q = eio(prog(lt, 1.0, tf)), yr = lerp(p.desde, p.hasta, q);
  const at = (ser, y) => {                                   // interpolación lineal entre años
    const a = Math.floor(y), b = Math.ceil(y), va = valorEn(ser, a), vb = valorEn(ser, b);
    return va == null ? vb : vb == null ? va : lerp(va, vb, y - a);
  };
  const rows = p.items.map(c => ({ c, v: at(SERIE(c, p.fuente), yr) || 0 }));
  const vmax = p.max || Math.max(...p.items.map(c => Math.max(...SERIE(c, p.fuente).filter(([y]) => y >= p.desde && y <= p.hasta).map(([, v]) => v)))) * 1.08;
  s += g(txt(540, 250, (p.titulo || "").toUpperCase(), 80, "#fff", { stroke: OUT, sw: 12 }), "", prog(lt, 0, .3));
  s += g(txt(540, 320, (p.subtitulo || "").toUpperCase(), 36, "#9FB3D1", { font: "Fira Sans", weight: 600 }), "", prog(lt, .2, .5));
  s += txt(980, 1240, Math.round(yr), 150, "#ffffff", { anchor: "end", op: .25 });
  const X0 = 270, W = 600, Y0 = 430, RH = 125;
  rows.forEach(r => {
    // puesto continuo: cuántos le ganan (suavizado) -> se reordenan sin saltos
    const pos = rows.reduce((a, o) => o === r ? a : a + 1 / (1 + Math.exp(-(o.v - r.v) / 2)), 0);
    const y = Y0 + pos * RH, w = Math.max(6, W * r.v / vmax), col = colorPais(r.c), hl = r.c === p.resaltar;
    s += flag(r.c, 40, y + 14, 66, 44) + txt(120, y + 52, nombrePais(r.c).toUpperCase(), 34, hl ? "#FFD60A" : "#fff", { anchor: "start", font: "Anton" });
    s += `<rect x="${X0}" y="${y + 70}" width="${w}" height="40" rx="10" fill="${col}" stroke="${hl ? "#FFD60A" : OUT}" stroke-width="${hl ? 6 : 4}"/>`;
    s += txt(X0 + w + 12, y + 102, (p.prefijo || "") + num(r.v), 38, "#fff", { anchor: "start", stroke: OUT, sw: 6 });
  });
  return s;
};
