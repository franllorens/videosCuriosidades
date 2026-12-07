// Motor de dibujo de los videos animados. Lo usan todas las escenas (motor/escenas.js y videos/<slug>/escenas.js).
const OUT = "#1b1b2f";               // outline color
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, k) => a + (b - a) * k;
const prog = (t, a, b) => clamp((t - a) / (b - a));
const eio = k => k < .5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
const eob = k => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(k - 1, 3) + c1 * Math.pow(k - 1, 2); };
// fmt: valor redondeado a centenas si es grande (13.700), entero si es chico
const fmt = v => Math.abs(v) >= 1000 ? (Math.round(v / 100) * 100).toLocaleString("es-ES", { useGrouping: "always" }) : String(Math.round(v));

// ---------- primitives ----------
function txt(x, y, s, size, fill, o = {}) {
  const font = o.font || "Anton", anchor = o.anchor || "middle";
  const stroke = o.stroke ? `stroke="${o.stroke}" stroke-width="${o.sw || 10}" paint-order="stroke" stroke-linejoin="round"` : "";
  return `<text x="${x}" y="${y}" font-family="${font}" font-weight="${o.weight || 400}" font-size="${size}" fill="${fill}" text-anchor="${anchor}" ${stroke} opacity="${o.op ?? 1}" ${o.extra || ""}>${s}</text>`;
}
const g = (inner, tr = "", op = 1) => `<g transform="${tr}" opacity="${op}">${inner}</g>`;

// Bandera de cualquier país de motor/paises.json: franjas + extras en una caja de 100x66.
function flag(code, x, y, w = 48, h = 32) {
  const P = PAISES[code]; if (!P) return "";
  const b = P.bandera, n = b.franjas.length, pes = b.pesos || b.franjas.map(() => 1), tot = pes.reduce((a, c) => a + c, 0);
  let s = "", acc = 0;
  b.franjas.forEach((c, i) => {
    const f0 = acc / tot, f1 = (acc + pes[i]) / tot; acc += pes[i];
    s += b.o === "v" ? `<rect x="${f0 * 100}" y="0" width="${(f1 - f0) * 100 + .3}" height="66" fill="${c}"/>`
                     : `<rect x="0" y="${f0 * 66}" width="100" height="${(f1 - f0) * 66 + .3}" fill="${c}"/>`;
  });
  for (const e of b.extras || []) {
    if (e.t === "rect") s += `<rect x="${e.x}" y="${e.y}" width="${e.w}" height="${e.h}" fill="${e.c}"/>`;
    else if (e.t === "circ") s += `<circle cx="${e.x}" cy="${e.y}" r="${e.r}" fill="${e.c}"/>`;
    else if (e.t === "star") s += star(e.x, e.y, e.r, e.c);
    else if (e.t === "path") {
      if (e.c.startsWith("stroke:")) { const [, col, sw] = e.c.split(":"); s += `<path d="${e.d}" stroke="${col}" stroke-width="${sw}" fill="none"/>`; }
      else s += `<path d="${e.d}" fill="${e.c}"/>`;
    }
  }
  const id = "fc" + code + Math.round(x) + Math.round(y);
  return `<g transform="translate(${x},${y})"><defs><clipPath id="${id}"><rect width="${w}" height="${h}" rx="5"/></clipPath></defs>
    <g clip-path="url(#${id})"><g transform="scale(${w / 100},${h / 66})">${s}</g></g>
    <rect width="${w}" height="${h}" rx="5" fill="none" stroke="${OUT}" stroke-width="4"/></g>`;
}

