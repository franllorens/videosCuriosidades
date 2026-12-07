"""Shared toolkit for data Shorts: theme, timeline, header, outro, render + audio + mux."""
import math, os, subprocess, wave
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import FancyBboxPatch, Rectangle

W, H, FPS = 1080, 1920, 30
for f in fm.findSystemFonts():
    if "Anton" in f:
        fm.fontManager.addfont(f)
DISPLAY, BODY = "Anton", "Fira Sans"
BG, FG, MUTED, GRID, CARD = "#0B0F17", "#F4F6FA", "#8A93A6", "#1C2331", "#1A2233"
SKY, YEL, RED, ORA, GRN, VIO, PINK = "#6CC4FF", "#F5C542", "#FF4D5E", "#FF9A3C", "#3DDC84", "#B98CFF", "#FF7AA8"

fig = plt.figure(figsize=(W / 100, H / 100), dpi=100, facecolor=BG)


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def fmt(v, step=100):
    return f"{int(round(v / step) * step):,}".replace(",", ".")


def dec(v, n=1):
    return f"{v:.{n}f}".replace(".", ",")


class Timeline:
    """Year clock with pauses. holds: list of (year, seconds). final_hold: pause at last year."""

    def __init__(self, y0, y1, start=1.2, spy=0.36, holds=(), final_hold=1.2, outro=4.2):
        self.y0, self.y1, self.start, self.spy = y0, y1, start, spy
        self.holds = sorted(holds)
        self.final_hold, self.outro_len = final_hold, outro
        self.race_end = start + (y1 - y0) * spy + sum(h for _, h in self.holds)
        self.outro_t = self.race_end + final_hold
        self.total = self.outro_t + outro

    def year(self, t):
        if t <= self.start:
            return float(self.y0)
        t -= self.start
        y = float(self.y0)
        for hy, hd in self.holds:
            need = (hy - y) * self.spy
            if t <= need:
                return y + t / self.spy
            t -= need
            y = hy
            if t <= hd:
                return y
            t -= hd
        return min(self.y1, y + t / self.spy)

    def time_of(self, year):
        return self.start + (year - self.y0) * self.spy + sum(h for hy, h in self.holds if hy < year)

    def events(self):
        """(time, kind) for the audio track."""
        ev = []
        for yr in range(self.y0, self.y1 + 1):
            if yr % 5 == 0:
                ev.append((self.time_of(yr), "tick", (yr - self.y0) / max(1, self.y1 - self.y0)))
        for hy, _ in self.holds:
            ev.append((self.time_of(hy), "chime", 0))
        ev.append((self.outro_t + 0.1, "hit", 0))
        return ev


def interp(series, y):
    """series: dict year->value (consecutive years)."""
    lo, hi = min(series), max(series)
    y = min(max(y, lo), hi)
    a = int(math.floor(y))
    b = min(a + 1, hi)
    f = y - a
    return series[a] * (1 - f) + series[b] * f


def header(lines, sub, source, top=0.910, step=0.052, size=64):
    """lines: list of [(text, color), ...] per row (segments concatenated)."""
    r = fig.canvas.get_renderer()
    for i, segs in enumerate(lines):
        x = 0.07
        y = top - i * step
        for text, col in segs:
            tx = fig.text(x, y, text, fontfamily=DISPLAY, fontsize=size, color=col, va="baseline")
            bb = tx.get_window_extent(renderer=r)
            x += bb.width / W
    yb = top - len(lines) * step + 0.016
    fig.text(0.07, yb, sub, fontfamily=BODY, fontsize=25, color=MUTED, va="baseline")
    fig.text(0.07, yb - 0.018, source, fontfamily=BODY, fontsize=17, color="#5D6677", va="baseline")
    return yb - 0.018


def callout(ax_or_fig, t, t0, text, edge, x=0.03, y=0.95, transform=None, size=30, dur=3.2):
    tt = t - t0
    if not (0 <= tt <= dur):
        return
    al = ease(tt / 0.25) * (1 - ease((tt - (dur - 0.4)) / 0.4))
    tr = transform if transform is not None else ax_or_fig.transAxes
    ax_or_fig.text(x, y, text, transform=tr, fontfamily=BODY, fontsize=size, fontweight="bold",
                   color=FG, alpha=al, va="top", zorder=30,
                   bbox=dict(boxstyle="round,pad=0.5", fc=CARD, ec=edge, lw=2.5, alpha=al))


