import io
import json
import subprocess
import wave

import vosk
from fastapi import FastAPI, File, HTTPException, UploadFile

# from fastapi.params import File

app = FastAPI()
model = vosk.Model("vosk_model/small-es-0.42")

@app.post("/")
async def get_texto(audio:UploadFile = File(...)):
    audio_bytes = await audio.read()
    if not audio_bytes:
        raise HTTPException(status_code=400, detail="El archivo de audio está vacío.")

    try:
        wav_bytes = convertir_bytes_a_wav_vosk(audio_bytes, sample_rate=16000)
    except subprocess.CalledProcessError as e:
        raise HTTPException(
            status_code=400,
            detail=f"No se pudo convertir el audio: {e.stderr.decode(errors='ignore')}",
        )

    texto = extraer_audio(wav_bytes)
    return {"texto": texto}

def extraer_audio(wav_bytes:bytes):

    textos = []

    # 2. Leer el WAV correctamente y validar su formato
    with wave.open(io.BytesIO(wav_bytes), "rb") as wf:
        if wf.getnchannels() != 1:
            return {"error": "El audio debe ser mono (1 canal)."}
        if wf.getsampwidth() != 2:
            return {"error": "El audio debe ser PCM de 16 bits."}
        if wf.getframerate() != 16000:
            return {"error": f"Se esperaban 16000 Hz y el archivo tiene {wf.getframerate()} Hz."}

        recognizer = vosk.KaldiRecognizer(model, wf.getframerate())

        # 3. Recorrer los frames y acumular cada frase reconocida
        while True:
            data = wf.readframes(4000)
            if len(data) == 0:
                break
            if recognizer.AcceptWaveform(data):
                res = json.loads(recognizer.Result())
                if res.get("text"):
                    textos.append(res["text"])

        # 4. Agregar el último segmento restante
        final_res = json.loads(recognizer.FinalResult())
        if final_res.get("text"):
            textos.append(final_res["text"])

    return " ".join(textos).strip()


def convertir_bytes_a_wav_vosk(audio_bytes: bytes, sample_rate: int = 16000) -> bytes:
    comando = [
        "ffmpeg",
        "-i", "pipe:0",
        "-af", "loudnorm",
        "-ac", "1",
        "-ar", str(sample_rate),
        "-sample_fmt", "s16",
        "-f", "wav",
        "pipe:1",
    ]
    proceso = subprocess.run(
        comando,
        input=audio_bytes,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=True,
    )
    return proceso.stdout