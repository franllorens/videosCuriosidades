"""Short #1: PBI per cápita Argentina vs vecinos 1950-2022 (Maddison via OWID).
Usage: python3 render.py data.csv out.mp4 [--frames t1,t2,...]  (frames -> PNG previews)
"""
import sys, math, subprocess
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

W, H, FPS = 1080, 1920, 30
for f in fm.findSystemFonts():
    if any(k in f for k in ("Anton", "DMSans", "DM_Sans", "DM Sans")):
        fm.fontManager.addfont(f)
DISPLAY = "Anton"
BODY = "Fira Sans"

COUNTRIES = ["Argentina", "Uruguay", "Chile", "Mexico", "Brazil"]
NAMES = {"Argentina": "Argentina", "Uruguay": "Uruguay", "Chile": "Chile",
         "Mexico": "México", "Brazil": "Brasil"}
COL = {"Argentina": "#6CC4FF", "Uruguay": "#F5C542", "Chile": "#FF4D5E",
       "Mexico": "#FF9A3C", "Brazil": "#3DDC84"}
BG, FG, MUTED, GRID = "#0B0F17", "#F4F6FA", "#8A93A6", "#1C2331"

# ---------- data ----------
src = pd.read_csv(sys.argv[1], usecols=["country", "year", "gdp", "population"])
src = src[src.country.isin(COUNTRIES) & (src.year >= 1950)].dropna()
src["pc"] = src.gdp / src.population
T = src.pivot(index="year", columns="country", values="pc")[COUNTRIES]
Y0, Y1 = int(T.index.min()), int(T.index.max())   # 1950, 2022

def val(c, y):
    y = min(max(y, Y0), Y1)
    a = int(math.floor(y)); b = min(a + 1, Y1); f = y - a
    return T.at[a, c] * (1 - f) + T.at[b, c] * f

# ---------- timeline (seconds) ----------
START = 1.2          # hook alone, then lines start
SPY = 0.36           # seconds per year
HOLDS = [(1995, 1.6), (2016, 1.6)]   # pause the clock at these years
OUTRO = 4.2

def race_end():
    return START + (Y1 - Y0) * SPY + sum(h for _, h in HOLDS)

TOTAL = race_end() + OUTRO

def year_at(t):
    if t <= START: return float(Y0)
    t -= START; y = float(Y0)
    for hy, hd in HOLDS:
        need = (hy - y) * SPY
        if t <= need: return y + t / SPY
        t -= need; y = hy
        if t <= hd: return y
        t -= hd
    return min(Y1, y + t / SPY)

def ease(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)

CALLOUTS = [  # (year, text) shown from the hold onward for a while
    (1995, "1995 · Chile pasa a Argentina\npor primera vez"),
    (2016, "2016 · Uruguay también"),
]

def fmt(v):
    return f"{int(round(v, -2)):,}".replace(",", ".")

# ---------- figure ----------
fig = plt.figure(figsize=(W / 100, H / 100), dpi=100, facecolor=BG)
ax = fig.add_axes([0.105, 0.37, 0.70, 0.36], facecolor=BG)  # chart region (px y ~ 1229..538)
XMAX = Y1 + 0.5
YMAX = 25000

rank_pos = {c: i for i, c in enumerate(COUNTRIES)}  # smoothed rank positions

