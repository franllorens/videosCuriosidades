"""Narración 100 % local y gratis.

Chatterbox Multilingual (Resemble AI, licencia MIT) clona la voz de referencia; Whisper (faster-whisper)
verifica que se dijo el guion y da el tiempo de cada palabra. Las escenas se generan agrupadas en "tomas"
(varias escenas seguidas en una sola generación) para que la entonación y las pausas fluyan entre cortes;
el corte de cada escena y los subtítulos se ubican después con los tiempos de Whisper.
Después se rearman las pausas según la puntuación del guion; eso también borra ruidos o balbuceos que el
modelo a veces mete entre frases. Cada recorte se verifica con Whisper y se descarta si tapa una palabra.

Entrada: videos/<slug>/guion.json. Salida: videos/<slug>/voice.wav + videos/<slug>/timings.json.
Uso: python3 motor/voz.py videos/<slug> [voz]      voz = archivo en voces/ (por defecto: co_h1, la voz del canal)
CPU: ~4-5 s de cómputo por segundo de audio. Con GPU NVIDIA usa CUDA solo.

Consejos de guion (para que suene fluido):
- Frases cortas, como se habla. Una idea por frase.
- La puntuación manda las pausas: coma = respiro, punto = pausa, "..." = suspenso, "?" = cambio de tono.
- Números escritos en palabras en "voz" ("mil novecientos setenta"); en "texto" (pantalla) van en cifras.
- Vocabulario neutro (dinero, no plata/lana/pasta).
"""
import os as _os
ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import sys, json, re, difflib, unicodedata
import numpy as np, soundfile as sf
from num2words import num2words

VIDEO = _os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else None
VOICE = sys.argv[2] if len(sys.argv) > 2 else "co_h1"
GUION = _os.path.join(VIDEO, "guion.json") if VIDEO else None
REF = _os.path.join(ROOT, "voces", f"{VOICE}.wav")
LEAD_IN, TAIL, TAKE_GAP = 0.35, 1.6, 0.45
EXAGGERATION, CFG = 0.6, 0.4     # algo más expresivo y ágil que el default (0.5 / 0.5)
MIN_MATCH, TRIES = 0.9, 4        # parecido mínimo guion vs. transcripción, reintentos por toma
SCENE_LEAD = 0.15                # scene.html cambia de escena 0,15 s antes de la primera palabra


# ---------- texto -> palabras habladas normalizadas ----------
def _num(m):
    g = m.group()
    v = float(g.replace(",", ".")) if re.search(r"[.,]", g) else int(g)
    return " " + num2words(v, lang="es") + " "


def spoken_tokens(text):
    text = re.sub(r"(\d+(?:[.,]\d+)?)\s*%", r"\1 por ciento", text)
    text = re.sub(r"\d+(?:[.,]\d+)?", _num, text).lower()
    text = "".join(c for c in unicodedata.normalize("NFD", text) if unicodedata.category(c) != "Mn")
    return re.findall(r"[a-zñ]+", text)


def tokens_with_punct(text):
    """Como spoken_tokens, pero cada token lleva la puntuación que lo sigue en el guion."""
    out = []
    for w in text.split():
        toks = spoken_tokens(w)
        m = re.search(r"(\.\.\.|…|[.?!:;,])\W*$", w)
        out += [(t, m.group(1) if m and k == len(toks) - 1 else "") for k, t in enumerate(toks)]
    return out


def caption_chunks(caption):
    """Trozos de subtítulo: se corta al pasar 16 caracteres o en puntuación."""
    chunks, cur = [], []
    for w in caption.split(" "):
        cur.append(w)
        if len(" ".join(cur)) > 16 or re.search(r"[.?!,:]$", w):
            chunks.append(" ".join(cur)); cur = []
    if cur:
        chunks.append(" ".join(cur))
    # no dejar una palabra corta sola ("así?"): se pega al trozo anterior si entra en pantalla
    merged = []
    for c in chunks:
        if merged and len(c) <= 7 and " " not in c and not re.search(r"[.?!,:]$", merged[-1]) and len(merged[-1]) + len(c) < 28:
            merged[-1] += " " + c
        else:
            merged.append(c)
    return merged