// Personaje: origen en los pies. o: {pais (ISO3), mood: happy|sad|wow|angry, bounce, armL, armR (grados), glasses,
// camisa/piel/pelo/peinado para pisar los del país}
function person(x, y, sc, o) {
  const code = o.pais || ({ ve: "VEN", es: "ESP" })[o.kind] || "ARG", P = PAISES[code] || {};
  const ve = (o.peinado || P.peinado) === "rulos";
  const shirt = o.camisa || P.camisa || "#E63946", skin = o.piel || P.piel || "#E8B48A", hair = o.pelo || P.pelo || "#2A1B12";
  const pants = "#2D3047";
  const by = -(o.bounce || 0);
  const aL = (o.armL ?? 200) * Math.PI / 180, aR = (o.armR ?? -20) * Math.PI / 180;
  const arm = (sx, a) => { const ex = sx + Math.cos(a) * 120, ey = -235 + by + Math.sin(a) * 120;
    return `<line x1="${sx}" y1="${-235 + by}" x2="${ex}" y2="${ey}" stroke="${OUT}" stroke-width="40" stroke-linecap="round"/>
            <line x1="${sx}" y1="${-235 + by}" x2="${ex}" y2="${ey}" stroke="${shirt}" stroke-width="26" stroke-linecap="round"/>
            <circle cx="${ex}" cy="${ey}" r="20" fill="${skin}" stroke="${OUT}" stroke-width="6"/>`; };
  const mood = o.mood || "happy";
  let face = "";
  const ey = -352 + by;
  if (mood === "sad") {
    face += `<ellipse cx="-32" cy="${ey + 6}" rx="9" ry="12" fill="${OUT}"/><ellipse cx="32" cy="${ey + 6}" rx="9" ry="12" fill="${OUT}"/>
             <path d="M-55 ${ey - 30} L-15 ${ey - 18} M55 ${ey - 30} L15 ${ey - 18}" stroke="${OUT}" stroke-width="7" stroke-linecap="round"/>
             <path d="M-30 ${ey + 62} Q0 ${ey + 38} 30 ${ey + 62}" stroke="${OUT}" stroke-width="8" fill="none" stroke-linecap="round"/>
             <path d="M42 ${ey + 22} q8 22 0 30 q-8 -8 0 -30" fill="#5BC0EB"/>`;
  } else if (mood === "angry") {
    face += `<ellipse cx="-32" cy="${ey + 4}" rx="9" ry="11" fill="${OUT}"/><ellipse cx="32" cy="${ey + 4}" rx="9" ry="11" fill="${OUT}"/>
             <path d="M-55 ${ey - 34} L-14 ${ey - 16} M55 ${ey - 34} L14 ${ey - 16}" stroke="${OUT}" stroke-width="8" stroke-linecap="round"/>
             <path d="M-28 ${ey + 52} L28 ${ey + 52}" stroke="${OUT}" stroke-width="8" stroke-linecap="round"/>`;
  } else if (mood === "wow") {
    face += `<circle cx="-32" cy="${ey}" r="13" fill="${OUT}"/><circle cx="32" cy="${ey}" r="13" fill="${OUT}"/>
             <path d="M-52 ${ey - 34} Q-32 ${ey - 46} -14 ${ey - 34} M52 ${ey - 34} Q32 ${ey - 46} 14 ${ey - 34}" stroke="${OUT}" stroke-width="7" fill="none" stroke-linecap="round"/>
             <ellipse cx="0" cy="${ey + 52}" rx="20" ry="24" fill="#7A1F2B" stroke="${OUT}" stroke-width="6"/>`;
  } else {
    face += `<path d="M-46 ${ey + 4} Q-32 ${ey - 14} -18 ${ey + 4} M18 ${ey + 4} Q32 ${ey - 14} 46 ${ey + 4}" stroke="${OUT}" stroke-width="8" fill="none" stroke-linecap="round"/>
             <path d="M-40 ${ey + 36} Q0 ${ey + 86} 40 ${ey + 36} Z" fill="#7A1F2B" stroke="${OUT}" stroke-width="6" stroke-linejoin="round"/>
             <path d="M-22 ${ey + 40} L22 ${ey + 40}" stroke="#fff" stroke-width="8"/>`;
  }
  face += `<circle cx="-58" cy="${ey + 30}" r="13" fill="#FF8A8A" opacity=".55"/><circle cx="58" cy="${ey + 30}" r="13" fill="#FF8A8A" opacity=".55"/>`;
  if (o.glasses) face += `<g><rect x="-74" y="${ey - 22}" width="62" height="40" rx="14" fill="${OUT}"/><rect x="12" y="${ey - 22}" width="62" height="40" rx="14" fill="${OUT}"/><line x1="-12" y1="${ey - 8}" x2="12" y2="${ey - 8}" stroke="${OUT}" stroke-width="7"/><rect x="-64" y="${ey - 16}" width="18" height="8" rx="4" fill="#fff" opacity=".6"/></g>`;
  const hairSvg = ve
    ? [-60, -30, 0, 30, 60].map((hx, i) => `<circle cx="${hx}" cy="${-430 + by + (i % 2) * 10}" r="${38}" fill="${hair}"/>`).join("") + `<circle cx="-82" cy="${-395 + by}" r="26" fill="${hair}"/><circle cx="82" cy="${-395 + by}" r="26" fill="${hair}"/>`
    : `<path d="M-96 ${-360 + by} Q-100 ${-462 + by} 0 ${-458 + by} Q100 ${-462 + by} 96 ${-360 + by} Q60 ${-410 + by} -10 ${-405 + by} Q-60 ${-402 + by} -96 ${-360 + by} Z" fill="${hair}"/>`;
  const body = `
    <rect x="-46" y="-115" width="36" height="110" rx="16" fill="${pants}" stroke="${OUT}" stroke-width="6"/>
    <rect x="10" y="-115" width="36" height="110" rx="16" fill="${pants}" stroke="${OUT}" stroke-width="6"/>
    <ellipse cx="-30" cy="-6" rx="34" ry="16" fill="#1b1b2f"/><ellipse cx="30" cy="-6" rx="34" ry="16" fill="#1b1b2f"/>
    <g transform="translate(0,${by})">
      <rect x="-78" y="-270" width="156" height="175" rx="54" fill="${shirt}" stroke="${OUT}" stroke-width="7"/>
      ${flag(code, 12, -235, 44, 30)}
    </g>
    ${arm(-66, aL)}${arm(66, aR)}
    <circle cx="0" cy="${-352 + by}" r="98" fill="${skin}" stroke="${OUT}" stroke-width="7"/>
    ${hairSvg}
    <circle cx="0" cy="${-352 + by}" r="98" fill="none" stroke="${OUT}" stroke-width="7"/>
    ${face}`;
  return g(body, `translate(${x},${y}) scale(${sc})`);
}

