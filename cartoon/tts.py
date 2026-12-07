"""Narración 100 % local y gratis: Chatterbox Multilingual (Resemble AI, licencia MIT) clona la voz
de referencia y Whisper (faster-whisper) verifica lo dicho y da los tiempos por palabra para los subtítulos.
Escribe cartoon/voice.wav + cartoon/timings.json.

Uso: python3 tts.py [voz]      voz = nombre de archivo en voces/ (por defecto: pineda)
Corre en CPU (~4-5 s de cómputo por segundo de audio); con GPU NVIDIA usa cuda solo.
"""
import os as _os
ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import sys, json, re, difflib, unicodedata
import numpy as np, soundfile as sf, torch, librosa
from num2words import num2words

VOICE = sys.argv[1] if len(sys.argv) > 1 else "pineda"
REF = _os.path.join(ROOT, "voces", f"{VOICE}.wav")
GAP, LEAD_IN, TAIL = 0.30, 0.35, 1.6
EXAGGERATION, CFG = 0.55, 0.45   # más expresivo y algo más ágil que el default (0.5 / 0.5)
MIN_MATCH, TRIES = 0.88, 4       # parecido mínimo guion vs. transcripción, reintentos por escena

SCENES = [
    ("hook", "En mil novecientos setenta, un venezolano promedio era más rico que un español."),
    ("petroleo", "¿El secreto? Petróleo. Venezuela le vendía petróleo al mundo, y cada barril era plata que entraba."),
    ("grafico", "Pero en mil novecientos ochenta y tres, España la pasó. Y nunca más la volvió a alcanzar."),
    ("europa", "España entró a la Comunidad Europea en mil novecientos ochenta y seis, y su economía siguió creciendo."),
    ("caida", "Venezuela dependía del petróleo para casi todo lo que exportaba. Y desde el dos mil trece, el ingreso por persona cayó un setenta y uno por ciento."),
    ("final", "Hoy, un español promedio es seis veces más rico. ¿Cómo pudo pasar algo así? Te leo en los comentarios."),
]
# subtítulos en pantalla (con cifras en vez de palabras)
CAPTIONS = {
    "hook": "En 1970, un venezolano promedio era más rico que un español.",
    "petroleo": "¿El secreto? Petróleo. Venezuela le vendía petróleo al mundo, y cada barril era plata que entraba.",
    "grafico": "Pero en 1983, España la pasó. Y nunca más la volvió a alcanzar.",
    "europa": "España entró a la Comunidad Europea en 1986, y su economía siguió creciendo.",
    "caida": "Venezuela dependía del petróleo para casi todo lo que exportaba. Y desde 2013, el ingreso por persona cayó un 71%.",
    "final": "Hoy, un español promedio es 6 veces más rico. ¿Cómo pudo pasar algo así? Te leo en los comentarios.",
}


# ---------- texto -> palabras habladas normalizadas ----------
def spoken_tokens(text):
    text = re.sub(r"(\d+(?:[.,]\d+)?)\s*%", r"\1 por ciento", text)
    text = re.sub(r"\d+(?:[.,]\d+)?", lambda m: " " + num2words(float(m.group().replace(",", ".")) if re.search(r"[.,]", m.group()) else int(m.group()), lang="es") + " ", text)
    text = text.lower()
    text = "".join(c for c in unicodedata.normalize("NFD", text) if unicodedata.category(c) != "Mn")
    return re.findall(r"[a-zñ]+", text)


def caption_chunks(caption):
    """Mismo corte que usaba scene.html: >16 caracteres o puntuación."""
    chunks, cur = [], []
    for w in caption.split(" "):
        cur.append(w)
        if len(" ".join(cur)) > 16 or re.search(r"[.?!,]$", w):
            chunks.append(" ".join(cur)); cur = []
    if cur:
        chunks.append(" ".join(cur))
    return chunks


# ---------- modelos ----------
dev = "cuda" if torch.cuda.is_available() else "cpu"
torch.set_num_threads(max(1, _os.cpu_count() or 1))
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
from faster_whisper import WhisperModel
tts = ChatterboxMultilingualTTS.from_pretrained(device=dev)
tts.prepare_conditionals(REF, exaggeration=EXAGGERATION)
asr = WhisperModel("small", device=dev, compute_type="int8" if dev == "cpu" else "float16")
SR = tts.sr


