"""Generate narration per scene with Kokoro; write voice.wav + timings.json."""
import os as _os
ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

VOICE, SPEED, GAP = "em_alex", 1.12, 0.30
SCENES = [
    ("hook", "En mil novecientos setenta, un venezolano promedio era más rico que un español."),
    ("petroleo", "¿El secreto? Petróleo. Venezuela le vendía petróleo al mundo, y cada barril era plata que entraba."),
    ("grafico", "Pero en mil novecientos ochenta y tres, España la pasó. Y nunca más la volvió a alcanzar."),
    ("europa", "España entró a la Comunidad Europea en mil novecientos ochenta y seis, y su economía siguió creciendo."),
    ("caida", "Venezuela dependía del petróleo para casi todo lo que exportaba. Y desde el dos mil trece, el ingreso por persona cayó un setenta y uno por ciento."),
    ("final", "Hoy, un español promedio es seis veces más rico. ¿Cómo pudo pasar algo así? Te leo en los comentarios."),
]
# on-screen captions (digits instead of words)
CAPTIONS = {
    "hook": "En 1970, un venezolano promedio era más rico que un español.",
    "petroleo": "¿El secreto? Petróleo. Venezuela le vendía petróleo al mundo, y cada barril era plata que entraba.",
    "grafico": "Pero en 1983, España la pasó. Y nunca más la volvió a alcanzar.",
    "europa": "España entró a la Comunidad Europea en 1986, y su economía siguió creciendo.",
    "caida": "Venezuela dependía del petróleo para casi todo lo que exportaba. Y desde 2013, el ingreso por persona cayó un 71%.",
    "final": "Hoy, un español promedio es 6 veces más rico. ¿Cómo pudo pasar algo así? Te leo en los comentarios.",
}

k = Kokoro(_os.path.join(ROOT,"tts","kokoro-v1.0.onnx"), _os.path.join(ROOT,"tts","voices-v1.0.bin"))
lead_in = 0.35
chunks, timings, t = [], [], lead_in
sr = 24000
chunks.append(np.zeros(int(sr * lead_in), dtype=np.float32))
for key, text in SCENES:
    s, sr = k.create(text, voice=VOICE, speed=SPEED, lang="es")
    # trim silence at edges
    idx = np.where(np.abs(s) > 0.01)[0]
    s = s[max(0, idx[0] - 200): idx[-1] + 400]
    d = len(s) / sr
    timings.append({"key": key, "start": round(t, 3), "speech": round(d, 3), "caption": CAPTIONS[key]})
    chunks += [s.astype(np.float32), np.zeros(int(sr * GAP), dtype=np.float32)]
    t += d + GAP
tail = 1.6
chunks.append(np.zeros(int(sr * tail), dtype=np.float32))
total = t + tail
for i, tm in enumerate(timings):
    tm["end"] = round(timings[i + 1]["start"] if i + 1 < len(timings) else total, 3)
sf.write(_os.path.join(ROOT,"cartoon","voice.wav"), np.concatenate(chunks), sr)
json.dump({"total": round(total, 3), "scenes": timings}, open(_os.path.join(ROOT,"cartoon","timings.json"), "w"),
          ensure_ascii=False, indent=1)
print(json.dumps(timings, ensure_ascii=False, indent=1), total)