function coinStack(x, y, n, sc = 1, dropK = 1) {
  let s = "";
  for (let i = 0; i < n; i++) {
    const appear = clamp(dropK * n - i);       // drop-in sequence
    if (appear <= 0) break;
    const off = (1 - eob(appear)) * -220;
    s += `<g transform="translate(0,${off})" opacity="${Math.min(1, appear * 3)}"><ellipse cx="0" cy="${-i * 16}" rx="62" ry="20" fill="#E0A21B" stroke="${OUT}" stroke-width="5"/><ellipse cx="0" cy="${-i * 16 - 7}" rx="62" ry="20" fill="#FFC83D" stroke="${OUT}" stroke-width="5"/></g>`;
  }
  return g(s, `translate(${x},${y}) scale(${sc})`);
}

function moneyBag(x, y, sc) {
  return g(`<path d="M-70 0 Q-95 -120 -30 -150 L-45 -185 Q0 -200 45 -185 L30 -150 Q95 -120 70 0 Z" fill="#7BC67E" stroke="${OUT}" stroke-width="7" stroke-linejoin="round"/>
            <rect x="-40" y="-162" width="80" height="16" rx="8" fill="#4E8F52" stroke="${OUT}" stroke-width="5"/>
            ${txt(0, -40, "$", 92, "#fff", { stroke: OUT, sw: 8 })}`, `translate(${x},${y}) scale(${sc})`);
}