def align(tokens, words, t0=0.0, t1=None):
    """Para cada token devuelve (inicio, fin) en segundos según las palabras de Whisper.
    Los tokens que Whisper no reconoció se interpolan entre los vecinos reconocidos."""
    if t1 is None:
        t1 = words[-1][2] if words else t0
    sm = difflib.SequenceMatcher(a=tokens, b=[w[0] for w in words], autojunk=False)
    amap = {}
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            amap[blk.a + k] = words[blk.b + k][1:3]
    known = sorted(amap)
    out = []
    for i in range(len(tokens)):
        if i in amap:
            out.append(amap[i]); continue
        before = [a for a in known if a < i]; after = [a for a in known if a > i]
        ta, ia = (amap[before[-1]][1], before[-1]) if before else (t0, -1)
        tb, ib = (amap[after[0]][0], after[0]) if after else (t1, len(tokens))
        step = (tb - ta) / (ib - ia)
        out.append((ta + step * (i - ia - 1), ta + step * (i - ia)))
    return out, sm.ratio()


# ---------- modelos ----------
def load_models():
    global tts, asr, SR
    import torch
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    from faster_whisper import WhisperModel
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    torch.set_num_threads(max(1, _os.cpu_count() or 1))
    tts = ChatterboxMultilingualTTS.from_pretrained(device=dev)
    tts.prepare_conditionals(REF, exaggeration=EXAGGERATION)
    asr = WhisperModel("small", device=dev, compute_type="int8" if dev == "cpu" else "float16")
    SR = tts.sr


def transcribe(s):
    import librosa
    segs, _ = asr.transcribe(librosa.resample(s, orig_sr=SR, target_sr=16000), language="es", word_timestamps=True)
    words = []  # (token, inicio, fin, puntuación tras el token), con números expandidos y el tiempo repartido
    for seg in segs:
        for w in seg.words:
            toks = spoken_tokens(w.word)
            punct = re.search(r"(\.\.\.|…|[.?!:;,])\W*$", w.word.strip())
            for k, tk in enumerate(toks):
                dur = (w.end - w.start) / len(toks)
                last = k == len(toks) - 1
                words.append((tk, w.start + dur * k, w.start + dur * (k + 1), punct.group(1) if punct and last else ""))
    return words


# pausa (s) después de cada signo; también borra ruidos o balbuceos que el modelo mete entre frases
PAUSE = {"...": 0.6, "…": 0.6, ".": 0.42, "?": 0.45, "!": 0.42, ":": 0.35, ";": 0.3, ",": 0.22, "": 0.12}
KEEP = 0.1   # margen de audio que se conserva al final/inicio de cada palabra


def voiced_edge(s, t0, t1, forward, thr=0.03, win=0.03, quiet=0.12):
    """Recorre [t0, t1] y devuelve dónde se apaga (forward) o arranca (backward) el sonido.
    Exige `quiet` segundos seguidos de silencio: el cierre de una t, p o k (~50 ms) no cuenta como final."""
    n = int(win * SR)
    peak = max(1e-6, float(np.max(np.abs(s))))
    rms = lambda t: np.sqrt(np.mean(s[max(0, int(t * SR)):max(0, int(t * SR)) + n] ** 2)) / peak if int(t * SR) + n <= len(s) else 0.0
    need = int(round(quiet / win))
    rng = np.arange(t0, t1, win) if forward else np.arange(t1 - win, t0 - win, -win)
    run = 0
    for t in rng:
        run = run + 1 if rms(t) < thr else 0
        if run >= need:
            return float(t - (need - 1) * win) if forward else float(t + need * win)
    return float(t1 if forward else t0)


# palabras de números: Whisper ubica mal sus tiempos, así que no se recortan pausas pegadas a ellas
NUM_WORDS = set(spoken_tokens(" ".join(num2words(i, lang="es") for i in list(range(0, 101)) + [200, 300, 400, 500, 600, 700, 800, 900, 1000, 10 ** 6, 2 * 10 ** 6]))) - {"y"}


def quietest(s, t0, t1, win=0.03):
    """Centro de la ventana de 30 ms con menos energía dentro de [t0, t1]."""
    n = int(win * SR)
    ts = np.arange(max(0.0, t0), max(t0 + win, t1), win / 2)
    e = [float(np.mean(s[int(t * SR):int(t * SR) + n] ** 2)) if int(t * SR) + n <= len(s) else 1e9 for t in ts]
    return float(ts[int(np.argmin(e))] + win / 2)


SIL_THR, SIL_MIN = 0.03, 0.07   # silencio = energía < 3 % de la voz normal, durante al menos 70 ms


