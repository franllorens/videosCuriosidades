"""Four data Shorts. Usage: python3 shorts.py <name> preview t1,t2,... | render   (name: venezuela|corea|panama|poblacion)"""
import os as _os
ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import sys, math
import pandas as pd
from common import *

DATA = _os.path.join(ROOT, "data")
OUT = _os.path.join(ROOT, "shorts", "out")

# ---------- data ----------
_c = pd.read_csv(f"{DATA}/owid-co2-data.csv", usecols=["country", "year", "gdp", "population"]).dropna()
_c = _c[_c.year >= 1950]
_c["pc"] = _c.gdp / _c.population
GDP = {k: dict(zip(g.year.astype(int), g.pc)) for k, g in _c.groupby("country")}
_p = pd.read_csv(f"{DATA}/population.csv")
POP = {k: dict(zip(g.Year.astype(int), g.Value)) for k, g in _p.groupby("Country Name")}

SRC_GDP = "Fuente: Maddison Project Database 2023 (vía Our World in Data) · dólares de 2011"
SUB_GDP = "PBI por habitante, ajustado por inflación y costo de vida"


def lines_chart(rect, tl, y, series, colors, labels, xlim, ymax, yticks, big=None, widths=None, fill=None):
    a = fig.add_axes(rect, facecolor=BG)
    style_axes(a, xlim, (0, ymax), yticks, [f"{int(v/1000)}k" for v in yticks], [1950, 1970, 1990, 2010])
    a.text(0.98, 0.02, f"{int(y)}", transform=a.transAxes, fontfamily=DISPLAY, ha="right",
           fontsize=120, color="#1E2738", va="bottom", zorder=0)
    heads = []
    pts = {}
    for k, s in series.items():
        xs = list(range(tl.y0, int(math.floor(y)) + 1))
        vs = [s[x] for x in xs]
        if y > xs[-1]:
            xs.append(y); vs.append(interp(s, y))
        pts[k] = (xs, vs)
        lw = (widths or {}).get(k, 3.5)
        a.plot(xs, vs, color=colors[k], lw=lw, solid_capstyle="round", zorder=3 if k == big else 2, clip_on=False)
        a.scatter([xs[-1]], [vs[-1]], s=160 if k == big else 90, color=colors[k], zorder=4,
                  edgecolors=BG, linewidths=2, clip_on=False)
        heads.append((labels[k], xs[-1], vs[-1], colors[k]))
    if fill:
        k1, k2 = fill
        xs, v1 = pts[k1]; _, v2 = pts[k2]
        import numpy as np
        v1, v2 = np.array(v1), np.array(v2)
        a.fill_between(xs, v1, v2, where=v1 >= v2, color=colors[k1], alpha=0.16, interpolate=True, lw=0)
        a.fill_between(xs, v1, v2, where=v1 < v2, color=colors[k2], alpha=0.16, interpolate=True, lw=0)
    head_labels(a, heads, gap=ymax * 0.055, big=labels.get(big))
    return a


