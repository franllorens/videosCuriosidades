"""Datos verificados para los videos. Toda cifra que aparece en un video tiene que salir de acá.

Fuentes (se bajan solas y quedan en data/cache/):
  pib_pc       PBI por habitante, Maddison Project Database 2023 (vía Our World in Data), US$ internacionales de 2011
  poblacion    Población total, Banco Mundial (SP.POP.TOTL)
  owid:<slug>  cualquier gráfico de Our World in Data (el slug de ourworldindata.org/grapher/<slug>);
               owid:<slug>#col1,col2 elige columnas (la primera con dato gana)
  poblacion_onu  población 1950–2100, ONU World Population Prospects 2024 (vía OWID): estimación hasta 2023,
               proyección variante media desde 2024 (son proyecciones: decirlo en el video)
  wb:<código>  cualquier indicador del Banco Mundial (p. ej. wb:NY.GDP.PCAP.PP.KD, wb:SP.DYN.LE00.IN)
  ilo:<dataset>[:<clasificación>]  cualquier dataset de ILOSTAT (OIT), p. ej. ilo:EAR_INEE_CUR_NB_A:CUR_TYPE_USD
  sueldo_min_usd / sueldo_min_local / sueldo_min_ppa
               sueldo mínimo mensual (OIT, ILOSTAT, valor al 31 de diciembre) en US$, moneda local o PPA

Países: código ISO3 (VEN, ESP, ARG...) o nombre en español/inglés que esté en motor/paises.json.

Comandos (con --video videos/<slug> además se guarda el resultado en videos/<slug>/datos.json):
  python3 motor/datos.py serie   <fuente> <país> [<país>...] [--desde 1950] [--hasta 2022] [--cada 10]
  python3 motor/datos.py cruces  <fuente> <A> <B> [--desde 1950]       años en que uno pasa al otro
  python3 motor/datos.py resumen <fuente> <país> [--desde 1950]        mínimo, máximo, pico y caída desde el pico
  python3 motor/datos.py comparar <fuente> <A> <B> <año> [<año>...]   valores y cuántas veces más (A/B)
  python3 motor/datos.py cambio  <fuente> <país> <año1> <año2>         variación % y multiplicador
  python3 motor/datos.py ranking <fuente> <año> <país> [<país>...]     orden de mayor a menor
  python3 motor/datos.py nota --video V "<hecho>" <valor> [<valor>...] --cita "<fuente verificable>"
        para hechos que no salen de una serie (p. ej. "España entra a la CEE" 1986): solo con fuente citada.
"""
import os, sys, json, csv, io, re, argparse, urllib.request, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "data", "cache")
PAISES = json.load(open(os.path.join(ROOT, "motor", "paises.json")))
ALIAS = {"pib_pc": "owid:gdp-per-capita-maddison-project-database", "poblacion": "wb:SP.POP.TOTL",
         "sueldo_min_usd": "ilo:EAR_INEE_CUR_NB_A:CUR_TYPE_USD", "sueldo_min_local": "ilo:EAR_INEE_CUR_NB_A:CUR_TYPE_LCU",
         "sueldo_min_ppa": "ilo:EAR_INEE_CUR_NB_A:CUR_TYPE_PPP",
         # estimaciones hasta 2023 y proyección (variante media) 2024–2100, en una sola serie
         "poblacion_onu": "owid:population-with-un-projections#population__sex_all__age_all__variant_estimates,"
                          "population__sex_all__age_all__variant_medium__projected"}


def _norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    return "".join(c for c in s if unicodedata.category(c) != "Mn").strip()


def iso(p):
    """Nombre o código -> ISO3."""
    if p.upper() in PAISES:
        return p.upper()
    n = _norm(p)
    for k, v in PAISES.items():
        if n in [_norm(x) for x in [v["nombre"]] + v.get("alias", [])]:
            return k
    sys.exit(f"País desconocido: {p}. Usá el ISO3 o agregalo a motor/paises.json")


def nombre(code):
    return PAISES.get(code, {}).get("nombre", code)


def _get(url, path):
    os.makedirs(CACHE, exist_ok=True)
    if not os.path.exists(path):
        req = urllib.request.Request(url, headers={"User-Agent": "datos-latam/1.0"})
        with urllib.request.urlopen(req, timeout=120) as r:
            open(path, "wb").write(r.read())
    return path


