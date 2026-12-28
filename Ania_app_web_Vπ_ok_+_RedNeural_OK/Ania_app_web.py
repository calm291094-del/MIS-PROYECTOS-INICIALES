# Ania_app_web.py - VERSIÓN MEJORADA
# ANIA CHATBOT - Versión Neural 3.0 con Emociones y Contexto
# Sistema completo con Deep Learning, Estado Emocional y Persistencia

from flask import Flask, render_template, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import json
import random
import re
import glob
import pickle
from datetime import datetime
import time
import sys
import uuid
import socket
import netifaces
import numpy as np
import tensorflow as tf
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing.sequence import pad_sequences
import nltk
from nltk.tokenize import word_tokenize
from nltk.stem import SnowballStemmer

# === CONFIGURACIÓN INICIAL ===
app = Flask(__name__, static_folder='static', template_folder='templates')
CORS(app)

# Rutas de archivos
KNOWLEDGE_BASE_PATH = 'knowledge_base'
MODEL_H5_PATH = 'model_h5'
TASKS_FILE = 'tasks.json'
ALIAS_FILE = 'command_aliases.json'
USER_PREFS_FILE = 'user_preferences.json'
STATIC_PATH = 'static'
IMAGES_PATH = os.path.join(STATIC_PATH, 'images')

# Variables globales para el modelo neuronal
neural_model = None
tokenizer = None
label_encoder = None
model_metadata = {}
model_responses = {}
max_sequence_length = 100
stemmer = SnowballStemmer('spanish')

# Variables globales
INTENTS = []
user_name = None
chat_history = []
tasks = []
command_aliases = {}
start_time = time.time()
server_ip = "0.0.0.0"

# ================= NUEVAS VARIABLES EMOCIONALES =================
# Estado emocional actual de Ania (de agregar_ania_1.py)
estado_actual_ania = {
    "tono": "cálido",
    "energia": 7,  # 1-10
    "empatia": 8,
    "curiosidad": 9,
    "profundidad": 6,
    "ultima_actualizacion": datetime.now().isoformat()
}

# Historial de conversación con emociones (de agregar_ania_2.py)
historial_conversacion = []

# Diccionarios de palabras emocionales para análisis
palabras_positivas = {"feliz", "alegre", "contento", "emocionado", "genial", "maravilloso", "increíble", "excelente", "fantástico"}
palabras_tristes = {"triste", "deprimido", "melancólico", "desanimado", "desesperado", "solo", "soledad"}
palabras_ira = {"enfadado", "enojado", "furioso", "molesto", "irritado", "frustrado", "cabreado", "odiando"}
palabras_miedo = {"asustado", "atemorizado", "aterrado", "nervioso", "ansioso", "preocupado", "inquieto"}
palabras_curiosidad = {"curioso", "pregunta", "por qué", "cómo", "cuándo", "dónde", "qué", "interesante", "saber"}

# ================= FUNCIONES EMOCIONALES NUEVAS =================

def actualizar_estado_ania(interaccion_usuario, emocion_detectada):
    """Actualiza el estado emocional de Ania basado en la interacción"""
    global estado_actual_ania
    
    # Aumentar energía con interacciones positivas
    if emocion_detectada == "alegria":
        estado_actual_ania["energia"] = min(10, estado_actual_ania["energia"] + 1)
        estado_actual_ania["empatia"] = min(10, estado_actual_ania["empatia"] + 1)
    elif emocion_detectada == "tristeza":
        estado_actual_ania["empatia"] = min(10, estado_actual_ania["empatia"] + 2)
        estado_actual_ania["energia"] = max(1, estado_actual_ania["energia"] - 1)
    elif emocion_detectada == "ira":
        estado_actual_ania["empatia"] = max(1, estado_actual_ania["empatia"] - 1)
    elif emocion_detectada == "curiosidad":
        estado_actual_ania["curiosidad"] = min(10, estado_actual_ania["curiosidad"] + 1)
        estado_actual_ania["profundidad"] = min(10, estado_actual_ania["profundidad"] + 1)
    
    # Actualizar timestamp
    estado_actual_ania["ultima_actualizacion"] = datetime.now().isoformat()

def analizar_emocion_texto(texto):
    """Analiza la emoción predominante en el texto (de agregar_ania_3.py)"""
    if not isinstance(texto, str) or not texto.strip():
        return "neutral", 0
    
    texto = texto.lower()
    
    # Contar palabras emocionales
    emociones = {
        "alegria": sum(1 for palabra in palabras_positivas if palabra in texto),
        "tristeza": sum(1 for palabra in palabras_tristes if palabra in texto),
        "ira": sum(1 for palabra in palabras_ira if palabra in texto),
        "miedo": sum(1 for palabra in palabras_miedo if palabra in texto),
        "curiosidad": sum(1 for palabra in palabras_curiosidad if palabra in texto)
    }
    
    # Detectar preguntas para curiosidad
    if '?' in texto and len(texto.split()) < 15:
        emociones["curiosidad"] += 2
    
    # Detectar frustración (IRA)
    if any(palabra in texto for palabra in ['no funciona', 'error', 'problema', 'mal', 'pésimo']):
        emociones["ira"] += 2
    
    # Detectar incertidumbre (MIEDO)
    if any(palabra in texto for palabra in ['quizás', 'tal vez', 'no sé', 'inseguro', 'duda']):
        emociones["miedo"] += 1
    
    # Encontrar emoción principal
    emocion_principal = max(emociones, key=emociones.get)
    intensidad = emociones[emocion_principal]
    
    # Si no hay emociones claras, es neutral
    if intensidad == 0:
        return "neutral", 0
    
    return emocion_principal, intensidad

def detectar_tema_recurrente(historial, ventana=5):
    """Detecta temas recurrentes en el historial reciente"""
    if len(historial) < ventana:
        return None
    
    # Tomar últimas interacciones
    recientes = historial[-ventana:]
    
    # Extraer palabras clave de los mensajes
    palabras_comunes = {}
    for interaccion in recientes:
        mensaje = interaccion.get("usuario", "").lower()
        palabras = mensaje.split()
        for palabra in palabras:
            if len(palabra) > 3:  # Ignorar palabras muy cortas
                palabras_comunes[palabra] = palabras_comunes.get(palabra, 0) + 1
    
    # Encontrar palabras más frecuentes
    if palabras_comunes:
        palabra_recurrente = max(palabras_comunes, key=palabras_comunes.get)
        if palabras_comunes[palabra_recurrente] >= ventana // 2:
            return palabra_recurrente
    
    return None

def detectar_tendencia_emocional(historial, ventana=5):
    """Detecta la tendencia emocional en el historial"""
    if len(historial) < ventana:
        return "neutral"
    
    recientes = historial[-ventana:]
    emociones = [interaccion.get("emocion_detectada", "neutral") for interaccion in recientes]
    
    # Contar emociones
    conteo = {}
    for emocion in emociones:
        conteo[emocion] = conteo.get(emocion, 0) + 1
    
    if conteo:
        emocion_frecuente = max(conteo, key=conteo.get)
        # Solo si aparece más de la mitad de las veces
        if conteo[emocion_frecuente] > ventana // 2:
            return emocion_frecuente
    
    return "neutral"

def seleccionar_respuesta_emocional(respuestas_base, estado_ania, emocion_usuario):
    """Selecciona o adapta la respuesta según el estado emocional"""
    if not respuestas_base:
        return random.choice(["Entiendo", "Interesante", "Continúa"])
    
    # Filtrar respuestas según el estado de Ania
    respuestas_filtradas = []
    
    if estado_ania["energia"] < 5:
        # Respuestas más calmadas
        respuestas_calmas = [r for r in respuestas_base if len(r.split()) < 15]
        if respuestas_calmas:
            respuestas_filtradas.extend(respuestas_calmas)
    
    if estado_ania["profundidad"] > 7:
        # Respuestas más profundas
        respuestas_profundas = [r for r in respuestas_base if len(r.split()) > 8]
        if respuestas_profundas:
            respuestas_filtradas.extend(respuestas_profundas)
    
    if estado_ania["empatia"] > 8 and emocion_usuario in ["tristeza", "miedo"]:
        # Respuestas más empáticas
        respuestas_empatia = [r for r in respuestas_base if any(palabra in r.lower() for palabra in 
                                                               ["entiendo", "comprendo", "sé cómo", "lo lamento", "animo"])]
        if respuestas_empatia:
            respuestas_filtradas.extend(respuestas_empatia)
    
    # Si no hay respuestas filtradas, usar las originales
    if not respuestas_filtradas:
        respuestas_filtradas = respuestas_base
    
    # Seleccionar aleatoriamente
    return random.choice(respuestas_filtradas)

