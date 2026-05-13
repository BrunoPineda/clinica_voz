# API TTS (FastAPI + Piper)

Microservicio local: `POST /tts` con JSON `{"texto": "..."}` devuelve **WAV**.

## Arranque

```powershell
cd D:\Python
pip install -r requirements.txt
python -m piper.download_voices es_AR-daniela-high --data-dir models
python main.py
```

(o `python -m uvicorn main:app --host 0.0.0.0 --port 7717`). Variables opcionales: `TTS_HOST`, `TTS_PORT`.

- Modelo por defecto: `models/es_AR-daniela-high.onnx` (voz mujer). Otro: variable `PIPER_MODEL_PATH`.
- Salud: `GET /health`.

## Cliente de prueba

```powershell
python terminal.py "Texto de prueba" -o salida.wav
```

## Display / frontend

El navegador puede hacer `fetch` a `http://IP:7717/tts` con `Content-Type: application/json` y reproducir el blob WAV (sustituye `speechSynthesis` en TV Box sin voces del sistema).

Si el frontend es otro origen, habilita CORS en `main.py` según tu dominio.