function pumpJack(x, y, ang, sc = 1, broken = false) {
  const beam = `<g transform="rotate(${ang})">
     <rect x="-230" y="-18" width="400" height="36" rx="12" fill="#F28C28" stroke="${OUT}" stroke-width="7"/>
     <path d="M-230 -18 Q-300 -10 -290 70 L-240 70 Q-245 20 -230 18 Z" fill="#F28C28" stroke="${OUT}" stroke-width="7" stroke-linejoin="round"/>
     <rect x="140" y="-50" width="90" height="100" rx="16" fill="#3C4A5C" stroke="${OUT}" stroke-width="7"/></g>`;
  const headX = -265 * Math.cos(ang * Math.PI / 180), headY = -265 * Math.sin(ang * Math.PI / 180) + 70;
  return g(`
    <rect x="-360" y="150" width="600" height="40" rx="10" fill="#3C4A5C" stroke="${OUT}" stroke-width="7"/>
    <path d="M-80 160 L0 -10 L80 160" fill="none" stroke="#3C4A5C" stroke-width="30" stroke-linejoin="round"/>
    <path d="M-80 160 L0 -10 L80 160" fill="none" stroke="${OUT}" stroke-width="7" stroke-linejoin="round" opacity=".5"/>
    <line x1="${-headX}" y1="${headY}" x2="${-265}" y2="150" stroke="${OUT}" stroke-width="8"/>
    <rect x="-290" y="120" width="50" height="40" fill="#5D6D7E" stroke="${OUT}" stroke-width="6"/>
    <g transform="translate(0,-10)">${beam}</g>
    <circle cx="0" cy="-10" r="16" fill="#FFCC00" stroke="${OUT}" stroke-width="6"/>
    ${broken ? `<path d="M-120 -60 l30 30 m0 -30 l-30 30" stroke="#E63946" stroke-width="10" stroke-linecap="round"/>` : ""}`,
    `translate(${x},${y}) scale(${sc})`);
}

function barrel(x, y, rot, sc = 1) {
  return g(`<rect x="-45" y="-60" width="90" height="120" rx="16" fill="#1F1F1F" stroke="${OUT}" stroke-width="6"/>
            <rect x="-45" y="-30" width="90" height="12" fill="#F28C28"/><rect x="-45" y="18" width="90" height="12" fill="#F28C28"/>
            <ellipse cx="0" cy="-60" rx="45" ry="10" fill="#333" stroke="${OUT}" stroke-width="5"/>`,
    `translate(${x},${y}) rotate(${rot}) scale(${sc})`);
}

function star(cx, cy, r, fill = "#FFCC00", rot = 0) {
  let p = "";
  for (let i = 0; i < 10; i++) {
    const a = (i * 36 - 90 + rot) * Math.PI / 180, rr = i % 2 ? r * 0.45 : r;
    p += `${i ? "L" : "M"}${cx + Math.cos(a) * rr} ${cy + Math.sin(a) * rr}`;
  }
  return `<path d="${p}Z" fill="${fill}"/>`;
}

function bgGrad(id, a, b) {
  return `<defs><linearGradient id="${id}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${a}"/><stop offset="1" stop-color="${b}"/></linearGradient></defs><rect width="1080" height="1920" fill="url(#${id})"/>`;
}
const ground = (c, y = 1250) => `<rect x="0" y="${y}" width="1080" height="${1920 - y}" fill="${c}"/><rect x="0" y="${y}" width="1080" height="10" fill="${OUT}" opacity=".25"/>`;


// ---------- números ----------
const num = (v, dec = 0) => Number(v).toLocaleString("es-ES", { minimumFractionDigits: dec, maximumFractionDigits: dec, useGrouping: "always" });