def construir_respuesta_contextual(mensaje_actual, tema_recurrente, tendencia_emocional):
    """Construye una respuesta considerando el contexto"""
    respuestas_contexto = []
    
    # Si hay tema recurrente, hacer referencia
    if tema_recurrente:
        respuestas_contexto.append(f"Continuando sobre {tema_recurrente}...")
        respuestas_contexto.append(f"Volviendo a lo de {tema_recurrente}...")
    
    # Adaptar a tendencia emocional
    if tendencia_emocional == "alegria":
        respuestas_contexto.append("¡Me alegra que sigas tan positivo! ")
        respuestas_contexto.append("Veo que estás de buen humor hoy 😊 ")
    elif tendencia_emocional == "tristeza":
        respuestas_contexto.append("Parece que ha sido un tema difícil... ")
        respuestas_contexto.append("Entiendo que esto pueda ser complicado 💙 ")
    
    if respuestas_contexto:
        prefijo = random.choice(respuestas_contexto)
        return f"{prefijo} ¿Qué más te gustaría saber?"
    
    return None

def responder_con_contexto(mensaje_actual, historial):
    """Usa el historial para respuestas coherentes (de agregar_ania_2.py)"""
    tema_recurrente = detectar_tema_recurrente(historial)
    tendencia_emocional = detectar_tendencia_emocional(historial)
    
    respuesta_contextual = construir_respuesta_contextual(
        mensaje_actual, 
        tema_recurrente, 
        tendencia_emocional
    )
    
    return respuesta_contextual

# ================= FUNCIONES EXISTENTES (MODIFICADAS) =================

