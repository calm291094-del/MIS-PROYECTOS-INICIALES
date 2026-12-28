import sys
import os
import json
import pyautogui
import pyttsx3
import ollama
from vosk import Model, KaldiRecognizer
import pyaudio

# --- CONFIGURACIÓN ---
NOMBRE_ASISTENTE = "ania"
MODELO_VOSK = "modelo_es"
MODELO_LLAMA = "llama3:8b-instruct-q4_0"
ARCHIVO_MEMORIA = "memoria.json"

# --- INICIALIZACIÓN DE VOZ (TTS) ---
engine = pyttsx3.init()
voices = engine.getProperty('voices')
# Intentar buscar una voz en español, si no, usa la primera
engine.setProperty('voice', voices[0].id) 
engine.setProperty('rate', 150) # Velocidad de habla

def hablar(texto):
    print(f"{NOMBRE_ASISTENTE.upper()}: {texto}")
    engine.say(texto)
    engine.runAndWait()

# --- CARGAR MEMORIA ---
def cargar_memoria():
    if not os.path.exists(ARCHIVO_MEMORIA):
        return {"usuario": "Amigo", "gustos": [], "historial": []}
    with open(ARCHIVO_MEMORIA, 'r', encoding='utf-8') as f:
        return json.load(f)

def guardar_memoria(dato_clave, valor):
    memoria = cargar_memoria()
    # Lógica simple de aprendizaje: guardar datos específicos
    if dato_clave == "nombre_usuario":
        memoria["usuario"] = valor
    elif dato_clave == "gusto":
        if valor not in memoria["gustos"]:
            memoria["gustos"].append(valor)
    
    with open(ARCHIVO_MEMORIA, 'w', encoding='utf-8') as f:
        json.dump(memoria, f, ensure_ascii=False, indent=4)

# --- CEREBRO (LLM) ---
def pensar(mensaje_usuario):
    memoria = cargar_memoria()
    
    # Prompt del sistema: Define la personalidad
    sistema = f"""
    Eres Ania, una asistente personal offline, amable y eficiente. 
    Tu usuario se llama {memoria['usuario']}. 
    Responde de forma concisa (máximo 3 frases) a menos que se te pida escribir algo.
    Si el usuario te da un dato personal (nombre, gusto), asúmelo como verdad para el futuro.
    """
    
    try:
        response = ollama.chat(model=MODELO_LLAMA, messages=[
            {'role': 'system', 'content': sistema},
            {'role': 'user', 'content': mensaje_usuario},
        ])
        return response['message']['content']
    except Exception as e:
        return "Lo siento, mi cerebro está descansando (Error de conexión local)."

# --- CONTROL DE PC ---
def ejecutar_comando(texto):
    texto = texto.lower()
    
    # Abrir programas
    if "abre chrome" in texto or "abre google" in texto:
        os.startfile("chrome.exe") # Cambiar según tu sistema
        return True
    if "abre word" in texto or "abre word" in texto:
        os.startfile("winword.exe")
        return True
    if "cierra todo" in texto:
        pyautogui.hotkey('alt', 'f4')
        return True
        
    # Dictado (Modo especial)
    if "empezar dictado" in texto:
        hablar("Modo dictado activado. Habla lo que quieras escribir. Di 'terminar dictado' para salir.")
        modo_dictado()
        return True
        
    return False

def modo_dictado():
    # Configuración simplificada para dictado continuo
    # En un caso real, aquí usarías un bucle mientras no se diga la frase de cierre
    hablar("Escuchando para dictado...")
    # Nota: Implementar dictado continuo robusto requiere más lógica de estado.
    # Por ahora, simularemos que escribe lo último que escuchó en el portapapeles.
    # Para una implementación completa, se requiere un bucle de escucha separado.
    pass 

# --- ESCUCHA (STT) ---
def escuchar():
    model = Model(MODELO_VOSK)
    p = pyaudio.PyAudio()
    stream = p.open(format=pyaudio.paInt16, channels=1, rate=16000, input=True, frames_per_buffer=8000)
    stream.start_stream()
    rec = KaldiRecognizer(model, 16000)

    while True:
        data = stream.read(4000, exception_on_overflow=False)
        if len(data) == 0:
            break
        if rec.AcceptWaveform(data):
            resultado = json.loads(rec.Result())['text']
            if resultado:
                return resultado
        else:
            # Resultado parcial (opcional)
            pass

# --- BUCLE PRINCIPAL ---
def main():
    hablar(f"Hola, soy {NOMBRE_ASISTENTE}. Estoy lista y offline.")
    
    # Aprendizaje inicial
    memoria = cargar_memoria()
    if memoria["usuario"] == "Desconocido":
        hablar("¿Cómo te llamas para poder recordarte?")
        nombre = escuchar()
        if nombre:
            guardar_memoria("nombre_usuario", nombre)
            hablar(f"Un gusto conocerte, {nombre}.")

    while True:
        # Escuchar palabra de activación o comando directo
        # Para ahorrar recursos, podrías poner un botón o detectar "Oye Ania"
        print("Escuchando...")
        texto = escuchar()
        print(f"Tú: {texto}")
        
        if not texto:
            continue

        # Verificar si es un comando de sistema
        if ejecutar_comando(texto):
            continue

        # Si no es comando, es chat
        respuesta = pensar(texto)
        hablar(respuesta)
        
        # Actualizar historial en memoria (simulado)
        guardar_memoria("historial", f"Usuario: {texto} | Ania: {respuesta}")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        hablar("Hasta luego, me voy a dormir.")
        sys.exit(0)