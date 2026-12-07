// Escenas propias de "Panamá vs Argentina"

// Tabla vieja (papel sepia) con el ranking de un año. Los valores salen del hecho "ranking" de ese año en datos.json.
// p: {año, titulo, items: [ISO3 en el orden del ranking], resaltar: [ISO3, ISO3]}.
// Marcas: el nombre del primer país resaltado en minúscula ("argentina") y "trece" (o p.marca_resaltar) para el segundo.
S.tabla = (lt, d, p) => {
  let s = `<rect width="1080" height="1920" fill="#3B2F25"/>`;
  s += `<rect x="40" y="150" width="1000" height="1210" rx="14" fill="#F1E3C6" stroke="#2B2118" stroke-width="8"/>`;
  for (let i = 0; i < 9; i++) s += `<circle cx="${(i * 233) % 1000 + 60}" cy="${(i * 397) % 1150 + 180}" r="${30 + (i % 4) * 20}" fill="#C8A97E" opacity=".12"/>`;
  const hecho = (DATA.hechos || []).find(h => h.tipo === "ranking" && +h.valores[0] === +p.año);
  const vals = hecho ? hecho.valores.slice(2) : [];
  // sello del año
  const ks = eob(prog(lt, 0, .45));
  s += g(`<rect x="-150" y="-70" width="300" height="140" rx="16" fill="none" stroke="#B23A48" stroke-width="10"/>` +
    txt(0, 48, p.año, 120, "#B23A48"), `translate(800,260) rotate(-8) scale(${ks})`, .9 * prog(lt, 0, .2));
  s += txt(90, 245, (p.titulo || "").toUpperCase(), 52, "#4A3426", { anchor: "start" });
  s += txt(90, 300, "LATINOAMÉRICA", 40, "#7A5C45", { anchor: "start", font: "Fira Sans", weight: 600 });
  const Y0 = 380, RH = 47;
  const [ra, rb] = p.resaltar || [];
  const ta = M(nombrePais(ra || "").toLowerCase().split(" ")[0], 2.5), tb = M(p.marca_resaltar || "trece", 5);
  p.items.forEach((code, i) => {
    const y = Y0 + i * RH, k = prog(lt, .2 + i * .06, .5 + i * .06);
    if (k <= 0) return;
    const hl = code === ra ? prog(lt, ta, ta + .3) : code === rb ? prog(lt, tb, tb + .3) : 0;
    if (hl > 0) s += `<rect x="70" y="${y - 2}" width="${940 * eio(hl)}" height="${RH - 4}" rx="10" fill="${code === rb ? "#FFD166" : "#9BD0F5"}" opacity=".85"/>`;
    const col = hl > 0 ? "#1b1b2f" : "#4A3426";
    let row = txt(130, y + 34, `${i + 1}.`, 32, col, { anchor: "end", font: "Fira Sans", weight: 700 });
    row += flag(code, 150, y + 7, 48, 32);
    row += txt(220, y + 34, nombrePais(code), 32, col, { anchor: "start", font: "Fira Sans", weight: hl > 0 ? 800 : 500 });
    if (vals[i] != null) row += txt(990, y + 34, "US$ " + num(Math.round(vals[i])), 30, col, { anchor: "end", font: "Fira Sans", weight: 500 });
    s += g(row, `translate(${(1 - eio(k)) * -40},0)`, k);
    if (code === rb && hl > 0) {   // círculo hecho a mano alrededor
      const L = 2300, off = L * (1 - eio(prog(lt, tb, tb + .7)));
      s += `<ellipse cx="540" cy="${y + RH / 2 - 2}" rx="500" ry="38" fill="none" stroke="#B23A48" stroke-width="7" stroke-dasharray="${L}" stroke-dashoffset="${off}" transform="rotate(-1.5 540 ${y + RH / 2})"/>`;
    }
  });
  return s;
};