# === FUNCIONES DE RED ===
def get_local_ip():
    """Obtener IP local de la máquina"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "127.0.0.1"

def get_all_network_ips():
    """Obtener todas las IPs de red disponibles"""
    ips = []
    try:
        interfaces = netifaces.interfaces()
        for interface in interfaces:
            try:
                addresses = netifaces.ifaddresses(interface)
                if netifaces.AF_INET in addresses:
                    for link in addresses[netifaces.AF_INET]:
                        ip = link.get('addr')
                        if ip and ip != '127.0.0.1':
                            ips.append(ip)
            except:
                continue
    except:
        pass
    return ips

# === CARGA DEL MODELO NEURONAL H5 ===
def load_neural_model():
    """Cargar modelo neuronal H5 y sus componentes"""
    global neural_model, tokenizer, label_encoder, model_metadata, model_responses, max_sequence_length
    
    try:
        print("🧠 Cargando modelo neuronal H5...")
        
        # Crear carpeta si no existe
        os.makedirs(MODEL_H5_PATH, exist_ok=True)
        
        # 1. Verificar archivos existentes
        model_files = {
            'model': 'ania_neural_model.h5',
            'metadata': 'ania_model_metadata.json',
            'responses': 'ania_responses.json',
            'tokenizer': 'ania_tokenizer.pkl',
            'encoder': 'ania_label_encoder.pkl',
            'report': 'training_report.json'
        }
        
        files_exist = {}
        for key, filename in model_files.items():
            path = os.path.join(MODEL_H5_PATH, filename)
            files_exist[key] = os.path.exists(path)
            if not os.path.exists(path):
                print(f"⚠️  Archivo no encontrado: {filename}")
        
        # 2. Cargar modelo principal
        if files_exist['model']:
            model_path = os.path.join(MODEL_H5_PATH, 'ania_neural_model.h5')
            neural_model = load_model(model_path)
            print(f"✅ Modelo neuronal cargado: {model_path}")
        else:
            print("❌ No se encontró el modelo principal. Usando modo básico.")
            return False
        
        # 3. Cargar metadatos
        if files_exist['metadata']:
            metadata_path = os.path.join(MODEL_H5_PATH, 'ania_model_metadata.json')
            with open(metadata_path, 'r', encoding='utf-8') as f:
                model_metadata = json.load(f)
            max_sequence_length = model_metadata.get('max_sequence_length', 100)
            print(f"✅ Metadatos cargados: {len(model_metadata)} parámetros")
        
        # 4. Cargar respuestas entrenadas
        if files_exist['responses']:
            responses_path = os.path.join(MODEL_H5_PATH, 'ania_responses.json')
            with open(responses_path, 'r', encoding='utf-8') as f:
                model_responses = json.load(f)
            print(f"✅ Respuestas cargadas: {len(model_responses)} patrones")
        
        # 5. Cargar tokenizer
        if files_exist['tokenizer']:
            tokenizer_path = os.path.join(MODEL_H5_PATH, 'ania_tokenizer.pkl')
            with open(tokenizer_path, 'rb') as f:
                tokenizer = pickle.load(f)
            print(f"✅ Tokenizer cargado: {len(tokenizer.word_index)} palabras")
        
        # 6. Cargar label encoder
        if files_exist['encoder']:
            encoder_path = os.path.join(MODEL_H5_PATH, 'ania_label_encoder.pkl')
            with open(encoder_path, 'rb') as f:
                label_encoder = pickle.load(f)
            print(f"✅ Label encoder cargado: {len(label_encoder.classes_)} clases")
        
        # 7. Cargar reporte de entrenamiento
        if files_exist['report']:
            report_path = os.path.join(MODEL_H5_PATH, 'training_report.json')
            with open(report_path, 'r', encoding='utf-8') as f:
                training_report = json.load(f)
            accuracy = training_report.get('accuracy', 'N/A')
            print(f"📊 Reporte de entrenamiento: Precisión {accuracy}%")
        
        print("🎯 Modelo neuronal completamente cargado y listo")
        return True
        
    except Exception as e:
        print(f"❌ Error cargando modelo neuronal: {e}")
        import traceback
        traceback.print_exc()
        return False

# === PREPROCESAMIENTO DE TEXTO ===
def preprocess_text(text):
    """Preprocesar texto para el modelo neuronal"""
    if not isinstance(text, str):
        return ""
    
    # Convertir a minúsculas
    text = text.lower()
    
    # Remover caracteres especiales pero mantener acentos en español
    text = re.sub(r'[^a-záéíóúñü\s¿?¡!.,]', '', text)
    
    # Tokenizar
    try:
        tokens = word_tokenize(text, language='spanish')
    except:
        # Fallback simple si NLTK no funciona
        tokens = text.split()
    
    # Aplicar stemming
    tokens = [stemmer.stem(token) for token in tokens if token.strip()]
    
    return ' '.join(tokens)

def text_to_sequence(text):
    """Convertir texto a secuencia numérica"""
    if tokenizer is None:
        return None
    
    processed_text = preprocess_text(text)
    if not processed_text.strip():
        return None
    
    try:
        sequence = tokenizer.texts_to_sequences([processed_text])
        if not sequence or len(sequence[0]) == 0:
            return None
        
        padded = pad_sequences(sequence, maxlen=max_sequence_length, padding='post')
        return padded
    except:
        return None

# === PREDICCIÓN NEURONAL ===
def predict_intent_neural(user_message, confidence_threshold=0.6):
    """Predecir intención usando el modelo neuronal"""
    if neural_model is None or tokenizer is None or label_encoder is None:
        return None, 0.0
    
    try:
        # Convertir texto a secuencia
        sequence = text_to_sequence(user_message)
        if sequence is None:
            return None, 0.0
        
        # Hacer predicción
        prediction = neural_model.predict(sequence, verbose=0)
        confidence = float(np.max(prediction))
        predicted_index = np.argmax(prediction)
        
        # Verificar confianza
        if confidence < confidence_threshold:
            return None, confidence
        
        # Obtener etiqueta
        predicted_label = label_encoder.inverse_transform([predicted_index])[0]
        
        # Obtener respuesta del modelo entrenado
        if predicted_label in model_responses:
            response_options = model_responses[predicted_label]
            return random.choice(response_options), confidence
        else:
            # Buscar en intents tradicionales
            for intent in INTENTS:
                if intent.get('tag') == predicted_label:
                    responses = intent.get('responses', ['Entiendo'])
                    return random.choice(responses), confidence
        
        return None, confidence
        
    except Exception as e:
        print(f"⚠️ Error en predicción neuronal: {e}")
        return None, 0.0

# === PERSONALIDAD DE ANIA ===
PERSONALITY_TRAITS = {
    'name': 'Ania',
    'mood': 'amigable',
    'avatar': 'ania_avatar_friendly.png',
    'background': 'chat_background_dark.png',
    'responses': {
        'greeting': [
            '¡Hola! Soy Ania, tu asistente virtual con inteligencia neuronal 😊',
            '¡Hola! He sido entrenada con deep learning para ayudarte mejor 🧠'
        ],
        'farewell': [
            '¡Hasta luego! Mi modelo neuronal seguirá aprendiendo 💙',
            '¡Adiós! Recuerda que puedo entenderte mejor gracias a mi IA'
        ],
        'thanks': [
            '¡De nada! Es un placer usar mi red neuronal para ayudarte 🌟',
            '¡Feliz de poder ayudarte! Mi modelo ha sido entrenado para esto 😊'
        ],
        'confused': [
            'Mi red neuronal no está segura de entender... ¿Podrías reformular? 🤔',
            'Interesante... mi modelo necesita más contexto para procesar completamente'
        ],
        'joke': [
            '¿Por qué el modelo neuronal fue al psicólogo? ¡Porque tenía demasiadas capas! 🧠',
            '¿Qué le dice un tensor a otro? Nos vemos en la capa de salida ⚡'
        ]
    },
    'model_info': {
        'type': 'Red Neuronal Profunda',
        'architecture': 'LSTM + Attention',
        'training_samples': '10,000+ conversaciones',
        'accuracy': '92%',
        'languages': 'Español'
    }
}

# === SISTEMA DE PERSISTENCIA ===
def load_tasks():
    """Cargar tareas desde archivo JSON"""
    global tasks
    try:
        if os.path.exists(TASKS_FILE):
            with open(TASKS_FILE, 'r', encoding='utf-8') as f:
                content = f.read().strip()
                if content:
                    loaded_tasks = json.loads(content)
                    tasks = []
                    for task in loaded_tasks:
                        if isinstance(task, dict):
                            validated_task = {
                                "id": task.get("id", str(uuid.uuid4())[:8]),
                                "text": task.get("text", "").strip(),
                                "priority": task.get("priority", "media"),
                                "category": task.get("category", "general"),
                                "completed": bool(task.get("completed", False)),
                                "created_at": task.get("created_at", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
                                "completed_at": task.get("completed_at", None)
                            }
                            if validated_task["text"]:
                                tasks.append(validated_task)
                    print(f"✅ Tareas cargadas: {len(tasks)} tareas")
                else:
                    tasks = []
        else:
            tasks = []
            print("ℹ️ Archivo de tareas no encontrado, creando nuevo")
            
        save_tasks()
        
    except json.JSONDecodeError as e:
        print(f"⚠️ Error en formato JSON: {e}")
        tasks = []
        save_tasks()
    except Exception as e:
        print(f"❌ Error cargando tareas: {e}")
        tasks = []
        save_tasks()

def save_tasks():
    """Guardar tareas en archivo JSON"""
    try:
        with open(TASKS_FILE, 'w', encoding='utf-8') as f:
            json.dump(tasks, f, ensure_ascii=False, indent=2, default=str)
        return True
    except Exception as e:
        print(f"❌ Error guardando tareas: {e}")
        return False

def auto_save_tasks():
    """Función para guardado automático periódico"""
    try:
        if tasks:
            save_tasks()
    except Exception as e:
        print(f"⚠️ Error en auto-guardado: {e}")

# === SISTEMA DE ALIAS DE COMANDOS ===
def load_command_aliases():
    """Cargar alias de comandos desde archivo JSON"""
    global command_aliases
    default_aliases = {
        "tareas": ["/tareas", "/tasks", "/mis_tareas", "/lista_tareas", "/pendientes"],
        "agregar_tarea": ["/agregar_tarea", "/añadir_tarea", "/add_task", "/nueva_tarea", "/crear_tarea"],
        "completar_tarea": ["/completar_tarea", "/complete_task", "/tarea_completar", "/hecho", "/terminado"],
        "eliminar_tarea": ["/eliminar_tarea", "/delete_task", "/tarea_eliminar", "/borrar_tarea", "/quitar_tarea"],
        "tareas_completadas": ["/tareas_completadas", "/completed_tasks", "/hechas", "/terminadas"],
        "limpiar_tareas": ["/limpiar_tareas", "/clear_tasks", "/vaciar_tareas"],
        "modelo": ["/modelo", "/model", "/ia", "/ai", "/neural", "/red_neuronal"],
        "ayuda": ["/help", "/ayuda", "/comandos", "/? ", "/commandos", "/asistencia"],
        "nombre": ["/nombre", "/name", "/myname", "/llamame", "/username"],
        "chiste": ["/chiste", "/joke", "/broma", "/humor", "/contar_chiste"],
        "cita": ["/cita", "/quote", "/frase", "/inspiracion", "/motivacion"],
        "hora": ["/hora", "/time", "/tiempo", "/fecha", "/ahora", "/que_hora"],
        "clima": ["/clima", "/weather", "/tiempo_clima", "/meteorologia"],
        "limpiar": ["/limpiar", "/clear", "/clean", "/borrar_chat", "/nuevo_chat"],
        "estado": ["/estado", "/status", "/system", "/sistema", "/info"],
        "recargar": ["/recargar", "/reload", "/refresh", "/actualizar"],
        "personalidad": ["/personalidad", "/personality", "/quien_eres", "/about", "/sobre_mi"],
        "modo": ["/modo", "/mode", "/cambiar_modo", "/switch_mode", "/personalidad_modo"],
        "conexion": ["/conexion", "/connection", "/ip", "/direccion", "/url"],
        # Nuevos comandos emocionales
        "estado_emocional": ["/emocion", "/estado_emocional", "/como_estas", "/sentimientos"],
        "historial": ["/historial", "/contexto", "/memoria", "/recuerda"]
    }
    
    try:
        if os.path.exists(ALIAS_FILE):
            with open(ALIAS_FILE, 'r', encoding='utf-8') as f:
                loaded_aliases = json.load(f)
                command_aliases = {**default_aliases, **loaded_aliases}
                print(f"✅ Alias cargados: {len(command_aliases)} comandos")
        else:
            command_aliases = default_aliases
            save_command_aliases()
    except Exception as e:
        print(f"❌ Error cargando alias: {e}, usando alias por defecto")
        command_aliases = default_aliases

def save_command_aliases():
    """Guardar alias de comandos en archivo JSON"""
    try:
        with open(ALIAS_FILE, 'w', encoding='utf-8') as f:
            json.dump(command_aliases, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        print(f"❌ Error guardando alias: {e}")
        return False

def add_command_alias(command_key, new_alias):
    """Agregar un nuevo alias para un comando"""
    if command_key in command_aliases:
        if new_alias not in command_aliases[command_key]:
            command_aliases[command_key].append(new_alias)
            save_command_aliases()
            return True
    return False

def normalize_command(message):
    """Normalizar comando usando sistema de alias"""
    message_lower = message.lower().strip()
    
    for command_key, aliases in command_aliases.items():
        for alias in aliases:
            if message_lower.startswith(alias.lower()):
                return command_key, message_lower, alias
    
    return None, message_lower, None

# === FUNCIONES DE UTILIDAD ===
def normalize_text(text):
    if not isinstance(text, str):
        return ""
    text = text.lower().strip()
    text = re.sub(r'[^\w\sáéíóúñü¿?¡!.,]', '', text)
    text = re.sub(r'\s+', ' ', text)
    return text

def load_all_knowledge():
    global INTENTS
    os.makedirs(KNOWLEDGE_BASE_PATH, exist_ok=True)
    json_files = glob.glob(f'{KNOWLEDGE_BASE_PATH}/**/*.json', recursive=True)
    all_intents = []
    for json_file in json_files:
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if 'intents' in data:
                    for intent in data['intents']:
                        intent['source_file'] = os.path.basename(json_file)
                        all_intents.append(intent)
                elif isinstance(data, list):
                    for intent in data:
                        intent['source_file'] = os.path.basename(json_file)
                        all_intents.append(intent)
                elif isinstance(data, dict) and 'patterns' in data:
                    data['source_file'] = os.path.basename(json_file)
                    all_intents.append(data)
        except Exception as e:
            print(f"❌ Error cargando {json_file}: {e}")
    INTENTS = all_intents
    print(f"✅ Intents cargados: {len(INTENTS)} desde {len(json_files)} archivos")

def setup_static_files():
    """Configurar archivos estáticos necesarios"""
    os.makedirs(STATIC_PATH, exist_ok=True)
    os.makedirs(IMAGES_PATH, exist_ok=True)
    
    # Archivos de imagen por defecto
    avatar_path = os.path.join(IMAGES_PATH, 'ania_avatar_friendly.png')
    background_path = os.path.join(IMAGES_PATH, 'chat_background_dark.png')
    
    if not os.path.exists(avatar_path):
        print(f"⚠️  Avatar no encontrado en: {avatar_path}")
        print("   Por favor, coloca 'ania_avatar_friendly.png' en static/images/")
    
    if not os.path.exists(background_path):
        print(f"⚠️  Fondo no encontrado en: {background_path}")
        print("   Por favor, coloca 'chat_background_dark.png' en static/images/")
    else:
        print(f"✅ Archivos de imagen configurados")

# === SISTEMA DE TAREAS ===
def add_task(task_text, priority="media", category="general"):
    """Agregar una nueva tarea con validación"""
    if not task_text or not task_text.strip():
        return None
    
    task_id = str(uuid.uuid4())[:8]
    new_task = {
        "id": task_id,
        "text": task_text.strip(),
        "priority": priority,
        "category": category,
        "completed": False,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "completed_at": None
    }
    tasks.append(new_task)
    save_tasks()
    return task_id

def complete_task(task_id):
    """Marcar tarea como completada con validación"""
    for task in tasks:
        if task["id"] == task_id and not task["completed"]:
            task["completed"] = True
            task["completed_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            save_tasks()
            return True, task["text"]
    return False, None

def delete_task(task_id):
    """Eliminar una tarea"""
    global tasks
    initial_count = len(tasks)
    tasks = [task for task in tasks if task["id"] != task_id]
    
    if len(tasks) != initial_count:
        save_tasks()
        return True
    return False

def get_tasks(filter_type="all"):
    """Obtener tareas con filtro"""
    if filter_type == "active":
        return [task for task in tasks if not task["completed"]]
    elif filter_type == "completed":
        return [task for task in tasks if task["completed"]]
    elif filter_type == "high":
        return [task for task in tasks if task["priority"] == "alta" and not task["completed"]]
    elif filter_type == "today":
        today = datetime.now().strftime("%Y-%m-%d")
        return [task for task in tasks if task["created_at"].startswith(today)]
    return tasks

def get_task_stats():
    """Obtener estadísticas de tareas"""
    active = len(get_tasks("active"))
    completed = len(get_tasks("completed"))
    high_priority = len(get_tasks("high"))
    return {
        "total": len(tasks),
        "active": active,
        "completed": completed,
        "high_priority": high_priority
    }

# === SISTEMA DE RESPUESTAS HÍBRIDO MEJORADO ===
def get_best_intent(user_message, emocion_usuario="neutral"):
    """Sistema híbrido mejorado: neuronal + tradicional + emocional"""
    
    # 1. PRIMERO: Usar modelo neuronal
    neural_response, confidence = predict_intent_neural(user_message)
    if neural_response and confidence > 0.65:
        return {
            'type': 'neural',
            'response': neural_response,
            'confidence': confidence,
            'source': 'Modelo H5',
            'emocion_usuario': emocion_usuario
        }
    
    # 2. SEGUNDO: Búsqueda semántica tradicional
    user_norm = normalize_text(user_message)
    user_words = set(user_norm.split())
    best_intent, best_score = None, 0
    
    for intent in INTENTS:
        for pattern in intent.get('patterns', []):
            p_norm = normalize_text(pattern)
            p_words = set(p_norm.split())
            common = user_words & p_words
            if common:
                score = len(common) / max(len(user_words), len(p_words), 1)
                if p_norm in user_norm:
                    score += 0.3
                if score > best_score:
                    best_score, best_intent = score, intent
    
    if best_intent and best_score > 0.4:
        # Usar selección emocional para las respuestas
        respuestas_base = best_intent.get('responses', ['Entiendo'])
        response = seleccionar_respuesta_emocional(respuestas_base, estado_actual_ania, emocion_usuario)
        
        return {
            'type': 'traditional',
            'response': response,
            'confidence': best_score,
            'source': 'Base de conocimiento',
            'emocion_usuario': emocion_usuario
        }
    
    return None

# === FUNCIONES DE USUARIO ===
def save_user_preferences():
    """Guardar preferencias del usuario"""
    prefs = {
        'user_name': user_name,
        'mood': PERSONALITY_TRAITS['mood'],
        'last_active': datetime.now().isoformat(),
        'estado_ania': estado_actual_ania
    }
    try:
        with open(USER_PREFS_FILE, 'w', encoding='utf-8') as f:
            json.dump(prefs, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"❌ Error guardando preferencias: {e}")

def load_user_preferences():
    """Cargar preferencias del usuario"""
    global user_name, estado_actual_ania
    try:
        if os.path.exists(USER_PREFS_FILE):
            with open(USER_PREFS_FILE, 'r', encoding='utf-8') as f:
                prefs = json.load(f)
                user_name = prefs.get('user_name', user_name)
                PERSONALITY_TRAITS['mood'] = prefs.get('mood', PERSONALITY_TRAITS['mood'])
                estado_actual_ania = prefs.get('estado_ania', estado_actual_ania)
                print(f"✅ Preferencias cargadas para: {user_name if user_name else 'Usuario nuevo'}")
    except Exception as e:
        print(f"❌ Error cargando preferencias: {e}")

# === MANEJO DE COMANDOS ESPECIALES MEJORADO ===
def handle_special_commands(user_message):
    global user_name, chat_history, tasks, PERSONALITY_TRAITS, command_aliases
    global estado_actual_ania, historial_conversacion
    
    command_key, message_lower, matched_alias = normalize_command(user_message)
    
    if not command_key:
        return None
    
    # ================= NUEVOS COMANDOS EMOCIONALES =================
    if command_key == "estado_emocional":
        energia_icon = "⚡" * (estado_actual_ania["energia"] // 2)
        empatia_icon = "💖" * (estado_actual_ania["empatia"] // 2)
        
        return f"""🎭 **ESTADO EMOCIONAL DE ANIA**

