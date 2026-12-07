# Voces de referencia

Chatterbox clona el timbre y el acento de un clip corto (10–15 s) de voz limpia.
Todas las referencias tienen que ser de **dominio público** o con permiso explícito para uso comercial.

| Archivo | Origen | Licencia |
|---|---|---|
| `pineda.wav` | Mario Pineda, *Veleidosa* (José Peón y Contreras), LibriVox — archive.org/details/veleidosa_2409_librivox | Dominio público |
| `tux.wav` | Tux, *Historia verdadera de la conquista de la Nueva España* (Bernal Díaz del Castillo), LibriVox — archive.org/details/historiaverdaderadelaconquista_1711_librivox | Dominio público |

Para sumar una voz: un WAV mono de 10–15 s, sin música ni ruido, frases completas, en `voces/<nombre>.wav`,
y usarla con `python3 cartoon/tts.py <nombre>`. La mejor opción a largo plazo es grabar un locutor propio
(con su permiso por escrito): así la voz del canal es única.
