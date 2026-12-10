# audio-texto

API pequeña con FastAPI para transcribir audio a texto en español usando [Vosk](https://alphacephei.com/vosk/).

El servicio recibe un archivo de audio, lo convierte a WAV mono de 16 kHz con `ffmpeg` y luego extrae el texto con el modelo local `vosk_model/small-es-0.42`.

## Requisitos

- Python 3.14+
- [uv](https://docs.astral.sh/uv/)
- `ffmpeg` instalado en el sistema
- Un modelo de Vosk en `vosk_model/small-es-0.42`

## Instalación

```bash
uv sync
```

Si no tienes el modelo, descárgalo y colócalo en:

```text
vosk_model/small-es-0.42/
```

## Ejecución

Inicia la API con FastAPI:

```bash
uv run fastapi dev src/audio_texto/main.py
```

La aplicación expone la instancia `app` definida en `src/audio_texto/main.py`.

## Uso

### Endpoint

- `POST /`
- Tipo de cuerpo: `multipart/form-data`
- Campo esperado: `audio` (archivo de audio)

### Ejemplo con `curl`

```bash
curl -X POST "http://127.0.0.1:8000/" \
  -F "audio=@voice_telegram.ogg"
```

### Respuesta

```json
{
  "texto": "hola"
}
```

## Notas de funcionamiento

- El audio de entrada se normaliza y convierte con `ffmpeg` (`loudnorm`, mono, 16 kHz, PCM 16-bit).
- La transcripción se realiza con `vosk.KaldiRecognizer`.
- El endpoint devuelve error `400` si:
  - el archivo está vacío,
  - `ffmpeg` no puede convertir el audio.
- La función de extracción espera WAV mono, PCM de 16 bits y 16000 Hz.

## Pruebas

```bash
uv run pytest
```

Las pruebas actuales usan archivos de audio locales (`test_audio_16k.wav` y `voice_telegram.ogg`) y validan:

- extracción de texto desde un WAV ya preparado,
- conversión + transcripción desde un archivo OGG.

## Estructura del proyecto

```text
.
├── pyproject.toml
├── src/
│   └── audio_texto/
│       ├── __init__.py
│       ├── main.py
│       └── test_main.py
├── vosk_model/
│   └── small-es-0.42/
└── README.md
```