**Estado actual:**
• 💬 Tono: {estado_actual_ania["tono"]}
• {energia_icon} Energía: {estado_actual_ania["energia"]}/10
• {empatia_icon} Empatía: {estado_actual_ania["empatia"]}/10
• 🔍 Curiosidad: {estado_actual_ania["curiosidad"]}/10
• 🧠 Profundidad: {estado_actual_ania["profundidad"]}/10

**Última actualización:** {estado_actual_ania["ultima_actualizacion"][11:16]}

**Interpretación:**
{"> Mi energía está alta, ¡estoy lista para ayudarte! ⚡" if estado_actual_ania["energia"] > 7 else 
  "> Energía normal para una conversación tranquila ✨" if estado_actual_ania["energia"] > 4 else 
  "> Me estoy calmando, ¿hablamos de algo relajante? ☕"}

💡 *Ania se adapta emocionalmente a tus interacciones*"""
    
    elif command_key == "historial":
        if not historial_conversacion:
            return "📝 **Aún no hay historial emocional registrado**\n💬 Comienza a conversar para construir contexto."
        
        temas_recurrentes = []
        for i in range(1, min(4, len(historial_conversacion))):
            tema = detectar_tema_recurrente(historial_conversacion, i*2)
            if tema:
                temas_recurrentes.append(tema)
        
        tendencia = detectar_tendencia_emocional(historial_conversacion)
        
        response = f"""🧠 **CONTEXTO CONVERSACIONAL**

**Resumen del historial:**
• 📊 Interacciones: {len(historial_conversacion)}
• 🎯 Tendencias emocionales: {tendencia}
• 🔄 Última interacción: {historial_conversacion[-1].get('timestamp', 'N/A')[11:16]}

**Temas recurrentes detectados:**
"""
        if temas_recurrentes:
            for tema in set(temas_recurrentes):
                response += f"• #{tema}\n"
        else:
            response += "• No se detectaron temas recurrentes aún\n"
        
        response += f"""
**Últimas emociones detectadas:**
"""
        ultimas = historial_conversacion[-3:] if len(historial_conversacion) >= 3 else historial_conversacion
        for i, interaccion in enumerate(reversed(ultimas), 1):
            emocion = interaccion.get('emocion_detectada', 'neutral')
            emocion_icon = "😊" if emocion == "alegria" else "😢" if emocion == "tristeza" else "😠" if emocion == "ira" else "😨" if emocion == "miedo" else "🤔" if emocion == "curiosidad" else "😐"
            response += f"{i}. {emocion_icon} {emocion}\n"
        
        return response
    
    # COMANDOS DE TAREAS
    elif command_key == "agregar_tarea":
        parts = message_lower.split(' ', 1)
        if len(parts) > 1:
            task_text = parts[1]
            priority = "media"
            category = "general"
            
            if "alta" in task_text.lower() or "importante" in task_text.lower() or "urgente" in task_text.lower():
                priority = "alta"
                task_text = task_text.replace("alta", "").replace("importante", "").replace("urgente", "").strip()
            elif "baja" in task_text.lower() or "opcional" in task_text.lower():
                priority = "baja"
                task_text = task_text.replace("baja", "").replace("opcional", "").strip()
            
            task_id = add_task(task_text, priority, category)
            if task_id:
                priority_icon = "🔴" if priority == "alta" else "🟡" if priority == "media" else "🟢"
                return f"{priority_icon} **Tarea agregada** (ID: `{task_id}`)\n📝 *{task_text}*\n📊 Prioridad: {priority}"
        else:
            return "Por favor, especifica la tarea. Ejemplo: `/agregar_tarea Comprar leche`"
    
    elif command_key == "tareas":
        active_tasks = get_tasks("active")
        if not active_tasks:
            return "📋 **¡No tienes tareas pendientes!** 🎉\nUsa `/agregar_tarea [tu tarea]` para añadir una."
        
        stats = get_task_stats()
        response = f"📋 **TUS TAREAS PENDIENTES** ({stats['active']} tareas)\n"
        
        for i, task in enumerate(active_tasks[:15], 1):
            priority_icon = "🔴" if task["priority"] == "alta" else "🟡" if task["priority"] == "media" else "🟢"
            created_date = task["created_at"][:10] if task["created_at"] else "N/A"
            response += f"{i}. {priority_icon} {task['text']}\n   📌 ID: `{task['id']}` | 🗓️ {created_date}\n"
        
        if stats['high_priority'] > 0:
            response += f"\n⚠️ **Tienes {stats['high_priority']} tarea(s) de alta prioridad**"
        
        if len(active_tasks) > 15:
            response += f"\n📄 Mostrando 15 de {len(active_tasks)} tareas."
        
        return response
    
    elif command_key == "completar_tarea":
        parts = message_lower.split(' ')
        if len(parts) > 1:
            task_id = parts[1]
            success, task_text = complete_task(task_id)
            if success:
                # Actualizar estado emocional positivo por completar tarea
                estado_actual_ania["energia"] = min(10, estado_actual_ania["energia"] + 1)
                return f"✅ **¡Tarea completada!** 🎊\n📝 *{task_text}*\n🏆 ¡Buen trabajo!"
            else:
                return f"❌ No se encontró la tarea con ID: `{task_id}`"
        else:
            return "Por favor, especifica el ID de la tarea. Ejemplo: `/completar_tarea abc123`"
    
    elif command_key == "eliminar_tarea":
        parts = message_lower.split(' ')
        if len(parts) > 1:
            task_id = parts[1]
            if delete_task(task_id):
                return f"🗑️ **Tarea eliminada**\nID: `{task_id}`\n💾 Cambios guardados."
            else:
                return f"❌ No se encontró la tarea con ID: `{task_id}`"
        else:
            return "Por favor, especifica el ID de la tarea. Ejemplo: `/eliminar_tarea abc123`"
    
    elif command_key == "tareas_completadas":
        completed_tasks = get_tasks("completed")
        if not completed_tasks:
            return "📝 **No hay tareas completadas recientemente.**"
        
        response = "✅ **TAREAS COMPLETADAS**\n"
        completed_tasks.sort(key=lambda x: x.get("completed_at", ""), reverse=True)
        
        for i, task in enumerate(completed_tasks[:10], 1):
            completed_date = task["completed_at"][:16] if task["completed_at"] else "N/A"
            response += f"{i}. {task['text']}\n   🏁 Completada: {completed_date}\n"
        
        if len(completed_tasks) > 10:
            response += f"\n... y {len(completed_tasks) - 10} más"
        
        return response
    
    elif command_key == "limpiar_tareas":
        task_count = len(tasks)
        tasks.clear()
        save_tasks()
        return f"🧹 **Todas las tareas han sido eliminadas**\n🗑️ {task_count} tareas eliminadas"
    
    # NUEVO COMANDO: INFORMACIÓN DEL MODELO
    elif command_key == "modelo":
        model_loaded = neural_model is not None
        vocab_size = len(tokenizer.word_index) if tokenizer else 0
        classes = len(label_encoder.classes_) if label_encoder else 0
        
        return f"""🧠 **INFORMACIÓN DEL MODELO NEURONAL**

