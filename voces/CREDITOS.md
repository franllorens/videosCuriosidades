# Voces de referencia

**Voz del canal: `co_h1.wav`.** Las demás quedan como alternativas.

Chatterbox clona el timbre y el acento de un clip corto (10–15 s) de voz limpia.
Todas las referencias tienen que ser de **dominio público** o con permiso explícito para uso comercial.

| Archivo | Origen | Licencia |
|---|---|---|
| `pineda.wav` | Mario Pineda, *Veleidosa* (José Peón y Contreras), LibriVox — archive.org/details/veleidosa_2409_librivox | Dominio público |
| `co_h1.wav` | Hablante masculino 3349 del *Crowdsourced high-quality Colombian Spanish speech data set* de Google (OpenSLR 72; Guevara-Rukoz et al., LREC 2020), vía huggingface.co/datasets/ylacombe/google-colombian-spanish | CC BY-SA 4.0 (requiere atribución) |
| `tux.wav` | Tux, *Historia verdadera de la conquista de la Nueva España* (Bernal Díaz del Castillo), LibriVox — archive.org/details/historiaverdaderadelaconquista_1711_librivox | Dominio público |

Para sumar una voz: un WAV mono de 10–15 s, sin música ni ruido, frases completas, en `voces/<nombre>.wav`,
y usarla con `python3 cartoon/tts.py <nombre>`. La mejor opción a largo plazo es grabar un locutor propio
(con su permiso por escrito): así la voz del canal es única.

## Atribución para la descripción de YouTube (voces colombianas, CC BY-SA 4.0)

> Voz generada con Chatterbox (Resemble AI) a partir de grabaciones del "Crowdsourced high-quality Colombian
> Spanish speech data set" de Google (OpenSLR 72), licencia CC BY-SA 4.0.

Hay más hablantes en el mismo dataset (17 hombres y 16 mujeres por archivo): para probar otro, sacar 3–4
frases largas del mismo `speaker_id`, unirlas con 0,25 s de silencio (12–15 s en total) y guardarlas en `voces/`.