# =============== 1) Venezuela vs España ===============
def venezuela():
    S = {"VE": GDP["Venezuela"], "ES": GDP["Spain"]}
    C = {"VE": YEL, "ES": RED}
    L = {"VE": "Venezuela", "ES": "España"}
    tl = Timeline(1950, 2022, holds=[(1983, 1.6)], final_hold=2.6)
    peak = max((v, yr) for yr, v in S["VE"].items() if yr >= 1950)
    drop = round(100 * (1 - S["VE"][2022] / peak[0]))
    r60 = S["VE"][1960] / S["ES"][1960]
    r22 = S["ES"][2022] / S["VE"][2022]

    def draw(t):
        y = tl.year(t)
        header([[("ENTRE 1950 Y 1982, EL", FG)], [("VENEZOLANO PROMEDIO ERA", YEL)],
                [("MÁS RICO QUE EL ESPAÑOL.", FG)]], SUB_GDP, SRC_GDP)
        a = lines_chart([0.105, 0.43, 0.66, 0.285], tl, y, S, C, L, (1949.2, 2022.5), 36000,
                        [10000, 20000, 30000], widths={"VE": 5, "ES": 5}, fill=("VE", "ES"))
        callout(a, t, tl.time_of(1983), "1983 · España pasa a Venezuela", RED)
        callout(a, t, tl.race_end, f"{peak[1]} → 2022 · Venezuela cae {drop}%", YEL, dur=tl.final_hold + 0.6)
        ve, es = interp(S["VE"], y), interp(S["ES"], y)
        for x0, k, v in [(0.07, "VE", ve), (0.475, "ES", es)]:
            bar(x0, 0.255, 0.385, 0.115, CARD, z=2)
            fig.text(x0 + 0.03, 0.34, L[k].upper(), fontfamily=DISPLAY, fontsize=34, color=C[k], zorder=6)
            fig.text(x0 + 0.03, 0.272, fmt(v), fontfamily=DISPLAY, fontsize=74, color=FG, zorder=6)
        lead, other = ("VE", es) if ve >= es else ("ES", ve)
        ratio = max(ve, es) / min(ve, es)
        msg = "PAREJOS" if ratio < 1.05 else f"{L[lead].upper()} ES {dec(ratio)} VECES MÁS RICA"
        fig.text(0.07, 0.21, msg, fontfamily=DISPLAY, fontsize=44, color=C[lead] if ratio >= 1.05 else FG)
        outro(t, tl.outro_t, [("1960", 0.67, DISPLAY, 50, MUTED), (f"VENEZUELA: {dec(r60)}x MÁS RICA", 0.615, DISPLAY, 72, YEL),
                              ("2022", 0.53, DISPLAY, 50, MUTED), (f"ESPAÑA: {dec(r22)}x MÁS RICA", 0.475, DISPLAY, 72, RED),
                              ("¿Cómo pasó? Te leo en los comentarios.", 0.40, BODY, 32, MUTED)])
    return draw, tl, "Venezuela vs Espana 1950-2022.mp4"


# =============== 2) Corea del Sur vs Argentina, Brasil, México ===============
def corea():
    S = {"KR": GDP["South Korea"], "AR": GDP["Argentina"], "MX": GDP["Mexico"], "BR": GDP["Brazil"]}
    C = {"KR": VIO, "AR": SKY, "MX": ORA, "BR": GRN}
    L = {"KR": "Corea del Sur", "AR": "Argentina", "MX": "México", "BR": "Brasil"}
    tl = Timeline(1950, 2022, holds=[(1983, 1.3), (1986, 1.3), (1988, 1.3)], final_hold=1.4)
    gk = S["KR"][2022] / S["KR"][1950]
    ga = S["AR"][2022] / S["AR"][1950]
    pos = {k: i for i, k in enumerate(["AR", "MX", "BR", "KR"])}

    def draw(t):
        y = tl.year(t)
        header([[("EN 1950, ", FG), ("COREA DEL SUR", VIO)], [("ERA MÁS POBRE QUE", FG)],
                [("ARGENTINA, BRASIL Y MÉXICO.", SKY)]], SUB_GDP, SRC_GDP, size=62)
        hist = max(max(s[x] for x in range(tl.y0, int(y) + 1)) for s in S.values())
        ymax = max(10000, max(hist, max(interp(s, y) for s in S.values())) * 1.2)
        step = 2000 if ymax <= 12000 else 5000 if ymax <= 30000 else 10000
        a = lines_chart([0.105, 0.43, 0.66, 0.285], tl, y, S, C, L, (1949.2, 2022.5), ymax,
                        list(range(step, int(ymax), step)), big="KR", widths={"KR": 6})
        dur = 2.3
        callout(a, t, tl.time_of(1983), "1983 · Corea pasa a Brasil", GRN, dur=dur)
        callout(a, t, tl.time_of(1986), "1986 · ...y a México", ORA, dur=dur)
        callout(a, t, tl.time_of(1988), "1988 · ...y a Argentina", SKY, dur=dur)
        cur = {k: interp(s, y) for k, s in S.items()}
        order = sorted(S, key=lambda k: -cur[k])
        for i, k in enumerate(order):
            pos[k] += (i - pos[k]) * 0.25
        fig.text(0.07, 0.36, f"RANKING {int(y)}", fontfamily=DISPLAY, fontsize=36, color=FG)
        top, row = 0.322, 0.042
        vmax = max(cur.values())
        for k in S:
            yy = top - pos[k] * row
            hl = k == "KR"
            fig.text(0.07, yy - 0.012, f"{order.index(k) + 1}°", fontfamily=DISPLAY, fontsize=34,
                     color=C[k] if hl else MUTED)
            fig.text(0.13, yy - 0.012, L[k], fontfamily=BODY, fontsize=26, fontweight="bold",
                     color=FG if hl else "#C9CFDA")
            w = 0.40 * cur[k] / vmax
            bar(0.40, yy - 0.0145, w, 0.022, C[k], 1 if hl else 0.85)
            fig.text(0.40 + w + 0.012, yy - 0.010, fmt(cur[k]), fontfamily=BODY, fontsize=22,
                     color=FG if hl else MUTED)
        outro(t, tl.outro_t, [("1950 → 2022", 0.665, DISPLAY, 54, MUTED),
                              (f"COREA DEL SUR: x{round(gk)}", 0.59, DISPLAY, 84, VIO),
                              (f"ARGENTINA: x{dec(ga)}", 0.51, DISPLAY, 84, SKY),
                              ("¿Qué hizo distinto Corea? Te leo.", 0.43, BODY, 32, MUTED)])
    return draw, tl, "Corea del Sur vs Argentina Brasil Mexico 1950-2022.mp4"


