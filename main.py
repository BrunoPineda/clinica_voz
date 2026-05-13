import io
import os
import sys
import wave
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from pydantic import BaseModel, Field
from piper import PiperVoice


def _base_dir() -> str:
    if getattr(sys, "frozen", False):
        meipass = getattr(sys, "_MEIPASS", None)
        if meipass and os.path.isdir(os.path.join(meipass, "models")):
            return meipass
        return os.path.dirname(os.path.abspath(sys.executable))
    return os.path.dirname(os.path.abspath(__file__))


MODEL_PATH = os.environ.get(
    "PIPER_MODEL_PATH",
    os.path.join(_base_dir(), "models", "es_AR-daniela-high.onnx"),
)

_voice: PiperVoice | None = None


@asynccontextmanager
async def lifespan(_: FastAPI):
    global _voice
    if not os.path.isfile(MODEL_PATH):
        raise RuntimeError(
            f"No se encuentra el modelo Piper en {MODEL_PATH!r}. "
            "Descarga un .onnx (y su .json) y define PIPER_MODEL_PATH, o coloca "
            "es_AR-daniela-high.onnx en la carpeta models/. "
            "Ejemplo: python -m piper.download_voices es_AR-daniela-high "
            "--data-dir models"
        )
    _voice = PiperVoice.load(MODEL_PATH)
    yield
    _voice = None


app = FastAPI(title="TTS Piper", version="1.0.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type"],
    allow_credentials=False,
    max_age=86400,
)


class TTSBody(BaseModel):
    texto: str = Field(..., min_length=1, max_length=5000)


@app.post("/tts")
async def tts(body: TTSBody):
    if _voice is None:
        raise HTTPException(status_code=503, detail="Modelo no cargado")

    buf = io.BytesIO()
    with wave.open(buf, "wb") as wav:
        _voice.synthesize_wav(body.texto.strip(), wav)
    buf.seek(0)
    return Response(
        content=buf.read(),
        media_type="audio/wav",
        headers={"Content-Disposition": 'inline; filename="audio.wav"'},
    )


@app.get("/health")
async def health():
    return {"ok": True, "model": MODEL_PATH}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host=os.environ.get("TTS_HOST", "0.0.0.0"),
        port=int(os.environ.get("TTS_PORT", "7717")),
        log_level="info",
    )
