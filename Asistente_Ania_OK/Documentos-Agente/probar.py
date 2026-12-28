import espeakng
speaker = espeakng.Speaker()
speaker.voice = 'eSpeak-ES'
speaker.say("Hola, estoy funcionando correctamente", wait4prev=True)
print("✅ Voz funcionando")