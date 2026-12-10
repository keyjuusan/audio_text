from audio_texto.main import extraer_audio


def test_extrae_texto_de_audio_wav():
  assert extraer_audio("test_audio_16k.wav") == "hola este es un audio de prueba"