# =============== 3) Panamá vs Argentina (duelo de columnas) ===============
def panama():
    S = {"AR": GDP["Argentina"], "PA": GDP["Panama"]}
    C = {"AR": SKY, "PA": RED}
    L = {"AR": "ARGENTINA", "PA": "PANAMÁ"}
    tl = Timeline(1950, 2022, holds=[(2016, 1.8)], final_hold=1.2)
    r50 = S["AR"][1950] / S["PA"][1950]
    SCALE, BASE, HMAX = 26000, 0.24, 0.42

    def draw(t):
        y = tl.year(t)
        header([[("PANAMÁ", RED), (" YA ES MÁS RICO", FG)], [("QUE ARGENTINA.", SKY)]],
               f"En 1950, Argentina era {dec(r50)} veces más rica (PBI por habitante).", SRC_GDP)
        fig.text(0.5, 0.36, f"{int(y)}", ha="center", fontfamily=DISPLAY, fontsize=190, color="#161D2B", zorder=0)
        cur = {k: interp(s, y) for k, s in S.items()}
        lead = max(cur, key=cur.get)
        for k, x0 in [("AR", 0.13), ("PA", 0.53)]:
            h = HMAX * cur[k] / SCALE
            bar(x0, BASE, 0.30, h, C[k], 1 if k == lead else 0.7, z=3)
            fig.text(x0 + 0.15, BASE + h + 0.012, fmt(cur[k]), ha="center", fontfamily=DISPLAY, fontsize=68,
                     color=FG, zorder=6)
            fig.text(x0 + 0.15, BASE - 0.045, L[k], ha="center", fontfamily=DISPLAY, fontsize=50, color=C[k], zorder=6)
        fig.lines.append(matplotlib.lines.Line2D([0.08, 0.88], [BASE, BASE], transform=fig.transFigure, color=GRID, lw=3))
        ratio = max(cur.values()) / min(cur.values())
        if ratio < 1.04:
            msg, col = "CABEZA A CABEZA", FG
        else:
            msg = f"ARGENTINA ES {dec(ratio)}x MÁS RICA" if lead == "AR" else f"PANAMÁ ES {dec(ratio)}x MÁS RICO"
            col = C[lead]
        fig.text(0.07, 0.73, msg, fontfamily=DISPLAY, fontsize=50, color=col)
        callout(fig, t, tl.time_of(2016), "2016 · Panamá pasa a Argentina", RED, x=0.07, y=0.705,
                transform=fig.transFigure)
        outro(t, tl.outro_t, [("2022", 0.68, DISPLAY, 54, MUTED), (f"PANAMÁ {fmt(S['PA'][2022])}", 0.60, DISPLAY, 96, RED),
                              (f"ARGENTINA {fmt(S['AR'][2022])}", 0.52, DISPLAY, 96, SKY),
                              ("¿Te sorprende? Te leo en los comentarios.", 0.44, BODY, 32, MUTED)])
    return draw, tl, "Panama vs Argentina 1950-2022.mp4"


