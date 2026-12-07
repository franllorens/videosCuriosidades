#!/usr/bin/env bash
# Baja los datos y (opcional) el modelo de voz Kokoro.
set -e
cd "$(dirname "$0")"
curl -L -o data/owid-co2-data.csv https://raw.githubusercontent.com/owid/co2-data/master/owid-co2-data.csv
curl -L -o data/population.csv https://raw.githubusercontent.com/datasets/population/main/data/population.csv
curl -L -o data/gdp.csv https://raw.githubusercontent.com/datasets/gdp/main/data/gdp.csv
if [ "$1" = "--kokoro" ]; then
  for f in kokoro-v1.0.onnx voices-v1.0.bin; do
    curl -L -o tts/$f https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/$f
  done
fi
echo "Listo."
