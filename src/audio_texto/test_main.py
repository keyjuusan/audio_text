from audio_texto.main import convertir_bytes_a_wav_vosk, extraer_audio


def test_extrae_texto_de_audio_wav():
  with open("test_audio_16k.wav","rb") as audio:
    audio_bytes = audio.read()
  assert extraer_audio(audio_bytes) == "hola este es un audio de prueba"

def test_extrae_texto_de_audio_ogg():
  with open("voice_telegram.ogg","rb") as audio:
    audio_bytes = audio.read()

  wav_bytes = convertir_bytes_a_wav_vosk(audio_bytes)
  assert extraer_audio(wav_bytes) == "hola"