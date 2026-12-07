"""Hace un video completo desde su carpeta: valida → voz → render → descripción.

  python3 motor/hacer_video.py videos/<slug>                 todo
  python3 motor/hacer_video.py videos/<slug> --solo validar  (o voz, render, descripcion)
  python3 motor/hacer_video.py videos/<slug> --preview 2,9,20   cuadros sueltos (necesita la voz hecha)

La validación frena el video si:
  - una escena usa un tipo que no existe (ni en motor/escenas.js ni en videos/<slug>/escenas.js),
  - un país no está en motor/paises.json,
  - una marca apunta a una palabra que no está en la voz de su escena,
  - una cifra que se ve en pantalla (texto o parámetros) no sale de datos.json (series, hechos o notas con cita).
Con --forzar se avisa pero no se frena (no usar para publicar).
"""
import os, sys, re, json, subprocess, argparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MOTOR = os.path.join(ROOT, "motor")
sys.path.insert(0, MOTOR)

ATRIBUCION_VOZ = {
    "co_": 'Voz generada con Chatterbox (Resemble AI) a partir de grabaciones del "Crowdsourced high-quality Colombian '
           'Spanish speech data set" de Google (OpenSLR 72), licencia CC BY-SA 4.0.',
}
# parámetros que se ven en pantalla (sus cifras se verifican)
VISIBLES = {"titulo", "pregunta", "subtitulo", "etiqueta", "rango", "numero", "texto", "textos", "linea1", "linea2",
            "aviso", "año", "valor", "valores", "items", "unidad"}


def _num(tok):
    """'14.155' -> 14155, '33,8' -> 33.8, '1983' -> 1983"""
    t = tok.strip(".,")
    if re.fullmatch(r"\d{1,3}(\.\d{3})+", t):
        return float(t.replace(".", ""))
    return float(t.replace(".", "").replace(",", "."))


def numeros(obj):
    if isinstance(obj, (int, float)) and not isinstance(obj, bool):
        return [abs(float(obj))]
    if isinstance(obj, str):
        return [_num(m) for m in re.findall(r"\d[\d.,]*", obj)]
    if isinstance(obj, list):
        return [x for o in obj for x in numeros(o)]
    if isinstance(obj, dict):
        return [x for k, o in obj.items() if k not in ("pais",) for x in numeros(o)]
    return []


def permitidos(datos):
    ok = set()

    def add(v):
        v = abs(float(v))
        for x in (v, int(v), round(v), round(v, 1), round(v, 2), int(v * 10) / 10):
            ok.add(round(float(x), 2))
        for div in (1e3, 1e6, 1e9):
            if v >= div:
                for x in (v / div, int(v / div), round(v / div), round(v / div, 1), int(v / div * 10) / 10):
                    ok.add(round(float(x), 2))
        if v >= 1000:
            ok.add(round(v, -2)); ok.add(round(v, -3))
    # solo cuentan los hechos calculados (no cualquier valor de las series) y los números de la ficha de la fuente
    for f in datos.get("fuentes", {}).values():
        for x in numeros(" ".join(str(v) for v in f.values())):
            ok.add(round(x, 2))
    for h in datos.get("hechos", []):
        for v in h.get("valores", []):
            add(v)
        if h.get("tipo") == "ranking":
            for i in range(1, int(h["valores"][1]) + 1):
                ok.add(float(i))
    return ok