def _frames(s, hop=0.01):
    n = int(hop * SR)
    fr = np.sqrt(np.add.reduceat(s[: len(s) // n * n] ** 2, np.arange(0, len(s) // n * n, n)) / n)
    return fr / max(1e-9, float(np.percentile(fr, 95))), hop


def silent_runs(s, t0, t1, min_len=SIL_MIN):
    """Tramos de silencio real (no el cierre de una t o una p dentro de una palabra) entre t0 y t1."""
    fr, hop = _frames(s)
    i0, i1 = max(0, int(t0 / hop)), min(len(fr), int(t1 / hop))
    runs, start = [], None
    for i in range(i0, i1 + 1):
        quiet = i < i1 and fr[i] < SIL_THR
        if quiet and start is None:
            start = i
        elif not quiet and start is not None:
            if (i - start) * hop >= min_len:
                runs.append((start * hop, i * hop))
            start = None
    return runs


def is_silent(s, t, half=0.02):
    fr, hop = _frames(s)
    a, b = max(0, int((t - half) / hop)), min(len(fr), int((t + half) / hop) + 1)
    return a < b and float(fr[a:b].max()) < SIL_THR


def clean_split(s, t, before, after, span=2.5):
    """¿Cortar el audio en t deja palabras enteras? Whisper escucha por separado lo de antes y lo de después:
    lo de antes tiene que terminar en `before` y lo de después empezar con `after`. Así se detecta un corte
    adentro de una palabra aunque caiga en un silencio (el cierre de la p en "des|pués" dura más de 70 ms)."""
    pad = np.zeros(SR // 2, np.float32)
    b = [w[0] for w in transcribe(np.concatenate([pad, s[int(max(0, t - span) * SR):int(t * SR)], pad]))]
    a = [w[0] for w in transcribe(np.concatenate([pad, s[int(t * SR):int((t + span) * SR)], pad]))]
    return (before is None or (b and b[-1] == before)) and (after is None or (a and a[0] == after))


def plan_pauses(s, words):
    """Lista de cambios de pausa: ("cut", a, b, silencio) reemplaza [a, b] por silencio; ("add", t, dur) inserta."""
    ops = []
    for w, nxt in zip(words, words[1:]):
        gap, target = nxt[1] - w[2], PAUSE.get(w[3], 0.12)
        if gap > 1.0:
            # hueco largo = casi siempre ruido o balbuceo del modelo pegado a la palabra: cortar en el punto
            # más silencioso junto a cada palabra
            a = quietest(s, w[2] - 0.15, w[2] + 0.25) + 0.03
            b = quietest(s, nxt[1] - 0.3, nxt[1] + 0.05) - 0.03
            # solo si los dos bordes caen en silencio de verdad: si no, el corte se come parte de una palabra
            if b - a > 0.05 and is_silent(s, a) and is_silent(s, b) and clean_split(s, a, w[0], None) and clean_split(s, b, None, nxt[0]):
                ops.append(("cut", a, b, target))
        elif gap > max(target, 2 * KEEP) + 0.08 and w[0] not in NUM_WORDS and nxt[0] not in NUM_WORDS:
            # cortar donde de verdad termina/empieza el sonido (Whisper suele marcar el fin de palabra antes de tiempo)
            a = voiced_edge(s, w[2], min(nxt[1], w[2] + 0.45), forward=True) + KEEP
            b = voiced_edge(s, max(a, nxt[1] - 0.3), nxt[1], forward=False) - KEEP
            if b - a > 0.05 and is_silent(s, a) and is_silent(s, b) and clean_split(s, a, w[0], None) and clean_split(s, b, None, nxt[0]):
                ops.append(("cut", a, b, max(0.0, target - 2 * KEEP)))
        elif w[3] in (".", "?", "!", ":", "...", "…") and gap < target - 0.08:
            # pausa corta para el signo: se estira en el medio del silencio más largo entre las dos palabras.
            # Whisper ubica mal los finales de palabra, así que solo vale un silencio real de 70 ms o más;
            # si no lo hay, no se toca (insertar en el cierre de una t, como en "Argenti|na", suena trabado)
            # y además Whisper tiene que oír la palabra entera a cada lado del corte
            for a, b in sorted(silent_runs(s, w[2] - 0.15, nxt[1] + 0.25), key=lambda r: r[0] - r[1]):
                if clean_split(s, (a + b) / 2, w[0], nxt[0]):
                    ops.append(("add", (a + b) / 2, target - gap))
                    break
    return ops


def apply_pauses(s, ops):
    """Aplica los cambios y recorta los bordes de la toma."""
    n = int(0.02 * SR)
    fade_out, fade_in = np.linspace(1, 0, n, dtype=np.float32), np.linspace(0, 1, n, dtype=np.float32)
    pieces, cursor = [], 0
    for op in sorted(ops, key=lambda o: o[1]):
        if op[0] == "cut":
            a, b = int(op[1] * SR), int(op[2] * SR)
            pieces += [s[cursor:a - n], s[a - n:a] * fade_out, np.zeros(int(op[3] * SR), np.float32), s[b:b + n] * fade_in]
            cursor = b + n
        else:
            m = int(op[1] * SR)
            pieces += [s[cursor:m], np.zeros(int(op[2] * SR), np.float32)]
            cursor = m
    pieces.append(s[cursor:])
    return np.concatenate(pieces).astype(np.float32)


def trim_edges(s, words):
    a = max(0.0, words[0][1] - KEEP) if words else 0.0
    b = min(len(s) / SR, words[-1][2] + 0.3) if words else len(s) / SR
    return s[int(a * SR):int(b * SR)]


def stutters(words, target):
    """Trabas que Whisper llega a escuchar: un pedazo de palabra antes de la palabra entera ("ar argentina")
    o una palabra repetida que el guion no repite."""
    toks, out = [w[0] for w in words], []
    pares = set(zip(target, target[1:]))
    for a, b in zip(toks, toks[1:]):
        if (len(a) >= 2 and a != b and b.startswith(a) and a not in target) or (a == b and (a, a) not in pares):
            out.append(f"{a} {b}")
    return out


def broken_pauses(s, target, min_len=0.25, span=2.5):
    """Revisión final de una toma: en cada pausa larga, Whisper escucha por separado lo de antes y lo de después.
    Si de un lado queda un pedazo que no es una palabra del guion ("pues" de "des|pués"), la pausa partió una palabra."""
    vocab, out, pad = set(target), [], np.zeros(SR // 2, np.float32)
    for a, b in silent_runs(s, 0, len(s) / SR, min_len):
        t = (a + b) / 2
        bef = [w[0] for w in transcribe(np.concatenate([pad, s[int(max(0, t - span) * SR):int(t * SR)], pad]))]
        aft = [w[0] for w in transcribe(np.concatenate([pad, s[int(t * SR):int((t + span) * SR)], pad]))]
        bad = [x for x in (bef[-1:] + aft[:1]) if x not in vocab]
        if bad:
            out.append(f"{t:.1f}s: {' '.join(bef[-1:])} | {' '.join(aft[:1])}")
    return out


def take(text, label):
    import torch
    target = spoken_tokens(text)
    best = None
    for attempt in range(TRIES):
        torch.manual_seed(1234 + attempt)
        s = tts.generate(text, language_id="es", exaggeration=EXAGGERATION, cfg_weight=CFG).squeeze(0).cpu().numpy()
        words = transcribe(s)
        # las pausas salen de la puntuación del guion (Whisper casi no la detecta)
        tp = tokens_with_punct(text)
        sm = difflib.SequenceMatcher(a=[t for t, _ in tp], b=[w[0] for w in words], autojunk=False)
        words = [(w[0], w[1], w[2], "") for w in words]
        for blk in sm.get_matching_blocks():
            for k in range(blk.size):
                w = words[blk.b + k]; words[blk.b + k] = (w[0], w[1], w[2], tp[blk.a + k][1])
        score = difflib.SequenceMatcher(a=target, b=[w[0] for w in words], autojunk=False).ratio()
        # rearmar pausas y verificar de nuevo; si un recorte se come una palabra, se descarta solo ese recorte
        sim = lambda ws: difflib.SequenceMatcher(a=target, b=[w[0] for w in ws], autojunk=False).ratio()
        ops = plan_pauses(s, words)
        s2 = apply_pauses(s, ops); w2 = transcribe(s2)
        if ops and sim(w2) < score - 0.005:
            # sumar los cambios de a uno (los recortes más grandes primero) y quedarse solo con los que no tapan palabras
            kept, s2, w2 = [], s, words
            for op in sorted(ops, key=lambda o: -(o[2] - o[1]) if o[0] == "cut" else 0):
                ts = apply_pauses(s, kept + [op]); tw = transcribe(ts)
                if sim(tw) >= score - 0.005:
                    kept, s2, w2 = kept + [op], ts, tw
            print(f"  (pausas: apliqué {len(kept)} de {len(ops)} cambios; el resto tapaba palabras)", flush=True)
        s = trim_edges(s2, w2); words = transcribe(s); score = sim(words)
        st = stutters(words, target) + broken_pauses(s, target)
        print(f"  toma {label} intento {attempt + 1}: {len(s) / SR:.1f}s, coincide {score:.0%}"
              + (f", TRABA: {', '.join(st)}" if st else ""), flush=True)
        if st:
            score -= 0.2    # una toma trabada nunca gana: se prueba otra
        if best is None or score > best[0]:
            best = (score, s, words)
        if score >= MIN_MATCH:
            break
    if best[0] < MIN_MATCH:
        print(f"  AVISO: toma {label} quedó en {best[0]:.0%}; revisar a oído", flush=True)
    return best


def main():
    if not VIDEO:
        sys.exit(__doc__)
    g = json.load(open(GUION))
    scenes = {sc["key"]: sc for sc in g["escenas"]}
    order = [sc["key"] for sc in g["escenas"]]
    tomas = g.get("tomas") or [[k] for k in order]
    assert [k for tm in tomas for k in tm] == order, "las tomas tienen que cubrir las escenas en orden"
    load_models()

    audio, timings, t = [np.zeros(int(SR * LEAD_IN), np.float32)], [], LEAD_IN
    for ti, keys in enumerate(tomas):
        if ti:
            audio.append(np.zeros(int(SR * TAKE_GAP), np.float32)); t += TAKE_GAP
        text = " ".join(scenes[k]["voz"] for k in keys)
        score, s, words = take(text, "+".join(keys))
        dur = len(s) / SR
        # dónde empieza y termina cada escena dentro de la toma
        toks, ranges = [], []
        for k in keys:
            tk = spoken_tokens(scenes[k]["voz"]); ranges.append((len(toks), len(toks) + len(tk))); toks += tk
        tt, _ = align(toks, words, 0.0, dur)
        for k, (a, b) in zip(keys, ranges):
            sc = scenes[k]
            s0, s1 = tt[a][0], tt[b - 1][1]
            sw = [w for w in words if w[1] >= s0 - 0.05 and w[2] <= s1 + 0.05]
            # subtítulos con los tiempos reales
            chunks, ctoks, bounds = caption_chunks(sc["texto"]), [], []
            for c in chunks:
                ctoks += spoken_tokens(c); bounds.append(len(ctoks))
            ct, _ = align(ctoks, sw, s0, s1)
            caps, prev = [], t + s0
            for c, bd in zip(chunks, bounds):
                e = max(prev + 0.25, t + min(s1, ct[bd - 1][1]))
                caps.append({"text": c, "a": round(prev, 3), "b": round(e, 3)}); prev = e
            # marcas: momento en que se dice una palabra (para sincronizar animaciones)
            vt = tt[a:b]; vtok = toks[a:b]
            marks = {}
            for name, word in (sc.get("marcas") or {}).items():
                w = spoken_tokens(word)[0]
                if w in vtok:
                    marks[name] = round(t + vt[vtok.index(w)][0], 3)
                else:
                    print(f"  AVISO: marca '{name}' ('{word}') no está en la voz de {k}")
            timings.append({"key": k, "start": round(t + s0, 3), "speech": round(s1 - s0, 3),
                            "caption": sc["texto"], "caps": caps, "marks": marks, "match": round(score, 3)})
        audio.append(s.astype(np.float32)); t += dur
    audio.append(np.zeros(int(SR * TAIL), np.float32))
    total = t + TAIL
    for i, tm in enumerate(timings):
        tm["end"] = round(timings[i + 1]["start"] if i + 1 < len(timings) else total, 3)
    voice = np.concatenate(audio)
    voice = voice / max(1e-9, np.max(np.abs(voice))) * 0.9
    sf.write(_os.path.join(VIDEO, "voice.wav"), voice, SR)
    json.dump({"total": round(total, 3), "voice": VOICE, "scenes": timings},
              open(_os.path.join(VIDEO, "timings.json"), "w"), ensure_ascii=False, indent=1)
    print(f"listo: {total:.1f}s, voz {VOICE}")


if __name__ == "__main__":
    main()