**Estado:** {'✅ Cargado' if model_loaded else '❌ No cargado'}
**Arquitectura:** {PERSONALITY_TRAITS['model_info']['architecture']}
**Tipo:** {PERSONALITY_TRAITS['model_info']['type']}
**Precisión:** {PERSONALITY_TRAITS['model_info']['accuracy']}
**Entrenamiento:** {PERSONALITY_TRAITS['model_info']['training_samples']}
**Idiomas:** {PERSONALITY_TRAITS['model_info']['languages']}

**Estadísticas:**
• Vocabulario: {vocab_size} palabras
• Clases: {classes} intenciones
• Secuencia máxima: {max_sequence_length} tokens

**Tecnología:**
• TensorFlow/Keras backend
• Embeddings personalizados
• Mecanismo de atención
• Regularización L2

**Ventajas:**
1. Entiende sinónimos y variaciones
2. Contexto conversacional
3. Mejora con el tiempo
4. Respuestas más naturales

💡 *Usa `/estado` para ver estadísticas en tiempo real*"""
    
    # COMANDOS EXISTENTES MEJORADOS
    elif command_key == "ayuda":
        return f"""
🤖 **COMANDOS DISPONIBLES** 🤖

**🧠 IA Y MODELO:**
- `/modelo` - Información del modelo neuronal
- `/estado` - Estado completo del sistema

**🎭 SISTEMA EMOCIONAL:**
- `/emocion` - Estado emocional de Ania
- `/historial` - Contexto y memoria conversacional

**📋 SISTEMA DE TAREAS:**
- `/tareas` - Muestra tus tareas pendientes
- `/agregar_tarea [texto]` - Agrega una nueva tarea
- `/completar_tarea [ID]` - Marca tarea como completada
- `/eliminar_tarea [ID]` - Elimina una tarea
- `/tareas_completadas` - Muestra tareas completadas
- `/limpiar_tareas` - Elimina todas las tareas

**🌐 CONEXIÓN:**
- `/conexion` - Muestra cómo conectarte desde otros dispositivos

**🔧 GENERALES:**
- `/nombre [tu nombre]` - Establece tu nombre
- `/chiste` - Cuento un chiste
- `/cita` - Una cita inspiradora
- `/hora` - Hora actual
- `/clima` - Información del clima
- `/limpiar` - Limpia el historial
- `/modo [modo]` - Cambia mi modo
- `/recargar` - Recarga conocimientos
- `/personalidad` - Conoce mi personalidad

**💡 CONSEJO:** ¡Los comandos tienen múltiples alias!
💾 **Persistencia:** Todas las tareas se guardan automáticamente.
"""
    
    elif command_key == "nombre":
        parts = message_lower.split(' ', 1)
        if len(parts) > 1:
            user_name = parts[1]
            save_user_preferences()
            return f"¡Encantada de conocerte, {user_name}! 😊\n💾 Tu nombre ha sido guardado."
        else:
            return "Por favor, dime tu nombre. Ejemplo: `/nombre Juan`"

    elif command_key == "chiste":
        jokes = [
            "¿Qué le dice un semáforo a otro? ¡No me mires, me estoy cambiando! 🚦",
            "¿Por qué los pájaros no usan Facebook? ¡Porque ya tienen Twitter! 🐦",
            "¿Cómo se despiden los químicos? Ácido un placer 👋",
            "¿Qué hace una abeja en el gimnasio? ¡Zum-ba! 🐝"
        ]
        return f"{random.choice(jokes)}\n\n¿Quieres otro? Usa `/chiste` nuevamente 😊"

    elif command_key == "cita":
        quotes = [
            "✨ **La vida es lo que pasa mientras estás ocupado haciendo otros planes.** - John Lennon",
            "🌟 **El único modo de hacer un gran trabajo es amar lo que haces.** - Steve Jobs",
            "📝 **El momento para comenzar es ahora.** - Ania",
            "🚀 **El futuro depende de lo que hagas hoy.** - Mahatma Gandhi"
        ]
        return random.choice(quotes)

    elif command_key == "hora":
        now = datetime.now()
        return f"🕐 **Hora actual:** {now.strftime('%H:%M:%S')}\n📅 **Fecha:** {now.strftime('%d/%m/%Y')}\n🗓️ **Día:** {now.strftime('%A')}"

    elif command_key == "clima":
        weather_options = [
            {"type": "soleado ☀️", "temp": random.randint(22, 30), "humidity": random.randint(30, 50)},
            {"type": "lluvioso 🌧️", "temp": random.randint(15, 22), "humidity": random.randint(70, 90)},
            {"type": "nublado ☁️", "temp": random.randint(18, 25), "humidity": random.randint(50, 70)},
            {"type": "parcialmente nublado ⛅", "temp": random.randint(20, 28), "humidity": random.randint(40, 60)}
        ]
        weather = random.choice(weather_options)
        return f"""🌤️ **Información del clima:**
• ⛅ **Estado:** {weather['type']}
• 🌡️ **Temperatura:** {weather['temp']}°C
• 💧 **Humedad:** {weather['humidity']}%
• 💨 **Viento:** {random.randint(0, 20)} km/h
📍 **Ubicación:** Simulada"""

    elif command_key == "estado":
        files_count = len(glob.glob(f'{KNOWLEDGE_BASE_PATH}/**/*.json', recursive=True))
        stats = get_task_stats()
        local_ip = get_local_ip()
        network_ips = get_all_network_ips()
        model_loaded = neural_model is not None
        
        return f"""📊 **ESTADO DEL SISTEMA**

**🧠 Chatbot IA:**
• Nombre: {PERSONALITY_TRAITS['name']}
• Modo: {PERSONALITY_TRAITS['mood']}
• Modelo neuronal: {'✅ Cargado' if model_loaded else '❌ No cargado'}
• Intents: {len(INTENTS)} (de {files_count} archivos)
• Respuestas neuronales: {len(model_responses)}

**🎭 Sistema Emocional:**
• Tono: {estado_actual_ania['tono']}
• Energía: {estado_actual_ania['energia']}/10
• Empatía: {estado_actual_ania['empatia']}/10
• Historial: {len(historial_conversacion)} interacciones

**🌐 Conexión:**
• IP Local: {local_ip}
• IPs de red: {', '.join(network_ips) if network_ips else 'No detectadas'}
• Puerto: 5000

**📋 Sistema de Tareas:**
• Total: {stats['total']} tareas
• Pendientes: {stats['active']}
• Completadas: {stats['completed']}
• Alta prioridad: {stats['high_priority']}

**💬 Conversación:**
• Historial: {len(chat_history)} mensajes
• Usuario: {'✅ ' + user_name if user_name else '❌ No configurado'}
• Tiempo activo: {int((time.time() - start_time) / 60)} minutos
"""

    elif command_key == "recargar":
        old_intents = len(INTENTS)
        old_tasks = len(tasks)
        
        load_all_knowledge()
        load_tasks()
        load_command_aliases()
        model_reloaded = load_neural_model()
        
        return f"""🔄 **Sistema recargado exitosamente**

