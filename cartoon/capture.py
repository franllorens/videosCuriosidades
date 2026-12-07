"""python3 capture.py preview t1,t2,..  |  python3 capture.py render OUT.mp4"""
import os as _os
ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import sys, json, subprocess, os, wave
import numpy as np
from playwright.sync_api import sync_playwright

D = _os.path.join(ROOT, "cartoon")
html = open(f"{D}/scene.html").read()
html = html.replace("__TIMINGS__", open(f"{D}/timings.json").read()).replace("__DATA__", open(f"{D}/data.json").read())
open(f"{D}/build.html", "w").write(html)
TOTAL = json.load(open(f"{D}/timings.json"))["total"]
FPS = 30


def music(path_voice, out_wav):
    import soundfile as sf
    v, sr = sf.read(path_voice)
    n = len(v)
    t = np.arange(n) / sr
    # light pluck arpeggio over I-V-vi-IV, 100 bpm eighths
    prog = [[261.63, 329.63, 392.0], [196.0, 246.94, 293.66], [220.0, 261.63, 329.63], [174.61, 220.0, 261.63]]
    m = np.zeros(n)
    step = 60 / 100 / 2
    k = 0
    while k * step < n / sr:
        chord = prog[(k // 8) % 4]
        f = chord[k % 3] * (2 if k % 4 == 3 else 1)
        i0 = int(k * step * sr)
        L = int(0.35 * sr)
        tt = np.arange(L) / sr
        note = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 9) + 0.3 * np.sin(2 * np.pi * 2 * f * tt) * np.exp(-tt * 14)
        j = min(n, i0 + L)
        m[i0:j] += note[: j - i0]
        if k % 8 == 0:  # bass
            Lb = int(1.2 * sr); tb = np.arange(Lb) / sr
            b = np.sin(2 * np.pi * chord[0] / 2 * tb) * np.exp(-tb * 2.5)
            jb = min(n, i0 + Lb); m[i0:jb] += 0.8 * b[: jb - i0]
        k += 1
    m /= np.max(np.abs(m))
    # duck under voice
    env = np.convolve(np.abs(v), np.ones(int(0.15 * sr)) / int(0.15 * sr), mode="same")
    duck = np.where(env > 0.01, 0.10, 0.22)
    duck = np.convolve(duck, np.ones(int(0.2 * sr)) / int(0.2 * sr), mode="same")
    # whooshes at scene cuts
    wh = np.zeros(n)
    for sc in json.load(open(f"{D}/timings.json"))["scenes"][1:]:
        i0 = int((sc["start"] - 0.25) * sr); L = int(0.35 * sr)
        noise = np.random.default_rng(1).standard_normal(L) * np.sin(np.linspace(0, np.pi, L)) ** 2
        noise = np.convolve(noise, np.ones(30) / 30, mode="same")
        j = min(n, i0 + L); wh[i0:j] += 0.5 * noise[: j - i0]
    mix = v * 1.0 + m * duck + wh * 0.6
    mix = mix / max(1e-9, np.max(np.abs(mix))) * 0.95
    sf.write(out_wav, mix, sr)


with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox"], executable_path=os.environ.get("CHROME_PATH") or None)  # CHROME_PATH: Chrome propio (opcional)
    pg = b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
    pg.goto(f"file://{D}/build.html")
    pg.wait_for_timeout(500)
    if sys.argv[1] == "preview":
        for ts in sys.argv[2].split(","):
            pg.evaluate(f"renderFrame({float(ts)})")
            pg.screenshot(path=f"{D}/prev_{ts}.jpg", type="jpeg", quality=85)
    else:
        out = sys.argv[2]
        vid = out + ".video.mp4"
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS),
                               "-c:v", "mjpeg", "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                               "-pix_fmt", "yuv420p", vid], stdin=subprocess.PIPE)
        n = int(round(TOTAL * FPS))
        for i in range(n):
            pg.evaluate(f"renderFrame({i / FPS})")
            ff.stdin.write(pg.screenshot(type="jpeg", quality=92))
        ff.stdin.close()
        assert ff.wait() == 0
        music(f"{D}/voice.wav", f"{D}/mix.wav")
        tmp = out + ".part.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", vid, "-i", f"{D}/mix.wav", "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", tmp], check=True)
        os.replace(tmp, out); os.remove(vid)
        print("ok", out, n, "frames")
    b.close()