def cargar(fuente):
    """Devuelve ({ISO3: {año: valor}}, info) para una fuente."""
    fuente = ALIAS.get(fuente, fuente)
    kind, _, key = fuente.partition(":")
    if kind == "owid":
        key, _, cols = key.partition("#")       # owid:<slug>#col1,col2: columnas a usar (la primera con dato gana)
        base = f"https://ourworldindata.org/grapher/{key}"
        q = "?v=1&csvType=full&useColumnShortNames=true"
        p = _get(base + ".csv" + q, os.path.join(CACHE, f"owid_{key}.csv"))
        m = json.load(open(_get(base + ".metadata.json" + q, os.path.join(CACHE, f"owid_{key}.meta.json"))))
        rows = list(csv.DictReader(open(p, encoding="utf-8")))
        todas = [c for c in rows[0] if c not in ("entity", "code", "year")]
        usar = cols.split(",") if cols else todas[:1]
        if any(c not in todas for c in usar):
            sys.exit(f"{key}: columnas disponibles: {', '.join(todas)}")
        data, proy = {}, None
        for r in rows:
            for col in usar:
                if r["code"] and r[col] not in ("", None):
                    data.setdefault(r["code"], {})[int(r["year"])] = float(r[col])
                    if "projected" in col:
                        proy = min(proy or 9999, int(r["year"]))
                    break
        c = m["columns"].get(usar[0]) or next(iter(m["columns"].values()))
        info = {"fuente": fuente, "titulo": (c.get("titleLong") or c.get("titleShort")) + (f"; proyección (variante media) desde {proy}" if proy else ""),
                "unidad": " ".join(x for x in (c.get("unit", ""), m["chart"].get("note", "")) if x), "cita": m["chart"].get("citation") or c.get("citationShort", ""),
                "url": base}
        return data, info
    if kind == "wb":
        url = f"https://api.worldbank.org/v2/country/all/indicator/{key}?format=json&per_page=20000"
        raw = json.load(open(_get(url, os.path.join(CACHE, f"wb_{key}.json"))))
        data = {}
        for r in raw[1] or []:
            if r["value"] is not None and r["countryiso3code"]:
                data.setdefault(r["countryiso3code"], {})[int(r["date"])] = float(r["value"])
        name = raw[1][0]["indicator"]["value"] if raw[1] else key
        info = {"fuente": fuente, "titulo": name, "unidad": "", "cita": f"Banco Mundial, World Development Indicators ({key})",
                "url": f"https://data.worldbank.org/indicator/{key}"}
        return data, info
    if kind == "ilo":
        ds, _, clas = key.partition(":")
        url = f"https://rplumber.ilo.org/data/indicator/?id={ds}&format=.csv"
        rows = list(csv.DictReader(open(_get(url, os.path.join(CACHE, f"ilo_{ds}.csv")), encoding="utf-8-sig")))
        if clas:
            rows = [r for r in rows if r.get("classif1") == clas]
        # Algunos países mezclan series de fuentes distintas (p. ej. un año suelto en otra unidad):
        # se usa una sola serie por país, la de la fuente con más años.
        by = {}
        for r in rows:
            if r["obs_value"] not in ("", None):
                by.setdefault(r["ref_area"], {}).setdefault(r["source"], {})[int(r["time"])] = float(r["obs_value"])
        data = {c: max(srcs.values(), key=len) for c, srcs in by.items()}
        info = {"fuente": fuente, "titulo": f"ILOSTAT {ds}" + (f" ({clas})" if clas else ""), "unidad": clas,
                "cita": f"OIT, ILOSTAT ({ds}{', ' + clas if clas else ''})",
                "url": f"https://rshiny.ilo.org/dataexplorer/?lang=es&id={ds}"}
        return data, info
    sys.exit(f"Fuente desconocida: {fuente}")


def _rango(s, desde, hasta):
    return {y: v for y, v in sorted(s.items()) if (desde is None or y >= desde) and (hasta is None or y <= hasta)}


def fmt(v):
    if abs(v) >= 1000:
        return f"{v:,.0f}".replace(",", ".")
    return f"{v:.2f}".rstrip("0").rstrip(".").replace(".", ",")


# ---------- guardar en datos.json ----------
def _datos_path(video):
    return os.path.join(video, "datos.json")


