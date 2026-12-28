# config.py
import os

# === PROVEEDOR DE IA ===
# Opciones: "openai", "ollama", "local"
PROVEEDOR = "local" 

# --- Configuración OpenAI ---
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "tu_api_key_aqui")

# --- Configuración Ollama ---
OLLAMA_BASE_URL = "http://localhost:11434"
OLLAMA_MODEL = "llama3"

# --- Configuración Motor IA Local (motor_ia.py) ---
# Asegúrate de que esta ruta sea correcta desde la raíz del proyecto
MODELO_LOCAL_PATH = "modelos/qwen2.5-1.5b-instruct-q4_k_m.gguf"