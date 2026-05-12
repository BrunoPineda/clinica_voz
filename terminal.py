"""Cliente CLI: llama a la API FastAPI TTS y guarda la respuesta en un .wav."""

from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request


def sintetizar(texto: str, url: str, timeout: float) -> bytes:
    body = json.dumps({"texto": texto}, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        method="POST",
        headers={"Content-Type": "application/json; charset=utf-8"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        if resp.status != 200:
            raise RuntimeError(f"Respuesta HTTP {resp.status}")
        data = resp.read()
    if len(data) < 12 or data[:4] != b"RIFF" or data[8:12] != b"WAVE":
        raise RuntimeError("La respuesta no parece un WAV válido")
    return data


def main() -> None:
    p = argparse.ArgumentParser(description="Llama POST /tts y guarda audio WAV.")
    p.add_argument(
        "texto",
        nargs="?",
        help="Frase a sintetizar (si se omite, se pide por teclado)",
    )
    p.add_argument(
        "-o",
        "--output",
        default="salida.wav",
        help="Ruta del archivo WAV de salida (por defecto: salida.wav)",
    )
    p.add_argument(
        "--url",
        default="http://127.0.0.1:7777/tts",
        help="URL completa del endpoint (por defecto: http://127.0.0.1:7777/tts)",
    )
    p.add_argument(
        "--timeout",
        type=float,
        default=120.0,
        help="Segundos de espera máxima (por defecto: 120)",
    )
    args = p.parse_args()

    texto = (args.texto or "").strip()
    if not texto:
        texto = input("Texto a sintetizar: ").strip()
    if not texto:
        print("Error: el texto no puede estar vacío.", file=sys.stderr)
        sys.exit(1)

    try:
        wav = sintetizar(texto, args.url, args.timeout)
    except urllib.error.HTTPError as e:
        detalle = e.read().decode("utf-8", errors="replace")
        print(f"HTTP {e.code}: {detalle}", file=sys.stderr)
        sys.exit(1)
    except urllib.error.URLError as e:
        print(f"Error de conexión: {e.reason}", file=sys.stderr)
        sys.exit(1)
    except OSError as e:
        print(f"Error de red: {e}", file=sys.stderr)
        sys.exit(1)
    except RuntimeError as e:
        print(str(e), file=sys.stderr)
        sys.exit(1)

    out = args.output
    if not out.lower().endswith(".wav"):
        out = out + ".wav"

    with open(out, "wb") as f:
        f.write(wav)
    print(out)


if __name__ == "__main__":
    main()
