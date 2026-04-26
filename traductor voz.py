import time
import os
import pygame
import speech_recognition as sr
import google.generativeai as genai  # Cambiamos a la librería estable
from gtts import gTTS

# ==========================================
# 1. CONFIGURACIÓN (Librería Clásica)
# ==========================================
from dotenv import load_dotenv
load_dotenv()

MI_API_KEY = os.getenv("MI_API_KEY") 
genai.configure(api_key=MI_API_KEY)

# Configuramos el modelo de forma directa
modelo = genai.GenerativeModel('gemini-1.5-flash')

def traducir_a_espanol(texto_ko):
    """Traductor usando la librería clásica, mucho más estable."""
    try:
        print(f"[CEREBRO] Traduciendo con Gemini Estable...")
        
        # Sintaxis clásica de Google
        respuesta = modelo.generate_content(
            f"Traduce de coreano a español natural: {texto_ko}"
        )
        
        traduccion = respuesta.text.strip()
        print(f"[IA] Resultado: {traduccion}")
        return traduccion

    except Exception as e:
        error_str = str(e)
        if "429" in error_str:
            print("\n[!] Límite alcanzado. Esperando 30 segundos...")
            time.sleep(30)
            return "Reintentando..."
        print(f"\n[ERROR]: {e}")
        return None

# --- Tus funciones de audio que ya funcionan bien ---
def escuchar_coreano():
    recogedor = sr.Recognizer()
    with sr.Microphone() as fuente:
        recogedor.adjust_for_ambient_noise(fuente, duration=1)
        print("\n[OÍDO] Escuchando coreano...")
        try:
            audio = recogedor.listen(fuente, timeout=5)
            texto = recogedor.recognize_google(audio, language="ko-KR")
            print(f"[TEXTO] Detectado: {texto}")
            return texto
        except: return None

def hablar_espanol(texto):
    if not texto or "Reintentando" in texto: return
    try:
        archivo = "temp_audio.mp3"
        tts = gTTS(text=texto, lang='es')
        tts.save(archivo)
        pygame.mixer.init()
        pygame.mixer.music.load(archivo)
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy(): time.sleep(0.1)
        pygame.mixer.quit()
        os.remove(archivo)
    except: pass

if __name__ == "__main__":
    print("--- TRADUCTOR ESTABLE INICIADO ---")
    while True:
        frase = escuchar_coreano()
        if frase:
            traduccion = traducir_a_espanol(frase)
            hablar_espanol(traduccion)