def guardar(video, info=None, serie=None, hecho=None):
    if not video:
        return
    p = _datos_path(video)
    d = json.load(open(p)) if os.path.exists(p) else {"fuentes": {}, "series": {}, "hechos": []}
    if info:
        d["fuentes"][info["fuente"]] = {k: info[k] for k in ("titulo", "unidad", "cita", "url")}
    if serie:
        fuente, code, vals = serie
        prev = d["series"].setdefault(fuente, {}).setdefault(code, {})   # se combinan años, nunca se pisan
        prev.update({str(y): round(v, 3) for y, v in vals.items()})
        d["series"][fuente][code] = dict(sorted(prev.items()))
    if hecho and hecho not in d["hechos"]:
        d["hechos"].append(hecho)
    os.makedirs(video, exist_ok=True)
    json.dump(d, open(p, "w"), ensure_ascii=False, indent=1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd")
    ap.add_argument("args", nargs="*")
    ap.add_argument("--desde", type=int)
    ap.add_argument("--hasta", type=int)
    ap.add_argument("--cada", type=int, default=0)
    ap.add_argument("--video")
    ap.add_argument("--cita")
    a = ap.parse_args()
    V = a.video

    if a.cmd == "nota":
        if not a.cita:
            sys.exit("Una nota necesita --cita con una fuente verificable.")
        texto, valores = a.args[0], [float(x) for x in a.args[1:]]
        guardar(V, hecho={"tipo": "nota", "texto": texto, "valores": valores, "cita": a.cita})
        print("nota guardada:", texto, valores); return

    fuente = a.args[0]
    data, info = cargar(fuente)
    fuente = info["fuente"]
    guardar(V, info=info)
    print(f"# {info['titulo']} — {info['cita']}")

    if a.cmd == "serie":
        for p in a.args[1:]:
            c = iso(p); s = _rango(data.get(c, {}), a.desde, a.hasta)
            if not s:
                print(f"{nombre(c)}: sin datos"); continue
            guardar(V, serie=(fuente, c, s))
            show = {y: v for y, v in s.items() if not a.cada or y % a.cada == 0 or y == max(s)}
            print(f"{nombre(c)} ({c}) {min(s)}–{max(s)}: " + ", ".join(f"{y}: {fmt(v)}" for y, v in show.items()))

    elif a.cmd == "cruces":
        A, B = iso(a.args[1]), iso(a.args[2])
        sa, sb = _rango(data.get(A, {}), a.desde, a.hasta), data.get(B, {})
        years = [y for y in sa if y in sb]
        guardar(V, serie=(fuente, A, {y: sa[y] for y in years})); guardar(V, serie=(fuente, B, {y: sb[y] for y in years}))
        prev = None
        for y in years:
            cur = sa[y] > sb[y]
            if prev is not None and cur != prev:
                quien, aquien = (nombre(A), nombre(B)) if cur else (nombre(B), nombre(A))
                txt = f"{quien} pasa a {aquien} en {y}"
                print(f"{txt} ({nombre(A)} {fmt(sa[y])} vs {nombre(B)} {fmt(sb[y])})")
                guardar(V, hecho={"tipo": "cruce", "fuente": fuente, "texto": txt, "valores": [y, sa[y], sb[y]]})
            prev = cur
        last = years[-1]
        print(f"Último año ({last}): arriba {nombre(A) if sa[last] > sb[last] else nombre(B)}")

    elif a.cmd == "resumen":
        c = iso(a.args[1]); s = _rango(data.get(c, {}), a.desde, a.hasta)
        guardar(V, serie=(fuente, c, s))
        ymax = max(s, key=s.get); ymin = min(s, key=s.get); last = max(s)
        caida = 100 * (1 - s[last] / s[ymax])
        txt = (f"{nombre(c)}: máximo {fmt(s[ymax])} en {ymax}, mínimo {fmt(s[ymin])} en {ymin}, "
               f"último {fmt(s[last])} en {last}; desde el máximo cambia {-caida:+.1f} %")
        print(txt)
        guardar(V, hecho={"tipo": "resumen", "fuente": fuente, "texto": txt,
                          "valores": [ymax, s[ymax], ymin, s[ymin], last, s[last], -caida]})

    elif a.cmd == "comparar":
        A, B = iso(a.args[1]), iso(a.args[2])
        for y in map(int, a.args[3:]):
            va, vb = data[A][y], data[B][y]
            txt = f"{y}: {nombre(A)} {fmt(va)} vs {nombre(B)} {fmt(vb)} → {nombre(A)}/{nombre(B)} = {va / vb:.2f}×"
            print(txt)
            guardar(V, hecho={"tipo": "comparar", "fuente": fuente, "texto": txt, "valores": [y, va, vb, va / vb, vb / va]})

    elif a.cmd == "cambio":
        c = iso(a.args[1]); y1, y2 = int(a.args[2]), int(a.args[3])
        v1, v2 = data[c][y1], data[c][y2]
        txt = f"{nombre(c)} {y1}→{y2}: {fmt(v1)} → {fmt(v2)} = {100 * (v2 / v1 - 1):+.1f} % (×{v2 / v1:.2f}; diferencia {fmt(v2 - v1)})"
        print(txt)
        guardar(V, hecho={"tipo": "cambio", "fuente": fuente, "texto": txt,
                          "valores": [y1, y2, v1, v2, 100 * (v2 / v1 - 1), v2 / v1, v2 - v1]})

    elif a.cmd == "ranking":
        y = int(a.args[1]); cs = [iso(p) for p in a.args[2:]]
        r = sorted([(data[c][y], c) for c in cs if y in data.get(c, {})], reverse=True)
        for v, c in r:
            guardar(V, serie=(fuente, c, {y: v}))
        for i, (v, c) in enumerate(r, 1):
            print(f"{i}. {nombre(c)} {fmt(v)}")
        txt = f"Ranking {y}: " + ", ".join(f"{i}. {nombre(c)}" for i, (v, c) in enumerate(r, 1))
        guardar(V, hecho={"tipo": "ranking", "fuente": fuente, "texto": txt, "valores": [y, len(r)] + [v for v, _ in r]})
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