def outro(t, t0, rows):
    """rows: list of (text, y, font, size, color)."""
    if t < t0:
        return
    k = ease((t - t0) / 0.5)
    fig.patches.append(Rectangle((0, 0), 1, 1, transform=fig.transFigure, fc=BG, alpha=0.9 * k, zorder=50))
    for text, y, font, size, color in rows:
        fig.text(0.5, y, text, ha="center", fontfamily=font, fontsize=size, color=color, alpha=k, zorder=51,
                 fontweight="bold" if font == BODY else "normal")


def bar(x, y, w, h, color, alpha=1.0, z=5):
    fig.patches.append(FancyBboxPatch((x, y), max(w, 0.0001), h, boxstyle="round,pad=0,rounding_size=0.006",
                                      transform=fig.transFigure, fc=color, ec="none", alpha=alpha, zorder=z))


def style_axes(a, xlim, ylim, yticks, ylabels, xticks):
    a.set_xlim(*xlim)
    a.set_ylim(*ylim)
    for s in a.spines.values():
        s.set_visible(False)
    a.tick_params(colors=MUTED, labelsize=20, length=0)
    a.set_yticks(yticks)
    a.set_yticklabels(ylabels, fontfamily=BODY)
    a.set_xticks(xticks)
    a.set_xticklabels([str(x) for x in xticks], fontfamily=BODY)
    a.grid(axis="y", color=GRID, lw=1.5)
    a.set_axisbelow(True)


def head_labels(a, heads, gap, dx=1.2, big=None):
    """heads: list of (label, x, y, color). De-overlap upward in data units."""
    heads = sorted(heads, key=lambda h: h[2])
    ly = []
    for h in heads:
        ly.append(h[2] if not ly else max(h[2], ly[-1] + gap))
    for (lab, x, _, col), p in zip(heads, ly):
        a.text(x + dx, p, lab, fontfamily=BODY, fontsize=24 if lab == big else 21, fontweight="bold",
               color=col, va="center", zorder=5, clip_on=False)


def render(draw, tl, out_path):
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    n = int(round(tl.total * FPS))
    vid = out_path + ".video.mp4"
    tmp = out_path + ".part.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                          "-crf", "18", "-pix_fmt", "yuv420p", vid], stdin=subprocess.PIPE)
    for i in range(n):
        fig.clf()
        fig.patch.set_facecolor(BG)
        draw(i / FPS)
        fig.canvas.draw()
        p.stdin.write(np.asarray(fig.canvas.buffer_rgba())[:, :, :3].tobytes())
    p.stdin.close()
    assert p.wait() == 0
    wav = out_path + ".wav"
    synth(wav, tl)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", vid, "-i", wav, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", tmp], check=True)
    os.replace(tmp, out_path)
    os.remove(vid)
    os.remove(wav)
    print("ok", out_path, round(tl.total, 2), "s")


def preview(draw, times, prefix):
    for ts in times:
        fig.clf()
        fig.patch.set_facecolor(BG)
        draw(ts)
        fig.savefig(f"{prefix}_{ts}.png", facecolor=BG)


def synth(path, tl, sr=44100):
    T = tl.total
    n = int(sr * T)
    t = np.arange(n) / sr
    out = np.zeros(n)
    for f, g in [(110, 0.5), (164.81, 0.35), (220, 0.3), (261.63, 0.22), (329.63, 0.15)]:
        out += g * np.sin(2 * np.pi * f * t) * (0.6 + 0.4 * np.sin(2 * np.pi * t / 7.0 + f))
    out *= 0.06 * np.clip(t / 1.0, 0, 1) * np.clip((T - t) / 1.5, 0, 1)

    def add(at, sig):
        i = int(at * sr)
        j = min(n, i + len(sig))
        if i < n:
            out[i:j] += sig[: j - i]

    def tone(f, d, g, decay):
        tt = np.arange(int(sr * d)) / sr
        return g * np.sin(2 * np.pi * f * tt) * np.exp(-tt * decay)

    for at, kind, x in tl.events():
        if kind == "tick":
            add(at, tone(600 + 440 * x, 0.08, 0.10, 60))
        elif kind == "chime":
            add(at, tone(880, 0.9, 0.22, 5))
            add(at + 0.12, tone(1318.5, 0.9, 0.18, 5))
        elif kind == "hit":
            add(at, tone(55, 1.8, 0.6, 2.2) + tone(110, 1.8, 0.3, 3))
            add(at, tone(440, 1.5, 0.12, 3))
    out = out / np.max(np.abs(out)) * 0.8
    w = wave.open(path, "wb")
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(sr)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
    w.close()
