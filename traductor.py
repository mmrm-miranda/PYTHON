import speech_recognition as sr
from gtts import gTTS
from deep_translator import GoogleTranslator
import os
import pygame
import time

def traductor_voz():
    rec = sr.Recognizer()
    pygame.mixer.init()
    # Configuramos el traductor de Coreano a Español
    translator = GoogleTranslator(source='ko', target='es')

    print("🚀 SISTEMA LISTO. Habla en Coreano...")

    while True:
        with sr.Microphone() as source:
            print("\n🎤 Escuchando...")
            rec.adjust_for_ambient_noise(source, duration=0.5)
            audio = rec.listen(source)

        try:
            # 1. Reconocimiento
            texto_coreano = rec.recognize_google(audio, language="ko-KR")
            print(f"🇰🇷 Coreano: {texto_coreano}")

            # 2. Traducción (Sin API Key, sin errores 404/429)
            texto_espanol = translator.translate(texto_coreano)
            print(f"🇪🇸 Español: {texto_espanol}")

            # 3. Voz
            tts = gTTS(text=texto_espanol, lang='es')
            tts.save("respuesta.mp3")
            
            pygame.mixer.music.load("respuesta.mp3")
            pygame.mixer.music.play()
            
            while pygame.mixer.music.get_busy():
                time.sleep(0.1)
            pygame.mixer.music.unload()

        except Exception as e:
            print(f"❌ Reintentando... (Error: {e})")
            time.sleep(2)

if __name__ == "__main__":
    traductor_voz()