def transcribe(s):
    segs, _ = asr.transcribe(librosa.resample(s, orig_sr=SR, target_sr=16000), language="es", word_timestamps=True)
    words = []  # (token, start, end) con números expandidos y tiempo repartido
    for seg in segs:
        for w in seg.words:
            toks = spoken_tokens(w.word)
            for k, tk in enumerate(toks):
                a = w.start + (w.end - w.start) * k / len(toks)
                words.append((tk, a, a + (w.end - w.start) / len(toks)))
    return words


def say(key, text):
    target = spoken_tokens(text)
    best = None
    for attempt in range(TRIES):
        torch.manual_seed(1234 + attempt)
        s = tts.generate(text, language_id="es", exaggeration=EXAGGERATION, cfg_weight=CFG).squeeze(0).cpu().numpy()
        idx = np.where(np.abs(s) > 0.01)[0]
        s = s[max(0, idx[0] - 200): idx[-1] + 1200]
        words = transcribe(s)
        score = difflib.SequenceMatcher(a=target, b=[w[0] for w in words], autojunk=False).ratio()
        print(f"  {key} intento {attempt + 1}: {len(s) / SR:.1f}s, coincide {score:.0%}", flush=True)
        if best is None or score > best[0]:
            best = (score, s, words)
        if score >= MIN_MATCH:
            break
    if best[0] < MIN_MATCH:
        print(f"  AVISO: {key} quedó en {best[0]:.0%}; revisar a oído", flush=True)
    return best


def timed_captions(caption, words, offset, speech):
    """Ubica cada trozo de subtítulo en el tiempo real en que se dice."""
    chunks = caption_chunks(caption)
    cap_tok, bounds = [], []
    for c in chunks:
        cap_tok += spoken_tokens(c); bounds.append(len(cap_tok))
    sm = difflib.SequenceMatcher(a=cap_tok, b=[w[0] for w in words], autojunk=False)
    amap = {}
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            amap[blk.a + k] = blk.b + k
    anchors = sorted(amap)

    def end_time(i):  # fin del token i del subtítulo
        if i in amap:
            return words[amap[i]][2]
        before = [a for a in anchors if a < i]; after = [a for a in anchors if a > i]
        t0 = words[amap[before[-1]]][2] if before else 0.0
        t1 = words[amap[after[0]]][1] if after else speech
        i0 = before[-1] if before else -1; i1 = after[0] if after else len(cap_tok)
        return t0 + (t1 - t0) * (i - i0) / (i1 - i0)

    out, t = [], offset
    for c, b in zip(chunks, bounds):
        e = offset + min(speech, end_time(b - 1))
        out.append({"text": c, "a": round(t, 3), "b": round(max(e, t + 0.25), 3)})
        t = out[-1]["b"]
    return out


chunks, timings, t = [np.zeros(int(SR * LEAD_IN), dtype=np.float32)], [], LEAD_IN
for key, text in SCENES:
    score, s, words = say(key, text)
    d = len(s) / SR
    timings.append({"key": key, "start": round(t, 3), "speech": round(d, 3), "caption": CAPTIONS[key],
                    "match": round(score, 3), "caps": timed_captions(CAPTIONS[key], words, t, d)})
    chunks += [s.astype(np.float32), np.zeros(int(SR * GAP), dtype=np.float32)]
    t += d + GAP
chunks.append(np.zeros(int(SR * TAIL), dtype=np.float32))
total = t + TAIL
for i, tm in enumerate(timings):
    tm["end"] = round(timings[i + 1]["start"] if i + 1 < len(timings) else total, 3)
voice = np.concatenate(chunks)
voice = voice / max(1e-9, np.max(np.abs(voice))) * 0.9
sf.write(_os.path.join(ROOT, "cartoon", "voice.wav"), voice, SR)
json.dump({"total": round(total, 3), "voice": VOICE, "scenes": timings},
          open(_os.path.join(ROOT, "cartoon", "timings.json"), "w"), ensure_ascii=False, indent=1)
print(f"listo: {total:.1f}s, voz {VOICE}")