// El canal visto de costado: un barco sube por las esclusas, cruza el lago y baja al otro océano.
// En la marca "año" aparece el año y sube la bandera del país en el cerro.
// p: {año, texto, pais (por defecto PAN), titulo}.
S.canal = (lt, d, p) => {
  const pais = p.pais || "PAN";
  let s = bgGrad("gcn", "#8ECAE6", "#E0F4FF");
  s += `<circle cx="930" cy="640" r="${70 + 5 * Math.sin(lt * 3)}" fill="#FFE066"/>`;
  // cerros de fondo
  s += `<path d="M120 1180 Q300 900 520 880 Q700 860 960 1180 Z" fill="#52B788" stroke="${OUT}" stroke-width="7"/>`;
  s += `<path d="M-40 1180 Q120 1020 300 1060 Q380 1080 420 1180 Z" fill="#40916C" stroke="${OUT}" stroke-width="7"/>`;
  s += `<path d="M700 1180 Q860 1000 1120 1080 L1120 1180 Z" fill="#40916C" stroke="${OUT}" stroke-width="7"/>`;
  // tramos de agua: océano, esclusa, lago, esclusa, océano
  const T = [[-20, 250, 1180], [250, 390, 1120], [390, 690, 1060], [690, 830, 1120], [830, 1100, 1180]];
  s += `<rect x="0" y="1290" width="1080" height="630" fill="#5C4033"/>`;
  for (const [x0, x1, lv] of T) s += `<rect x="${x0}" y="${lv}" width="${x1 - x0}" height="${1300 - lv}" fill="#2E86C1"/>` +
    `<path d="M${x0} ${lv + 10} ${Array.from({ length: Math.ceil((x1 - x0) / 40) }, (_, i) => `q10 ${-6 * Math.sin(lt * 4 + i)} 20 0 t20 0`).join(" ")}" stroke="#AED6F1" stroke-width="4" fill="none"/>`;
  for (const [gx, top] of [[250, 1090], [390, 1030], [690, 1030], [830, 1090]]) s += `<rect x="${gx - 9}" y="${top}" width="18" height="${1300 - top}" fill="#6C757D" stroke="${OUT}" stroke-width="5"/>`;
  s += `<rect x="0" y="1290" width="1080" height="14" fill="${OUT}"/>`;
  s += txt(120, 1260, "PACÍFICO", 40, "#fff", { stroke: OUT, sw: 7 }) + txt(960, 1260, "ATLÁNTICO", 40, "#fff", { stroke: OUT, sw: 7 });
  // barco: cruza toda la escena y sube/baja suave en cada esclusa
  const bx = lerp(-160, 1240, prog(lt, 0, d));
  const lvAt = x => { for (const [x0, x1, lv] of T) if (x >= x0 && x < x1) return lv; return 1180; };
  const by = (lvAt(bx - 50) + lvAt(bx) + lvAt(bx + 50)) / 3;
  const cols = ["#E63946", "#FFCC00", "#2EC27E", "#5BC0EB", "#F77F00"];
  let ship = `<path d="M-120 -10 L120 -10 L95 40 L-105 40 Z" fill="#3C4A5C" stroke="${OUT}" stroke-width="6"/>`;
  for (let i = 0; i < 8; i++) ship += `<rect x="${-100 + (i % 4) * 46}" y="${-50 - Math.floor(i / 4) * 34}" width="44" height="32" fill="${cols[i % 5]}" stroke="${OUT}" stroke-width="4"/>`;
  ship += `<rect x="80" y="-70" width="30" height="60" fill="#fff" stroke="${OUT}" stroke-width="4"/>`;
  s += g(ship, `translate(${bx},${by + 4 * Math.sin(lt * 3)})`);
  // año + bandera
  const ty = M("año", d - 3), ky = eob(prog(lt, ty, ty + .45)), kf = eio(prog(lt, ty, ty + 1.4));
  s += `<line x1="640" y1="890" x2="640" y2="620" stroke="${OUT}" stroke-width="9"/><circle cx="640" cy="612" r="10" fill="#FFCC00" stroke="${OUT}" stroke-width="4"/>`;
  const fy = lerp(830, 630, kf), wv = 4 * Math.sin(lt * 5);
  s += g(flag(pais, 0, 0, 120, 80), `translate(645,${fy}) skewY(${wv})`);
  s += person(520, 900, .4, { pais, mood: kf > .9 ? "wow" : "happy", armL: kf > .5 ? 220 : 160, armR: -30, bounce: kf > .9 ? Math.abs(Math.sin(lt * 6)) * 12 : 0 });
  s += g(txt(540, 260, (p.titulo || "El canal de Panamá").toUpperCase(), 84, "#fff", { stroke: OUT, sw: 13 }), "", prog(lt, 0, .3));
  s += g(txt(540, 450, p.año, 170, "#FFD60A", { stroke: OUT, sw: 16 }), `translate(540,390) scale(${ky}) translate(-540,-390)`, prog(lt, ty, ty + .1));
  s += g(txt(540, 530, (p.texto || "").toUpperCase(), 46, "#1b1b2f", { stroke: "#fff", sw: 8 }), "", prog(lt, ty + .3, ty + .7));
  return s;
};
