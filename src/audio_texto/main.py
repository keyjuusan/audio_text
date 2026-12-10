import json
import wave

import vosk
from fastapi import FastAPI
# from fastapi.params import File

app = FastAPI()
model = vosk.Model("vosk_model/small-es-0.42")

@app.get("/")
def get_texto():
    texto = extraer_audio("test_audio_16k.wav")
    return {"texto": texto}

def extraer_audio(path_wav_audio:str):

    textos = []

    # 2. Leer el WAV correctamente y validar su formato
    with wave.open(path_wav_audio, "rb") as wf:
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