// ---------- datos (de datos.json) ----------
// SERIE("VEN") o SERIE("VEN", "pib_pc") -> [[año, valor], ...]
function SERIE(code, fuente) {
  const all = DATA.series || {};
  const keys = Object.keys(all).filter(k => !fuente || k === fuente || k === (DATA.alias || {})[fuente]);
  for (const k of keys) if (all[k][code]) return Object.entries(all[k][code]).map(([y, v]) => [+y, v]).sort((a, b) => a[0] - b[0]);
  throw new Error("No hay serie para " + code + " " + (fuente || ""));
}
const valorEn = (ser, yr) => { // interpolado
  const i = ser.findIndex(p => p[0] >= yr); if (i <= 0) return ser[Math.max(0, i)][1];
  const [y0, v0] = ser[i - 1], [y1, v1] = ser[i]; return lerp(v0, v1, (yr - y0) / (y1 - y0));
};
const nombrePais = c => (PAISES[c] || {}).nombre || c;
const colorPais = c => (PAISES[c] || {}).camisa || "#FFCC00";
// Color del país aclarado si es muy oscuro, para usar sobre fondos oscuros (gráficos, barras).
const colorClaro = c => {
  const h = colorPais(c).replace("#", ""), [r, gg, b] = [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16));
  if ((0.2126 * r + 0.7152 * gg + 0.0722 * b) / 255 > 0.3) return colorPais(c);
  const m = v => Math.round(v + (255 - v) * 0.5).toString(16).padStart(2, "0");
  return "#" + m(r) + m(gg) + m(b);
};

// ---------- escenas ----------
// Cada escena: S.tipo = (lt, d, p) => svg. lt = tiempo local (s), d = duración, p = parámetros del guion.
const S = {};
// M(nombre, porDefecto): segundo (tiempo local de la escena) en que se dice la palabra marcada en el guion.
let CUR = { marks: {}, st: 0 };
const M = (name, dflt) => (CUR.marks && CUR.marks[name] != null) ? CUR.marks[name] - CUR.st : dflt;

// ---------- subtítulos ----------
const CAPS = TIM.scenes.flatMap(sc => sc.caps || []);
function caption(t) {
  const c = CAPS.find(c => t >= c.a && t < c.b + 0.08);
  if (!c) return "";
  const k = eob(prog(t, c.a, c.a + .12));
  return g(txt(540, 1500, c.text.toUpperCase(), 76, "#fff", { stroke: "#000", sw: 16 }), `translate(540,1475) scale(${0.85 + 0.15 * k}) translate(-540,-1475)`);
}

// ---------- cuadro completo ----------
const ESC = Object.fromEntries(GUION.escenas.map(e => [e.key, e]));
window.renderFrame = function (t) {
  const sc = TIM.scenes;
  let i = sc.length - 1;
  for (let j = 0; j < sc.length; j++) { const st = j === 0 ? 0 : sc[j].start - 0.15; if (t >= st) i = j; }
  const cur = sc[i], st = i === 0 ? 0 : cur.start - 0.15, en = i === sc.length - 1 ? TIM.total : sc[i + 1].start - 0.15;
  CUR = { marks: cur.marks || {}, st };
  const e = ESC[cur.key], tipo = e.tipo || e.key;
  if (!S[tipo]) throw new Error("Escena desconocida: " + tipo);
  let s = S[tipo](t - st, en - st, e.params || {});
  const since = t - st;   // corte con destello blanco
  if (i > 0 && since < 0.12) s += `<rect width="1080" height="1920" fill="#fff" opacity="${1 - since / 0.12}"/>`;
  s += caption(t);
  if (GUION.fuente_pantalla) s += txt(540, 1880, GUION.fuente_pantalla, 26, "#fff", { font: "Fira Sans", stroke: "#000", sw: 5, op: .8 });
  s += `<rect x="0" y="0" width="${1080 * t / TIM.total}" height="10" fill="#FFCC00"/>`;
  document.getElementById("s").innerHTML = s;
  return true;
};
