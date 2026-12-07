"""Renderiza un video animado a partir de su carpeta.

  python3 motor/render.py videos/<slug> preview 2.5,12     cuadros sueltos -> videos/<slug>/preview/
  python3 motor/render.py videos/<slug> render              video completo -> videos/<slug>/video.mp4

Necesita en la carpeta: guion.json, timings.json + voice.wav (de motor/voz.py), datos.json y, si el video
tiene escenas propias, escenas.js. CHROME_PATH (opcional) apunta a un Chrome/Chromium propio.
"""
import os, sys, json, subprocess, hashlib
import numpy as np
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MOTOR = os.path.join(ROOT, "motor")
FPS = 30


def build_page(V):
    for f in ("guion.json", "timings.json"):
        if not os.path.exists(os.path.join(V, f)):
            sys.exit(f"Falta {f} en {V}" + (" (generalo con motor/voz.py)" if f == "timings.json" else ""))
    rd = lambda p, default=None: open(p, encoding="utf-8").read() if os.path.exists(p) else default
    datos = json.loads(rd(os.path.join(V, "datos.json"), "{}"))
    from datos import ALIAS  # alias de fuentes (pib_pc -> owid:...)
    datos["alias"] = ALIAS
    html = rd(os.path.join(MOTOR, "pagina.html"))
    for k, v in {"__TIMINGS__": rd(os.path.join(V, "timings.json")), "__DATA__": json.dumps(datos, ensure_ascii=False),
                 "__GUION__": rd(os.path.join(V, "guion.json")), "__PAISES__": rd(os.path.join(MOTOR, "paises.json")),
                 "__MOTOR__": rd(os.path.join(MOTOR, "motor.js")), "__ESCENAS__": rd(os.path.join(MOTOR, "escenas.js")),
                 "__ESCENAS_VIDEO__": rd(os.path.join(V, "escenas.js"), "// sin escenas propias")}.items():
        html = html.replace(k, v)
    out = os.path.join(V, "build.html")
    open(out, "w", encoding="utf-8").write(html)
    return out


# ---------- música sintetizada: cambia con cada video ----------
PROGRESIONES = {   # acordes (frecuencias en Hz)
    "alegre": [[261.63, 329.63, 392.0], [196.0, 246.94, 293.66], [220.0, 261.63, 329.63], [174.61, 220.0, 261.63]],   # I-V-vi-IV
    "epica": [[220.0, 261.63, 329.63], [174.61, 220.0, 261.63], [261.63, 329.63, 392.0], [196.0, 246.94, 293.66]],    # vi-IV-I-V
    "tensa": [[220.0, 261.63, 329.63], [174.61, 220.0, 261.63], [196.0, 246.94, 293.66], [164.81, 207.65, 246.94]],   # i-VI-VII-V
    "curiosa": [[293.66, 349.23, 440.0], [261.63, 329.63, 392.0], [233.08, 293.66, 349.23], [261.63, 329.63, 392.0]],  # i-VII-VI-VII (dórico)
}