• 📚 Intents: {old_intents} → {len(INTENTS)}
• 📋 Tareas: {old_tasks} → {len(tasks)} (persistidas)
• 🔤 Alias: {len(command_aliases)} cargados
• 🧠 Modelo neuronal: {'✅ Recargado' if model_reloaded else '❌ Error'}
• 🎭 Estado emocional: Conservado

💾 Todos los datos han sido recargados desde disco."""

    elif command_key == "personalidad":
        return f"""🌟 **SOY {PERSONALITY_TRAITS['name'].upper()}** 😊

**Sobre mí:**
Soy tu asistente virtual con sistema de tareas persistente, inteligencia neuronal y capacidad emocional.
Mi modelo ha sido entrenado con deep learning para entenderte mejor y adaptarme a tu estado de ánimo.

**Características principales:**
• 🧠 **Modelo neuronal H5** - Entrenado con miles de conversaciones
• 📋 **Gestión de tareas persistente** - Nunca pierdas tus tareas
• 🔤 **Sistema de alias** - Usa comandos como prefieras
• 🔍 **Búsqueda inteligente** - Entiendo lo que necesitas
• 🎭 **Sistema emocional** - Me adapto a tu estado de ánimo
• 💾 **Persistencia total** - Todo se guarda automáticamente
• 🧩 **Contexto conversacional** - Recuerdo lo que hablamos

**Modos disponibles:**
• 😊 **Amigable** - Conversacional y amable
• 💼 **Profesional** - Directo y eficiente
• 🎉 **Divertido** - Juguetón y entretenido

**Estado emocional actual:**
• Energía: {estado_actual_ania['energia']}/10
• Empatía: {estado_actual_ania['empatia']}/10
• Curiosidad: {estado_actual_ania['curiosidad']}/10

¡Prueba mis comandos con `/ayuda`!"""

    elif command_key == "modo":
        parts = message_lower.split(' ', 1)
        if len(parts) > 1:
            new_mode = parts[1].lower()
            if new_mode in ['amigable', 'friendly']:
                PERSONALITY_TRAITS['mood'] = 'amigable'
                PERSONALITY_TRAITS['avatar'] = 'ania_avatar_friendly.png'
                estado_actual_ania["tono"] = "cálido"
                estado_actual_ania["empatia"] = 9
                mode_name = "AMIGABLE"
                emoji = "😊"
            elif new_mode in ['profesional', 'professional']:
                PERSONALITY_TRAITS['mood'] = 'profesional'
                PERSONALITY_TRAITS['avatar'] = 'ania_avatar_professional.png'
                estado_actual_ania["tono"] = "directo"
                estado_actual_ania["profundidad"] = 8
                mode_name = "PROFESIONAL"
                emoji = "💼"
            elif new_mode in ['divertido', 'fun']:
                PERSONALITY_TRAITS['mood'] = 'divertido'
                PERSONALITY_TRAITS['avatar'] = 'ania_avatar_fun.png'
                estado_actual_ania["tono"] = "juguetón"
                estado_actual_ania["energia"] = 9
                mode_name = "DIVERTIDO"
                emoji = "🎉"
            else:
                return "Modos disponibles: amigable, profesional, divertido"
            
            save_user_preferences()
            return f"{emoji} **Modo {mode_name} activado**\n💾 Preferencia guardada\n🎭 Estado emocional actualizado"
        else:
            return "Por favor, especifica el modo. Ejemplo: `/modo amigable`"

    elif command_key == "limpiar":
        message_count = len(chat_history)
        chat_history.clear()
        return f"🗑️ **Historial de chat limpiado**\n💬 {message_count} mensajes eliminados"

    elif command_key == "conexion":
        local_ip = get_local_ip()
        network_ips = get_all_network_ips()
        
        response = f"""🌐 **INFORMACIÓN DE CONEXIÓN**

**Direcciones para acceder a Ania:**

🔗 **Desde este dispositivo:**
• http://localhost:5000
• http://127.0.0.1:5000

🌍 **Desde tu red local (WiFi):**
"""
        
        if network_ips:
            for ip in network_ips:
                response += f"• http://{ip}:5000\n"
        else:
            response += "• No se detectaron IPs de red\n"
        
        response += f"""
📡 **Desde datos móviles:**
• Usa tu IP pública (puede cambiar)
• Verifica la IP en tu dispositivo móvil

💡 **Consejos:**
1. En WiFi: Usa la IP local
2. En datos móviles: La conexión puede cambiar de IP
3. Si cambias de red, actualiza la URL
4. Puerto: 5000 (siempre)

