// Escenas propias de "Colombia: más habitantes que España"

// Dos casas con una familia cada una: la mamá y tantos hijos como el promedio de hijos por mujer.
// p: {titulo, subtitulo, items: [{pais, valor, texto, marca}], pregunta}. Cada familia aparece en M(item.marca);
// la pregunta (opcional) en M("pregunta").
S.familias = (lt, d, p) => {
  let s = bgGrad("gfm", p.fondo1 || "#FFE5D9", p.fondo2 || "#FFF8F0") + ground("#95D5B2", 1250);
  s += g(txt(540, 250, (p.titulo || "").toString().toUpperCase(), 130, "#fff", { stroke: OUT, sw: 16 }), `translate(540,210) scale(${eob(prog(lt, 0, .4))}) translate(-540,-210)`);
  s += g(txt(540, 325, (p.subtitulo || "").toUpperCase(), 42, "#6D4C41", { font: "Fira Sans", weight: 700 }), "", prog(lt, .2, .5));
  const ground1 = [-50, 25, 100, 175], upstairs = [-170, -95, -20, 55, 130];
  p.items.forEach((it, i) => {
    const cx = 275 + i * 530, col = colorPais(it.pais);
    const t0 = M(it.marca, .6 + i * 2), k = prog(lt, t0, t0 + 1.4);
    // casa
    s += `<rect x="${cx - 225}" y="740" width="450" height="510" fill="#FFF3B0" stroke="${OUT}" stroke-width="7"/>`;
    s += `<path d="M${cx - 260} 750 L${cx} 610 L${cx + 260} 750 Z" fill="${col}" stroke="${OUT}" stroke-width="7" stroke-linejoin="round"/>`;
    s += `<line x1="${cx - 225}" y1="1010" x2="${cx + 225}" y2="1010" stroke="${OUT}" stroke-width="7"/>`;
    s += `<rect x="${cx + 120}" y="780" width="70" height="60" fill="#BDE0FE" stroke="${OUT}" stroke-width="5"/><rect x="${cx - 200}" y="780" width="70" height="60" fill="#BDE0FE" stroke="${OUT}" stroke-width="5"/>`;
    s += flag(it.pais, cx - 36, 660, 72, 48);
    // mamá
    s += person(cx - 160, 1245, .36, { pais: it.pais, mood: "happy", armL: 170, armR: 10 });
    // hijos
    const n = Math.round(it.valor), shown = n * eio(k);
    for (let j = 0; j < n; j++) {
      const a = clamp(shown - j); if (a <= 0) break;
      const [x, y] = j < 4 ? [cx + ground1[j], 1245] : [cx + upstairs[j - 4], 1005];
      const drop = (1 - eob(a)) * -120;
      s += g(person(x, y + drop, .19, { pais: it.pais, mood: "happy", bounce: Math.abs(Math.sin(lt * 5 + j)) * 8, armL: 200, armR: -20 }), "", Math.min(1, a * 2));
    }
    s += g(txt(cx, 575, it.texto, 84, col, { stroke: OUT, sw: 12 }), `translate(${cx},545) scale(${eob(prog(lt, t0, t0 + .4))}) translate(${-cx},-545)`, prog(lt, t0, t0 + .1));
    s += txt(cx, 1330, nombrePais(it.pais).toUpperCase(), 50, "#fff", { stroke: col, sw: 9 });
  });
  if (p.pregunta) {
    const tq = M("pregunta", d - 3), kq = eob(prog(lt, tq, tq + .4));
    s += g(`<rect x="110" y="365" width="860" height="110" rx="30" fill="${OUT}"/>` + txt(540, 443, p.pregunta, 60, "#FFD60A"),
      `translate(540,420) scale(${kq}) translate(-540,-420)`, prog(lt, tq, tq + .1));
  }
  return s;
};