def validar(V, forzar=False):
    from voz import spoken_tokens
    g = json.load(open(os.path.join(V, "guion.json")))
    datos_p = os.path.join(V, "datos.json")
    datos = json.load(open(datos_p)) if os.path.exists(datos_p) else {}
    paises = json.load(open(os.path.join(MOTOR, "paises.json")))
    js = open(os.path.join(MOTOR, "escenas.js")).read()
    vjs = os.path.join(V, "escenas.js")
    js += open(vjs).read() if os.path.exists(vjs) else ""
    tipos = set(re.findall(r"^S\.(\w+)\s*=", js, re.M))
    errores, avisos = [], []
    if not datos.get("fuentes"):
        errores.append("datos.json no tiene fuentes: armalo con motor/datos.py --video " + V)
    if not g.get("fuente_pantalla"):
        errores.append('falta "fuente_pantalla" en guion.json (la fuente tiene que verse en el video)')
    ok = permitidos(datos)
    for campo in ("titulo", "descripcion"):
        for x in numeros(g.get(campo, "")):
            if round(x, 2) not in ok:
                errores.append(f"[{campo}] la cifra {x:g} no sale de datos.json")
    keys = [e["key"] for e in g["escenas"]]
    if g.get("tomas") and [k for t in g["tomas"] for k in t] != keys:
        errores.append("las tomas tienen que cubrir todas las escenas en orden")
    tipos_usados = []
    for e in g["escenas"]:
        tipo = e.get("tipo", e["key"]); tipos_usados.append(tipo)
        if tipo not in tipos:
            errores.append(f"[{e['key']}] escena '{tipo}' no existe (hay: {', '.join(sorted(tipos))})")
        p = e.get("params", {})
        for k, v in p.items():
            if k in VISIBLES and k != "items":     # textos en pantalla ("HOY") no son códigos de país
                continue
            vals = v if isinstance(v, list) else [v]
            for x in vals:
                codes = [x] if isinstance(x, str) else [x.get("pais")] if isinstance(x, dict) else []
                for c in codes:
                    if c and re.fullmatch(r"[A-Z]{3}", c) and c not in paises:
                        errores.append(f"[{e['key']}] país {c} no está en motor/paises.json")
        voz = spoken_tokens(e["voz"])
        for nombre, palabra in (e.get("marcas") or {}).items():
            if spoken_tokens(palabra)[0] not in voz:
                errores.append(f"[{e['key']}] la marca '{nombre}' apunta a '{palabra}', que no está en la voz")
        visibles = [e.get("texto", "")] + [v for k, v in p.items() if k in VISIBLES]
        for x in numeros(visibles):
            if round(x, 2) not in ok:
                errores.append(f"[{e['key']}] la cifra {x:g} no sale de datos.json (agregala con motor/datos.py o una nota con cita)")
        if len(e["voz"]) > 260:
            avisos.append(f"[{e['key']}] voz larga ({len(e['voz'])} caracteres): partila en dos escenas")
    if len(set(tipos_usados)) < min(4, len(tipos_usados)):
        avisos.append("pocas escenas distintas: variá el tipo de escena (política de contenido repetitivo)")
    if not os.path.exists(vjs):
        avisos.append("el video no tiene escenas propias (escenas.js): sumar al menos una ayuda a que no sea repetitivo")
    for a in avisos:
        print("  aviso:", a)
    for er in errores:
        print("  ERROR:", er)
    if errores and not forzar:
        sys.exit(f"Validación: {len(errores)} error(es). Corregí y volvé a correr.")
    print(f"validación ok ({len(g['escenas'])} escenas, {len(ok)} cifras respaldadas)")


def descripcion(V):
    g = json.load(open(os.path.join(V, "guion.json")))
    datos = json.load(open(os.path.join(V, "datos.json")))
    tim = json.load(open(os.path.join(V, "timings.json"))) if os.path.exists(os.path.join(V, "timings.json")) else {}
    voz = tim.get("voice", "co_h1")
    lines = [g.get("titulo", ""), "", g.get("descripcion", ""), "", "Fuentes:"]
    for f in datos.get("fuentes", {}).values():
        lines.append(f"- {f['cita']} — {f['url']}")
    for h in datos.get("hechos", []):
        if h.get("tipo") == "nota":
            lines.append(f"- {h['texto']}: {h['cita']}")
    lines += [""] + [t for k, t in ATRIBUCION_VOZ.items() if voz.startswith(k)]
    if g.get("hashtags"):
        lines += ["", " ".join("#" + h.lstrip("#") for h in g["hashtags"])]
    out = os.path.join(V, "descripcion.txt")
    open(out, "w").write("\n".join(l for l in lines if l is not None).strip() + "\n")
    print("descripción:", out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--solo", choices=["validar", "voz", "render", "descripcion"])
    ap.add_argument("--preview")
    ap.add_argument("--voz", default="co_h1")
    ap.add_argument("--forzar", action="store_true")
    a = ap.parse_args()
    V = os.path.abspath(a.video)
    py = os.environ.get("VOZ_PYTHON", sys.executable)
    if a.preview:
        subprocess.run([sys.executable, os.path.join(MOTOR, "render.py"), V, "preview", a.preview], check=True); return
    pasos = [a.solo] if a.solo else ["validar", "voz", "render", "descripcion"]
    for paso in pasos:
        print(f"== {paso}", flush=True)
        if paso == "validar":
            validar(V, a.forzar)
        elif paso == "voz":
            subprocess.run([py, os.path.join(MOTOR, "voz.py"), V, a.voz], check=True)
        elif paso == "render":
            subprocess.run([sys.executable, os.path.join(MOTOR, "render.py"), V, "render"], check=True)
        elif paso == "descripcion":
            descripcion(V)


if __name__ == "__main__":
    main()