def music(path_voice, out_wav, scenes, cfg, seed):
    import soundfile as sf
    v, sr = sf.read(path_voice)
    if v.ndim > 1:
        v = v.mean(1)
    n = len(v)
    rng = np.random.default_rng(seed)
    animo = cfg.get("animo") or list(PROGRESIONES)[seed % len(PROGRESIONES)]
    prog_ = PROGRESIONES[animo]
    bpm = cfg.get("tempo") or int(rng.integers(92, 116))
    brillo = cfg.get("brillo", float(rng.uniform(0.15, 0.45)))      # peso del armónico
    patron = [0, 1, 2, 1] if rng.random() < .5 else [0, 1, 2, 3]   # forma del arpegio
    m = np.zeros(n)
    step = 60 / bpm / 2
    k = 0
    while k * step < n / sr:
        chord = prog_[(k // 8) % 4]
        idx = patron[k % 4]
        f = chord[idx % 3] * (2 if idx == 3 else 1)
        i0 = int(k * step * sr)
        L = int(0.35 * sr)
        tt = np.arange(L) / sr
        note = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 9) + brillo * np.sin(2 * np.pi * 2 * f * tt) * np.exp(-tt * 14)
        j = min(n, i0 + L)
        m[i0:j] += note[: j - i0]
        if k % 8 == 0:  # bajo
            Lb = int(1.2 * sr); tb = np.arange(Lb) / sr
            b = np.sin(2 * np.pi * chord[0] / 2 * tb) * np.exp(-tb * 2.5)
            jb = min(n, i0 + Lb); m[i0:jb] += 0.8 * b[: jb - i0]
        k += 1
    m /= np.max(np.abs(m))
    # baja debajo de la voz
    env = np.convolve(np.abs(v), np.ones(int(0.15 * sr)) / int(0.15 * sr), mode="same")
    duck = np.where(env > 0.01, 0.10, 0.22)
    duck = np.convolve(duck, np.ones(int(0.2 * sr)) / int(0.2 * sr), mode="same")
    # whoosh en cada corte
    wh = np.zeros(n)
    for sc in scenes[1:]:
        i0 = int((sc["start"] - 0.25) * sr); L = int(0.35 * sr)
        noise = np.random.default_rng(1).standard_normal(L) * np.sin(np.linspace(0, np.pi, L)) ** 2
        noise = np.convolve(noise, np.ones(30) / 30, mode="same")
        j = min(n, i0 + L); wh[i0:j] += 0.5 * noise[: j - i0]
    mix = v * 1.0 + m * duck + wh * 0.6
    mix = mix / max(1e-9, np.max(np.abs(mix))) * 0.95
    sf.write(out_wav, mix, sr)
    return {"animo": animo, "tempo": bpm}


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    V, cmd = os.path.abspath(sys.argv[1]), sys.argv[2]
    sys.path.insert(0, MOTOR)
    page = build_page(V)
    tim = json.load(open(os.path.join(V, "timings.json")))
    guion = json.load(open(os.path.join(V, "guion.json")))
    errors = []
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--no-sandbox"], executable_path=os.environ.get("CHROME_PATH") or None)
        pg = b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
        pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.goto(f"file://{page}")
        pg.wait_for_timeout(500)
        if errors:
            sys.exit("Error en la página: " + errors[0])
        if cmd == "preview":
            os.makedirs(os.path.join(V, "preview"), exist_ok=True)
            for ts in sys.argv[3].split(","):
                pg.evaluate(f"renderFrame({float(ts)})")
                pg.screenshot(path=os.path.join(V, "preview", f"{ts}.jpg"), type="jpeg", quality=85)
            print("ok", os.path.join(V, "preview"))
        elif cmd == "render":
            out = os.path.join(V, "video.mp4")
            vid = out + ".video.mp4"
            ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS),
                                   "-c:v", "mjpeg", "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                                   "-pix_fmt", "yuv420p", vid], stdin=subprocess.PIPE)
            n = int(round(tim["total"] * FPS))
            for i in range(n):
                pg.evaluate(f"renderFrame({i / FPS})")
                ff.stdin.write(pg.screenshot(type="jpeg", quality=92))
                if errors:
                    sys.exit(f"Error en la página en t={i / FPS:.2f}s: " + errors[0])
            ff.stdin.close()
            assert ff.wait() == 0
            seed = int(hashlib.md5(os.path.basename(V).encode()).hexdigest(), 16) % 10000
            mix = os.path.join(V, "mix.wav")
            info = music(os.path.join(V, "voice.wav"), mix, tim["scenes"], guion.get("musica", {}), seed)
            tmp = out + ".part.mp4"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", vid, "-i", mix, "-map", "0:v", "-map", "1:a",
                            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", tmp], check=True)
            os.replace(tmp, out); os.remove(vid); os.remove(mix)
            print(f"ok {out} ({n} cuadros, música {info['animo']} a {info['tempo']} bpm)")
        b.close()


if __name__ == "__main__":
    main()
