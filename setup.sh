#!/usr/bin/env bash
# Prepara el entorno: venv con Chatterbox (voz), Whisper (verificación) y Playwright (render).
# Los datos no hace falta bajarlos: motor/datos.py los baja y los guarda en data/cache/ la primera vez.
set -e
cd "$(dirname "$0")"
python3 -m venv .venv
. .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
python -m playwright install chromium || echo "Sin Chromium de Playwright: usá CHROME_PATH=/ruta/a/chrome"
command -v ffmpeg >/dev/null || echo "Falta ffmpeg (apt install ffmpeg / brew install ffmpeg)"
fc-list | grep -qi anton || echo "Falta la fuente Anton (fonts.google.com/specimen/Anton)"
fc-list | grep -qi "fira sans" || echo "Falta la fuente Fira Sans (fonts.google.com/specimen/Fira+Sans)"
if [ "$1" = "--formatos-viejos" ]; then   # CSV que usan shorts/ y short1/
  curl -L -o data/owid-co2-data.csv https://raw.githubusercontent.com/owid/co2-data/master/owid-co2-data.csv
  curl -L -o data/population.csv https://raw.githubusercontent.com/datasets/population/main/data/population.csv
fi
echo "Listo. Activá el entorno con: source .venv/bin/activate"