def draw(t, smooth=True):
    fig.clf(); fig.patch.set_facecolor(BG)
    y = year_at(t)
    end_t = race_end()

    # header hook (always on; it is the first frame)
    fig.text(0.07, 0.910, "DURANTE 40 AÑOS,", fontfamily=DISPLAY, fontsize=64, color=FG, va="baseline")
    fig.text(0.07, 0.858, "ARGENTINA FUE EL MÁS RICO", fontfamily=DISPLAY, fontsize=64, color=COL["Argentina"], va="baseline")
    fig.text(0.07, 0.806, "DE ESTOS 5 PAÍSES.", fontfamily=DISPLAY, fontsize=64, color=FG, va="baseline")
    fig.text(0.07, 0.774, "PBI por habitante, ajustado por inflación y costo de vida",
             fontfamily=BODY, fontsize=25, color=MUTED, va="baseline")
    fig.text(0.07, 0.756, "Fuente: Maddison Project Database 2023 (vía Our World in Data) · dólares de 2011",
             fontfamily=BODY, fontsize=17, color="#5D6677", va="baseline")

    a = fig.add_axes([0.105, 0.40, 0.66, 0.315], facecolor=BG)
    a.set_xlim(Y0 - 0.8, XMAX); a.set_ylim(0, YMAX)
    for s in a.spines.values(): s.set_visible(False)
    a.tick_params(colors=MUTED, labelsize=20, length=0)
    a.set_yticks(range(5000, YMAX + 1, 5000))
    a.set_yticklabels([f"{k}k" for k in range(5, 26, 5)], fontfamily=BODY)
    a.set_xticks([1950, 1970, 1990, 2010])
    a.set_xticklabels(["1950", "1970", "1990", "2010"], fontfamily=BODY)
    a.grid(axis="y", color=GRID, lw=1.5); a.set_axisbelow(True)

    # big background year
    a.text(0.98, 0.02, f"{int(y)}", transform=a.transAxes, fontfamily=DISPLAY, ha="right",
           fontsize=120, color="#1E2738", va="bottom", zorder=0)

    heads = []
    for c in COUNTRIES:
        xs = [yy for yy in range(Y0, int(math.floor(y)) + 1)]
        vs = [T.at[yy, c] for yy in xs]
        if y > xs[-1]: xs.append(y); vs.append(val(c, y))
        lw = 6 if c == "Argentina" else 3.5
        alpha = 1 if c == "Argentina" else 0.9
        a.plot(xs, vs, color=COL[c], lw=lw, alpha=alpha, solid_capstyle="round", zorder=3 if c == "Argentina" else 2, clip_on=False)
        a.scatter([xs[-1]], [vs[-1]], s=170 if c == "Argentina" else 90, color=COL[c], zorder=4, edgecolors=BG, linewidths=2, clip_on=False)
        heads.append([c, xs[-1], vs[-1]])

    # head labels, de-overlapped in data units
    heads.sort(key=lambda h: h[2])
    gap = 1350; ly = []
    for h in heads:
        p = h[2] if not ly else max(h[2], ly[-1] + gap); ly.append(p)
    for h, p in zip(heads, ly):
        c = h[0]
        a.text(h[1] + 1.2, p, NAMES[c], fontfamily=BODY, fontsize=24 if c == "Argentina" else 21,
               fontweight="bold", color=COL[c], va="center", zorder=5, clip_on=False)

    # callouts
    for cy, txt in CALLOUTS:
        if y >= cy:
            # seconds since hold start
            tt = t - (START + (cy - Y0) * SPY + sum(hd for hy, hd in HOLDS if hy < cy))
            if 0 <= tt <= 3.2:
                al = ease(tt / 0.25) * (1 - ease((tt - 2.8) / 0.4))
                a.text(0.03, 0.95, txt, transform=a.transAxes, fontfamily=BODY, fontsize=30,
                       fontweight="bold", color=FG, alpha=al, va="top", zorder=6,
                       bbox=dict(boxstyle="round,pad=0.5", fc="#1A2233", ec=COL["Chile" if cy == 1995 else "Uruguay"], lw=2.5, alpha=al))

    # ranking (bar race)
    cur = {c: val(c, y) for c in COUNTRIES}
    order = sorted(COUNTRIES, key=lambda c: -cur[c])
    for i, c in enumerate(order):
        rank_pos[c] = rank_pos[c] + (i - rank_pos[c]) * (0.25 if smooth else 1.0)
    fig.text(0.07, 0.352, f"RANKING {int(y)}", fontfamily=DISPLAY, fontsize=36, color=FG, va="baseline")
    top, row = 0.322, 0.038
    bx0, bmax = 0.30, 0.52
    for c in COUNTRIES:
        r = rank_pos[c]; yy = top - r * row
        place = order.index(c) + 1
        hl = c == "Argentina"
        fig.text(0.07, yy - 0.012, f"{place}°", fontfamily=DISPLAY, fontsize=34, color=COL[c] if hl else MUTED, va="baseline")
        fig.text(0.13, yy - 0.012, NAMES[c], fontfamily=BODY, fontsize=27, fontweight="bold",
                 color=FG if hl else "#C9CFDA", va="baseline")
        wbar = bmax * cur[c] / YMAX
        fig.patches.append(matplotlib.patches.FancyBboxPatch(
            (bx0, yy - 0.0145), wbar, 0.022, boxstyle="round,pad=0,rounding_size=0.006",
            transform=fig.transFigure, fc=COL[c], ec="none", alpha=1 if hl else 0.85))
        fig.text(bx0 + wbar + 0.012, yy - 0.010, fmt(cur[c]), fontfamily=BODY, fontsize=22,
                 color=FG if hl else MUTED, va="baseline")


    # outro overlay
    if t > end_t + 0.4:
        k = ease((t - end_t - 0.4) / 0.5)
        fig.patches.append(matplotlib.patches.Rectangle((0, 0), 1, 1, transform=fig.transFigure,
                                                        fc=BG, alpha=0.88 * k, zorder=50))
        fig.text(0.5, 0.60, "ARGENTINA", ha="center", fontfamily=DISPLAY, fontsize=110,
                 color=COL["Argentina"], alpha=k, zorder=51)
        fig.text(0.5, 0.49, "1°  →  3°", ha="center", fontfamily=DISPLAY, fontsize=150, color=FG, alpha=k, zorder=51)
        fig.text(0.5, 0.42, "¿Qué pasó? Te leo en los comentarios.", ha="center", fontfamily=BODY,
                 fontsize=34, fontweight="bold", color=MUTED, alpha=k, zorder=51)

def frame_rgb():
    fig.canvas.draw()
    return np.asarray(fig.canvas.buffer_rgba())[:, :, :3]

if __name__ == "__main__":
    out = sys.argv[2]
    if len(sys.argv) > 3 and sys.argv[3] == "--frames":
        for ts in sys.argv[4].split(","):
            draw(float(ts), smooth=False)
            fig.savefig(f"{out}_{ts}.png", facecolor=BG)
        print("TOTAL", TOTAL); sys.exit()
    n = int(round(TOTAL * FPS))
    tmp = out.replace(".mp4", ".part.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                          "-crf", "18", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for i in range(n):
        draw(i / FPS)
        p.stdin.write(frame_rgb().tobytes())
    p.stdin.close()
    if p.wait() == 0:
        import os; os.replace(tmp, out)
    print("frames", n, "seconds", TOTAL)