# =============== 4) Población hispanohablante (bar race) ===============
def poblacion():
    K = {"Mexico": ("México", ORA), "Colombia": ("Colombia", YEL), "Spain": ("España", RED),
         "Argentina": ("Argentina", SKY), "Peru": ("Perú", PINK), "Venezuela, RB": ("Venezuela", VIO),
         "Chile": ("Chile", "#4DD4C6"), "Guatemala": ("Guatemala", GRN)}
    S = {k: POP[k] for k in K}
    tl = Timeline(1960, 2025, holds=[(1992, 1.4), (2014, 1.4), (2016, 1.6)], final_hold=1.2)
    pos = {k: i for i, k in enumerate(sorted(S, key=lambda k: -S[k][1960]))}
    m = lambda v: dec(v / 1e6) + " M"

    def draw(t):
        y = tl.year(t)
        header([[("EN 1960, ", FG), ("ARGENTINA", SKY), (" TENÍA", FG)], [("MÁS HABITANTES QUE", FG)],
                [("COLOMBIA", YEL), (". MIRÁ AHORA.", FG)]],
               "Población de los países de habla hispana más grandes",
               "Fuente: Banco Mundial, World Development Indicators")
        cur = {k: interp(s, y) for k, s in S.items()}
        order = sorted(S, key=lambda k: -cur[k])
        for i, k in enumerate(order):
            pos[k] += (i - pos[k]) * 0.22
        vmax = max(cur.values())
        top, row = 0.690, 0.054
        for k in S:
            yy = top - pos[k] * row
            name, col = K[k]
            hl = k in ("Argentina", "Colombia")
            fig.text(0.07, yy, f"{order.index(k) + 1}°", fontfamily=DISPLAY, fontsize=32, color=col if hl else MUTED)
            fig.text(0.125, yy, name, fontfamily=BODY, fontsize=25, fontweight="bold", color=FG if hl else "#C9CFDA")
            w = 0.42 * cur[k] / vmax
            bar(0.36, yy - 0.003, w, 0.030, col, 1 if hl else 0.8)
            fig.text(0.36 + w + 0.012, yy + 0.002, m(cur[k]), fontfamily=BODY, fontsize=22, color=FG if hl else MUTED)
        fig.text(0.86, 0.235, f"{int(y)}", ha="right", fontfamily=DISPLAY, fontsize=150, color="#1E2738", zorder=0)
        for yr, txt, col in [(1992, "1992 · Colombia pasa a Argentina", YEL),
                             (2014, "2014 · Colombia pasa a España", YEL),
                             (2016, "2016 · Perú pasa a Venezuela,\nque empieza a perder habitantes", PINK)]:
            callout(fig, t, tl.time_of(yr), txt, col, x=0.07, y=0.25, transform=fig.transFigure, size=28,
                    dur=2.2 if yr == 2014 else 3.0)
        outro(t, tl.outro_t, [("COLOMBIA", 0.645, DISPLAY, 100, YEL),
                              (f"{m(S['Colombia'][1960])}  →  {m(S['Colombia'][2025])}", 0.565, DISPLAY, 78, FG),
                              (f"ARGENTINA: {m(S['Argentina'][1960])} → {m(S['Argentina'][2025])}", 0.495, DISPLAY, 52, SKY),
                              ("¿Por qué creció tanto Colombia? Te leo.", 0.425, BODY, 30, MUTED)])
    return draw, tl, "Poblacion paises hispanohablantes 1960-2025.mp4"


if __name__ == "__main__":
    draw, tl, name = {"venezuela": venezuela, "corea": corea, "panama": panama, "poblacion": poblacion}[sys.argv[1]]()
    if sys.argv[2] == "preview":
        preview(draw, [float(x) for x in sys.argv[3].split(",")], _os.path.join(ROOT, "shorts", f"prev_{sys.argv[1]}"))
        print("total", round(tl.total, 2), "race_end", round(tl.race_end, 2))
    else:
        render(draw, tl, f"{OUT}/{name}")