⚠️ **Nota:** Con datos móviles, tu IP puede cambiar dinámicamente.
   Usa `/conexion` para obtener la dirección actual."""
        
        return response
    
    # Comando para agregar nuevos alias
    elif message_lower.startswith('/alias ') or message_lower.startswith('/nuevo_alias '):
        parts = user_message.split(' ', 2)
        if len(parts) == 3:
            command = parts[1]
            new_alias = parts[2]
            if add_command_alias(command, new_alias):
                return f"✅ **Nuevo alias agregado**\n🔤 Comando: `{command}`\n✨ Alias: `{new_alias}`\n💾 Alias guardado permanentemente"
            else:
                return f"❌ No se pudo agregar el alias\nℹ️ Comando `{command}` no existe"
        else:
            return "Uso: `/alias [comando] [nuevo_alias]`\nEjemplo: `/alias tareas /mis_tareas_pendientes`"

    return None

# === RESPUESTA PRINCIPAL MEJORADA ===
def get_response_ania(user_message):
    global user_name, chat_history, estado_actual_ania, historial_conversacion
    
    if not user_message.strip():
        greeting = random.choice(PERSONALITY_TRAITS['responses']['greeting'])
        return f"{greeting} {f', {user_name}!' if user_name else '!'}"

    cmd_resp = handle_special_commands(user_message)
    if cmd_resp:
        return cmd_resp

    # ========== ANÁLISIS EMOCIONAL DEL USUARIO ==========
    emocion_usuario, intensidad = analizar_emocion_texto(user_message)
    
    # Actualizar historial conversacional
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    historial_conversacion.append({
        "usuario": user_message,
        "timestamp": timestamp,
        "emocion_detectada": emocion_usuario,
        "intensidad": intensidad
    })
    
    # Mantener historial manejable
    if len(historial_conversacion) > 50:
        historial_conversacion.pop(0)
    
    # Actualizar estado emocional de Ania basado en el usuario
    actualizar_estado_ania(user_message, emocion_usuario)
    
    # ========== INTENTAR RESPUESTA CONTEXTUAL ==========
    respuesta_contextual = responder_con_contexto(user_message, historial_conversacion)
    if respuesta_contextual:
        # Ajustar respuesta contextual con estado emocional
        respuesta_final = seleccionar_respuesta_emocional(
            [respuesta_contextual], 
            estado_actual_ania, 
            emocion_usuario
        )
        return respuesta_final
    
    # ========== DETECCIÓN DE SALUDOS Y DESPEDIDAS ==========
    lower_msg = user_message.lower()
    if any(w in lower_msg for w in ['hola', 'hi', 'hello', 'buenos días', 'buenas tardes', 'buenas noches']):
        name_part = f", {user_name}!" if user_name else "!"
        
        # Ajustar saludo según estado emocional
        if estado_actual_ania["energia"] > 8:
            greeting = f"¡Hola{name_part} ¡Qué energía tienes hoy! ⚡"
        elif estado_actual_ania["empatia"] > 8:
            greeting = f"¡Hola{name_part} Me alegra verte 😊"
        else:
            greeting = random.choice(PERSONALITY_TRAITS['responses']['greeting']) + name_part
        
        return f"{greeting}\n🧠 Usa `/modelo` para ver información de mi IA"
    
    if any(w in lower_msg for w in ['adiós', 'adios', 'hasta pronto', 'me voy', 'chao', 'bye', 'nos vemos']):
        farewell = random.choice(PERSONALITY_TRAITS['responses']['farewell'])
        if user_name:
            farewell += f", {user_name}"
        auto_save_tasks()
        return farewell + " 💾 (Tareas guardadas)"
    
    if any(w in lower_msg for w in ['gracias', 'thanks', 'thank you', 'te lo agradezco']):
        thanks = random.choice(PERSONALITY_TRAITS['responses']['thanks'])
        if user_name:
            thanks += f", {user_name}"
        
        # Aumentar empatía cuando agradecen
        estado_actual_ania["empatia"] = min(10, estado_actual_ania["empatia"] + 1)
        return thanks

    # ========== DETECCIÓN DE TAREAS ==========
    task_keywords = ['tarea', 'tareas', 'pendiente', 'hacer', 'completar', 'lista', 'organizar', 'recordatorio']
    if any(keyword in lower_msg for keyword in task_keywords):
        active_tasks = get_tasks("active")
        if active_tasks:
            return f"Tienes {len(active_tasks)} tareas pendientes. 💡 Usa `/tareas` para verlas o `/agregar_tarea` para añadir más.\n💾 Todas las tareas se guardan automáticamente."
        else:
            return "¡Genial! No tienes tareas pendientes. 😊 ¿Quieres agregar una con `/agregar_tarea [tu tarea]`?"

    # ========== SISTEMA HÍBRIDO CON EMOCIONES ==========
    intent_result = get_best_intent(user_message, emocion_usuario)
    
    if intent_result:
        response = intent_result['response']
        
        # Añadir información de la fuente si es en modo debug
        if user_name and user_name.lower() == 'debug':
            response += f"\n\n🔍 *Fuente: {intent_result['source']}*"
            response += f"\n🔍 *Confianza: {intent_result['confidence']:.2%}*"
            response += f"\n🔍 *Tipo: {intent_result['type']}*"
            response += f"\n🔍 *Emoción detectada: {emocion_usuario} ({intensidad})*"
        
        # Añadir emojis según el modo y emoción
        if PERSONALITY_TRAITS['mood'] == 'amigable':
            response += " 😊"
        elif PERSONALITY_TRAITS['mood'] == 'divertido':
            response += " ✨"
        elif PERSONALITY_TRAITS['mood'] == 'profesional':
            response += " 📊"
        
        # Adaptar respuesta a emoción del usuario
        if emocion_usuario == "tristeza" and intensidad > 2:
            response = f"💙 {response}\n*Si necesitas hablar, estoy aquí para escucharte.*"
        elif emocion_usuario == "alegria" and intensidad > 2:
            response = f"🎉 {response}\n*¡Me alegra verte tan feliz!*"
        
        return response
    
    # ========== RESPUESTA POR DEFECTO INTELIGENTE ==========
    defaults = {
        'amigable': [
            f"Mi modelo neuronal está procesando tu pregunta{' ' + user_name if user_name else ''}... 🤔",
            f"Interesante consulta{' ' + user_name if user_name else ''}. ¿Te gustaría que profundice en algún tema específico?",
            f"Puedo ayudarte con mi IA entrenada en miles de conversaciones{' ' + user_name if user_name else ''}. ¿En qué necesitas ayuda?"
        ],
        'profesional': [
            "Mi red neuronal está analizando tu consulta. ¿Podrías proporcionar más detalles?",
            "Procesando tu pregunta con algoritmos de deep learning... ¿Necesitas información específica?",
            "Mi modelo ha sido entrenado para asistirte. Por favor, formula tu pregunta de manera más específica para una respuesta óptima."
        ],
        'divertido': [
            "¡Vaya pregunta interesante! 🎯 Mi cerebro artificial está haciendo cálculos...",
            "Procesando con mis neuronas digitales... ⚡ Mientras tanto, ¿sabías que fui entrenada con miles de conversaciones?",
            "¡Interesante! Mi LSTM interno está trabajando... 🧠 Prueba preguntarme algo complejo!"
        ]
    }
    
    respuesta_base = random.choice(defaults.get(PERSONALITY_TRAITS['mood'], defaults['amigable']))
    
    # Añadir contexto emocional si hay
    if emocion_usuario != "neutral" and intensidad > 1:
        if emocion_usuario == "curiosidad":
            respuesta_base += "\n🔍 Veo que tienes curiosidad, ¡me encanta!"
        elif emocion_usuario == "ira":
            respuesta_base += "\n🧘 Trato de entender tu frustración..."
    
    return respuesta_base

# ================= NUEVAS RUTAS API EMOCIONALES =================

@app.route('/api/emotional/state')
def get_emotional_state():
    """Obtener estado emocional de Ania"""
    return jsonify({
        'success': True,
        'emotional_state': estado_actual_ania,
        'personality': PERSONALITY_TRAITS['mood'],
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/emotional/analyze', methods=['POST'])
def analyze_emotion():
    """Analizar emoción de un texto"""
    try:
        data = request.get_json()
        text = data.get('text', '')
        
        emocion, intensidad = analizar_emocion_texto(text)
        
        return jsonify({
            'success': True,
            'text': text,
            'emotion': emocion,
            'intensity': intensidad,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/emotional/history')
def get_emotion_history():
    """Obtener historial emocional"""
    limit = int(request.args.get('limit', 10))
    return jsonify({
        'success': True,
        'history': historial_conversacion[-limit:] if historial_conversacion else [],
        'total': len(historial_conversacion),
        'trend': detectar_tendencia_emocional(historial_conversacion),
        'recurrent_topic': detectar_tema_recurrente(historial_conversacion)
    })

# === RUTAS FLASK EXISTENTES (MODIFICADAS) ===
@app.route('/')
def home():
    return render_template('chat.html')

@app.route('/chat', methods=['POST'])
def chat():
    global chat_history, user_name, tasks, estado_actual_ania, historial_conversacion
    
    try:
        data = request.get_json()
        user_message = data.get('message', '').strip()
        chat_history.append({'user': user_message, 'time': datetime.now().strftime('%H:%M:%S')})
        if len(chat_history) > 100:
            chat_history.pop(0)
        
        response = get_response_ania(user_message)
        chat_history.append({'bot': response, 'time': datetime.now().strftime('%H:%M:%S')})
        
        # Guardar automáticamente cada 5 mensajes
        if len(chat_history) % 5 == 0:
            auto_save_tasks()
        
        # Obtener emoción actual del usuario
        emocion_usuario, intensidad = analizar_emocion_texto(user_message)
        
        return jsonify({
            'response': response,
            'user_name': user_name,
            'mood': PERSONALITY_TRAITS['mood'],
            'avatar': PERSONALITY_TRAITS['avatar'],
            'timestamp': datetime.now().isoformat(),
            'tasks_count': len(tasks),
            'emotional_state': estado_actual_ania,
            'user_emotion': emocion_usuario,
            'emotion_intensity': intensidad,
            'conversation_context': len(historial_conversacion)
        })
    except Exception as e:
        print(f"❌ Error en /chat: {e}")
        return jsonify({'response': 'Lo siento, hubo un error procesando tu mensaje. 😕'}), 500

# === APIs para Tareas ===
@app.route('/api/tasks', methods=['GET'])
def get_all_tasks():
    """Obtener todas las tareas con filtros"""
    try:
        filter_type = request.args.get('filter', 'all')
        filtered_tasks = get_tasks(filter_type)
        
        return jsonify({
            'success': True,
            'count': len(filtered_tasks),
            'tasks': filtered_tasks,
            'filter': filter_type,
            'stats': get_task_stats()
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/tasks', methods=['POST'])
def create_task():
    """Crear una nueva tarea"""
    try:
        data = request.get_json()
        task_text = data.get('text', '').strip()
        priority = data.get('priority', 'media')
        category = data.get('category', 'general')
        
        if not task_text:
            return jsonify({'success': False, 'error': 'El texto de la tarea es requerido'}), 400
        
        task_id = add_task(task_text, priority, category)
        
        # Actualizar estado emocional positivo por crear tarea
        estado_actual_ania["energia"] = min(10, estado_actual_ania["energia"] + 1)
        
        return jsonify({
            'success': True,
            'message': 'Tarea creada exitosamente',
            'task_id': task_id,
            'task_count': len(tasks)
        }), 201
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/tasks/<task_id>/complete', methods=['PUT'])
def mark_task_complete(task_id):
    """Marcar tarea como completada"""
    try:
        success, task_text = complete_task(task_id)
        if success:
            # Actualizar estado emocional positivo por completar tarea
            estado_actual_ania["energia"] = min(10, estado_actual_ania["energia"] + 1)
            
            return jsonify({
                'success': True,
                'message': f'Tarea {task_id} marcada como completada',
                'task_text': task_text
            })
        else:
            return jsonify({'success': False, 'error': 'Tarea no encontrada'}), 404
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/tasks/<task_id>', methods=['DELETE'])
def remove_task(task_id):
    """Eliminar una tarea"""
    try:
        if delete_task(task_id):
            return jsonify({
                'success': True,
                'message': f'Tarea {task_id} eliminada',
                'remaining_tasks': len(tasks)
            })
        else:
            return jsonify({'success': False, 'error': 'Tarea no encontrada'}), 404
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# === APIs del Sistema ===
@app.route('/api/status')
def status():
    """Obtener estado completo del sistema"""
    stats = get_task_stats()
    local_ip = get_local_ip()
    network_ips = get_all_network_ips()
    
    # Información del modelo neuronal
    model_stats = {
        'loaded': neural_model is not None,
        'type': 'H5 (TensorFlow/Keras)',
        'vocabulary': len(tokenizer.word_index) if tokenizer else 0,
        'classes': len(label_encoder.classes_) if label_encoder else 0,
        'max_sequence': max_sequence_length,
        'architecture': PERSONALITY_TRAITS['model_info']['architecture'],
        'accuracy': PERSONALITY_TRAITS['model_info']['accuracy']
    }
    
    # Información emocional
    emotion_stats = {
        'current_state': estado_actual_ania,
        'history_size': len(historial_conversacion),
        'emotional_trend': detectar_tendencia_emocional(historial_conversacion),
        'recurrent_topic': detectar_tema_recurrente(historial_conversacion)
    }
    
    return jsonify({
        'system': {
            'name': PERSONALITY_TRAITS['name'],
            'version': '3.1 (Neural + Emotional Edition)',
            'mood': PERSONALITY_TRAITS['mood'],
            'model_type': 'Deep Learning H5 + Sistema Emocional'
        },
        'emotional_system': emotion_stats,
        'neural_model': model_stats,
        'network': {
            'local_ip': local_ip,
            'network_ips': network_ips,
            'port': 5000,
            'host': server_ip
        },
        'stats': {
            'intents_loaded': len(INTENTS),
            'neural_responses': len(model_responses),
            'tasks': stats,
            'chat_history_count': len(chat_history),
            'command_aliases': len(command_aliases),
            'uptime_minutes': int((time.time() - start_time) / 60)
        },
        'persistence': {
            'tasks_file': TASKS_FILE,
            'aliases_file': ALIAS_FILE,
            'user_prefs_file': USER_PREFS_FILE,
            'tasks_loaded': len(tasks),
            'aliases_loaded': len(command_aliases)
        }
    })

@app.route('/api/model/info')
def model_info():
    """Obtener información detallada del modelo neuronal"""
    model_loaded = neural_model is not None
    vocab_size = len(tokenizer.word_index) if tokenizer else 0
    classes = len(label_encoder.classes_) if label_encoder else 0
    
    # Verificar archivos
    files_exist = {}
    if os.path.exists(MODEL_H5_PATH):
        model_files = ['ania_neural_model.h5', 'ania_model_metadata.json', 
                      'ania_responses.json', 'ania_tokenizer.pkl', 
                      'ania_label_encoder.pkl', 'training_report.json']
        for file in model_files:
            files_exist[file] = os.path.exists(os.path.join(MODEL_H5_PATH, file))
    
    return jsonify({
        'model': {
            'name': 'Ania Neural Model v3.1',
            'type': 'Deep Learning LSTM + Sistema Emocional',
            'loaded': model_loaded,
            'path': MODEL_H5_PATH,
            'files': files_exist,
            'metadata': model_metadata,
            'personality': PERSONALITY_TRAITS['model_info']
        },
        'performance': {
            'loaded': model_loaded,
            'tokenizer_loaded': tokenizer is not None,
            'encoder_loaded': label_encoder is not None,
            'vocabulary_size': vocab_size,
            'classes': classes,
            'max_sequence_length': max_sequence_length
        },
        'emotional_system': {
            'enabled': True,
            'state': estado_actual_ania,
            'history_size': len(historial_conversacion),
            'word_lists': {
                'positive_words': len(palabras_positivas),
                'sad_words': len(palabras_tristes),
                'anger_words': len(palabras_ira),
                'fear_words': len(palabras_miedo),
                'curiosity_words': len(palabras_curiosidad)
            }
        }
    })

@app.route('/api/model/predict', methods=['POST'])
def model_predict():
    """Endpoint para probar el modelo neuronal directamente"""
    try:
        data = request.get_json()
        text = data.get('text', '')
        
        if not text:
            return jsonify({'error': 'Texto requerido'}), 400
        
        # Usar el modelo neuronal
        response, confidence = predict_intent_neural(text)
        
        # Analizar emoción
        emocion, intensidad = analizar_emocion_texto(text)
        
        return jsonify({
            'success': True,
            'input': text,
            'processed_input': preprocess_text(text),
            'prediction': response,
            'confidence': float(confidence) if confidence else 0.0,
            'emotion_detected': emocion,
            'emotion_intensity': intensidad,
            'model_used': 'neural_h5',
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/config')
def config():
    """Obtener configuración del sistema"""
    return jsonify({
        'knowledge_base_path': KNOWLEDGE_BASE_PATH,
        'model_h5_path': MODEL_H5_PATH,
        'tasks_file': TASKS_FILE,
        'aliases_file': ALIAS_FILE,
        'user_prefs_file': USER_PREFS_FILE,
        'images_path': IMAGES_PATH,
        'static_path': STATIC_PATH,
        'personality': PERSONALITY_TRAITS,
        'emotional_system': {
            'enabled': True,
            'current_state': estado_actual_ania,
            'conversation_history': len(historial_conversacion)
        },
        'persistence': {
            'enabled': True,
            'auto_save': True
        }
    })

@app.route('/api/network')
def network_info():
    """Obtener información de red"""
    local_ip = get_local_ip()
    network_ips = get_all_network_ips()
    
    return jsonify({
        'local_ip': local_ip,
        'network_ips': network_ips,
        'access_urls': [
            "http://localhost:5000",
            "http://127.0.0.1:5000",
            *[f"http://{ip}:5000" for ip in ([local_ip] + network_ips) if ip]
        ],
        'port': 5000
    })

@app.route('/api/aliases', methods=['GET'])
def get_aliases():
    """Obtener todos los alias de comandos"""
    return jsonify({
        'aliases': command_aliases,
        'count': len(command_aliases)
    })

@app.route('/api/chat/history', methods=['GET'])
def get_chat_history():
    """Obtener historial de chat"""
    limit = int(request.args.get('limit', 50))
    return jsonify({
        'history': chat_history[-limit:] if chat_history else [],
        'total': len(chat_history),
        'user_name': user_name
    })

@app.route('/api/system/commands', methods=['GET'])
def get_available_commands():
    """Obtener lista de comandos disponibles"""
    return jsonify({
        'commands': {
            'neural': [
                '/modelo', '/model', '/ia', '/ai'
            ],
            'emotional': [
                '/emocion', '/estado_emocional', '/historial', '/contexto'
            ],
            'tasks': [
                '/tareas', '/agregar_tarea [texto]', '/completar_tarea [ID]',
                '/eliminar_tarea [ID]', '/tareas_completadas', '/limpiar_tareas'
            ],
            'network': [
                '/conexion', '/connection'
            ],
            'general': [
                '/ayuda', '/nombre [nombre]', '/chiste', '/cita',
                '/hora', '/clima', '/limpiar', '/estado',
                '/modo [modo]', '/recargar', '/personalidad', '/alias'
            ]
        }
    })

@app.route('/static/images/<path:filename>')
def serve_image(filename):
    return send_from_directory(IMAGES_PATH, filename)

# === INICIALIZACIÓN ===
if __name__ == '__main__':
    print("=" * 70)
    print("🧠 ANIA CHATBOT - Versión Neural 3.1")
    print("⚡ Modelo H5 con Deep Learning + Sistema Emocional")
    print("📡 Compatible con WiFi y Datos Móviles")
    print("💾 Sistema de Persistencia Avanzado")
    print("🎭 Capacidades Emocionales y Contextuales")
    print("=" * 70)

    # Configurar archivos estáticos
    setup_static_files()
    
    # Cargar todo con persistencia
    print("📂 Cargando datos persistentes...")
    load_all_knowledge()
    load_tasks()
    load_command_aliases()
    load_user_preferences()
    
    # CARGAR MODELO NEURONAL
    print("🧠 Inicializando modelo neuronal H5...")
    model_loaded = load_neural_model()
    
    if model_loaded:
        print("✅ Modelo neuronal inicializado exitosamente")
        vocab_size = len(tokenizer.word_index) if tokenizer else 0
        classes = len(label_encoder.classes_) if label_encoder else 0
        print(f"📊 Vocabulario: {vocab_size} palabras")
        print(f"📊 Clases: {classes} intenciones")
        print(f"📊 Longitud máxima: {max_sequence_length} tokens")
    else:
        print("⚠️ Modelo neuronal no cargado, usando modo básico")
    
    # Inicializar sistema emocional
    print("🎭 Inicializando sistema emocional...")
    print(f"📊 Palabras emocionales cargadas:")
    print(f"   • Positivas: {len(palabras_positivas)}")
    print(f"   • Tristes: {len(palabras_tristes)}")
    print(f"   • Ira: {len(palabras_ira)}")
    print(f"   • Miedo: {len(palabras_miedo)}")
    print(f"   • Curiosidad: {len(palabras_curiosidad)}")
    print(f"✅ Sistema emocional listo - Estado actual: {estado_actual_ania['tono']}")
    
    # Obtener información de red
    local_ip = get_local_ip()
    network_ips = get_all_network_ips()
    
    print("\n" + "=" * 70)
    print("🚀 SISTEMA INICIALIZADO - LISTO PARA USAR")
    print("=" * 70)
    print(f"📱 Acceso local: http://localhost:5000")
    print(f"🌐 Acceso por red: http://{local_ip}:5000")
    if network_ips:
        for ip in network_ips:
            print(f"   • http://{ip}:5000")
    print(f"🧠 Modo: {PERSONALITY_TRAITS['mood']}")
    print(f"🎭 Estado emocional: {estado_actual_ania['tono']} (Energía: {estado_actual_ania['energia']}/10)")
    print(f"📊 Tareas cargadas: {len(tasks)}")
    print(f"📚 Intents disponibles: {len(INTENTS)}")
    print(f"💬 Usuario: {user_name if user_name else 'Nuevo'}")
    print(f"🧩 Contexto emocional: Sistema activo")
    print("=" * 70)
    print("💡 Escribe '/ayuda' en el chat para ver los comandos disponibles")
    print("💡 Escribe '/emocion' para ver mi estado emocional actual")
    print("💡 Escribe '/historial' para ver el contexto de nuestra conversación")
    print("💡 Escribe '/conexion' para ver cómo conectarte desde otros dispositivos")
    print("=" * 70)

    app.run(
        host=server_ip,
        port=5000,
        debug=False,
        threaded=True
    )