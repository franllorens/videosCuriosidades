// Escenas propias de "Esperanza de vida"

// Carriles de la vida: cada personaje camina tantos años como su esperanza de vida, sobre una regla de 0 a 90.
// p: {año, titulo, items: [{pais, valor, texto}], resaltar, pregunta}. Caminan desde el inicio de la escena;
// la pregunta (opcional) aparece en M("pregunta").
S.camino = (lt, d, p) => {
  let s = bgGrad("gcm", p.fondo1 || "#FFF1E6", p.fondo2 || "#FDE2E4");
  s += g(txt(540, 250, p.año, 150, "#fff", { stroke: OUT, sw: 16 }), `translate(540,200) scale(${eob(prog(lt, 0, .4))}) translate(-540,-200)`);
  s += g(txt(540, 320, (p.titulo || "").toUpperCase(), 44, "#6D4C41", { font: "Fira Sans", weight: 700 }), "", prog(lt, .2, .5));
  const X0 = 110, X1 = 980, YMAX = 90, xa = v => X0 + (X1 - X0) * v / YMAX;
  const n = p.items.length, top = 540, RH = Math.min(230, 760 / n);
  // regla
  const ry = top + n * RH + 10;
  s += `<line x1="${X0}" y1="${ry}" x2="${X1}" y2="${ry}" stroke="${OUT}" stroke-width="6"/>`;
  for (let v = 0; v <= YMAX; v += 10) s += `<line x1="${xa(v)}" y1="${ry}" x2="${xa(v)}" y2="${ry + (v % 20 ? 14 : 24)}" stroke="${OUT}" stroke-width="5"/>` +
    (v % 20 ? "" : txt(xa(v), ry + 62, v, 34, OUT, { font: "Fira Sans", weight: 700 }));
  s += txt(X1, ry + 62, "AÑOS", 30, "#6D4C41", { anchor: "end", font: "Fira Sans", weight: 700 });
  const k = eio(prog(lt, .6, 3.4));
  p.items.forEach((it, i) => {
    const y = top + i * RH + RH - 18, hl = it.pais === p.resaltar, col = colorPais(it.pais);
    const x = xa(it.valor * k), walking = k < 1;
    s += `<line x1="${X0}" y1="${y}" x2="${X1}" y2="${y}" stroke="#D6CCC2" stroke-width="4" stroke-dasharray="14 12"/>`;
    s += `<line x1="${X0}" y1="${y}" x2="${x}" y2="${y}" stroke="${col}" stroke-width="${hl ? 14 : 9}" stroke-linecap="round"/>`;
    s += flag(it.pais, X0 - 2, y - RH + 36, 54, 36) + txt(X0 + 62, y - RH + 70, nombrePais(it.pais).toUpperCase(), 40, hl ? col : "#5C4D44", { anchor: "start", stroke: hl ? OUT : "none", sw: hl ? 4 : 0 });
    const step = walking ? Math.sin(lt * 14 + i) * 18 : 0;
    s += person(x, y - 4, .3, { pais: it.pais, mood: walking ? "happy" : (hl ? "wow" : "happy"), armL: 160 + step, armR: 20 - step, bounce: walking ? Math.abs(Math.sin(lt * 14 + i)) * 6 : 0 });
    const right = x + 50 < X1 - 170;
    if (k >= 1) s += g(txt(right ? x + 50 : x - 50, y - 30, it.texto, hl ? 64 : 52, hl ? col : "#3D3D3D", { anchor: right ? "start" : "end", stroke: "#fff", sw: 8 }),
      "", prog(lt, 3.4, 3.7));
  });
  if (p.pregunta) {
    const tq = M("pregunta", d - 3), kq = eob(prog(lt, tq, tq + .4));
    s += g(`<rect x="110" y="370" width="860" height="110" rx="30" fill="${OUT}"/>` + txt(540, 448, p.pregunta, 58, "#FFD60A"),
      `translate(540,425) scale(${kq}) translate(-540,-425)`, prog(lt, tq, tq + .1));
  }
  return s;
};

// Cien niños: en el primer momento una parte se apaga (los que no llegaban a cumplir cinco años);
// en la marca "hoy" vuelven casi todos. p: {antes: {año, valor, texto}, despues: {año, valor, texto}, pais, etiqueta}.
S.cien = (lt, d, p) => {
  let s = bgGrad("gci", "#E9F5DB", "#F8F9FA");
  const th = M("hoy", d - 3), now = lt >= th;
  const cur = now ? p.despues : p.antes;
  const kOff = now ? 1 - eio(prog(lt, th, th + 1)) : eio(prog(lt, 1.2, 2.6));
  const off = (now ? p.antes.valor * kOff : p.antes.valor * kOff);
  const offFinal = now ? Math.max(Math.round(p.antes.valor * kOff), Math.floor(p.despues.valor)) : Math.round(off);
  s += g(txt(540, 250, cur.año, 140, "#fff", { stroke: OUT, sw: 16 }), `translate(540,200) scale(${eob(prog(lt, now ? th : 0, (now ? th : 0) + .4))}) translate(-540,-200)`);
  s += txt(540, 320, (p.etiqueta || "").toUpperCase(), 40, "#386641", { font: "Fira Sans", weight: 700 });
  const col = colorPais(p.pais);
  for (let i = 0; i < 100; i++) {
    const r = Math.floor(i / 10), c = i % 10, x = 135 + c * 90, y = 430 + r * 82;
    const isOff = i >= 100 - offFinal, a = prog(lt, i * .008, .3 + i * .008);
    const bob = Math.sin(lt * 4 + i) * 3;
    const face = isOff
      ? `<circle cx="0" cy="0" r="26" fill="#DEE2E6" stroke="#ADB5BD" stroke-width="4"/>`
      : `<circle cx="0" cy="0" r="26" fill="#F4C095" stroke="${OUT}" stroke-width="4"/><path d="M-26 -4 Q0 -40 26 -4 Q14 -18 0 -16 Q-14 -18 -26 -4" fill="#3B2A20"/>` +
        `<circle cx="-9" cy="2" r="3.5" fill="${OUT}"/><circle cx="9" cy="2" r="3.5" fill="${OUT}"/><path d="M-9 11 Q0 18 9 11" stroke="${OUT}" stroke-width="3.5" fill="none" stroke-linecap="round"/>` +
        `<rect x="-20" y="28" width="40" height="18" rx="8" fill="${col}" stroke="${OUT}" stroke-width="3"/>`;
    s += g(face, `translate(${x},${y + (isOff ? 0 : bob)}) scale(${eob(a)})`, a);
  }
  const kt = prog(lt, now ? th + .3 : 1.4, (now ? th : 1.4) + .6);
  s += g(txt(540, 1330, cur.texto, 74, now ? "#2D6A4F" : "#9D0208", { stroke: "#fff", sw: 10 }), "", kt);
  return s;
};
