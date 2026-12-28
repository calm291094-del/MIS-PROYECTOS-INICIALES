# ANIA CHATBOT MOBILE - VERSIÓN 11 (Corregida y mejorada)
import os
import sys
import pickle
import json
from sklearn.feature_extraction.text import TfidfVectorizer

print("🤖 Un momento, me estoy preparando para ti...")
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)
sys.path.insert(0, os.path.join(current_dir, 'clases'))

# ============================================================================
# IMPORTACIÓN SEGURA
# ============================================================================
try:
    from JsonLoader import JsonLoader
    from EnhancedChatbot import EnhancedChatbot
except Exception as e:
    print(f"❌ Error importando clases: {e}")
    sys.exit(1)

# ============================================================================
# CONFIGURACIÓN DE RUTAS
# ============================================================================
MODEL_DIR = os.path.join(current_dir, 'model_chatbot')
JSON_DIR = os.path.join(current_dir, 'knowledge_base')

print("📁 Verificando carpetas...")
for name, path in [("knowledge_base", JSON_DIR), ("model_chatbot", MODEL_DIR)]:
    if os.path.exists(path):
        print(f"✅ Carpeta '{name}' detectada.")
    else:
        print(f"⚠️ Carpeta '{name}' NO encontrada.")

# ============================================================================
# CARGA DE MODELO ML (OPCIONAL)
# ============================================================================
ml_model = ml_vectorizer = ml_encoder = None
ml_intents = {}
ml_enabled = False

if os.path.exists(MODEL_DIR):
    try:
        paths = {
            'model': os.path.join(MODEL_DIR, 'complete_model.pkl'),
            'vectorizer': os.path.join(MODEL_DIR, 'vectorizer.pkl'),
            'encoder': os.path.join(MODEL_DIR, 'encoder.pkl'),
            'responses': os.path.join(MODEL_DIR, 'responses_map.json')
        }

        # Cargar modelo
        if os.path.exists(paths['model']):
            with open(paths['model'], 'rb') as f:
                loaded_data = pickle.load(f)
                # Verificar si es un diccionario con el modelo dentro
                if isinstance(loaded_data, dict):
                    if 'model' in loaded_data:
                        ml_model = loaded_data['model']
                        print("✅ Modelo extraído de diccionario")
                    else:
                        ml_model = loaded_data
                        print("⚠️ Modelo es diccionario sin clave 'model'")
                else:
                    ml_model = loaded_data
        
        # Cargar vectorizador
        if os.path.exists(paths['vectorizer']):
            with open(paths['vectorizer'], 'rb') as f:
                ml_vectorizer = pickle.load(f)
        else:
            ml_vectorizer = TfidfVectorizer(max_features=1000)

        # Cargar encoder
        if os.path.exists(paths['encoder']):
            with open(paths['encoder'], 'rb') as f:
                ml_encoder = pickle.load(f)

        # Cargar respuestas
        if os.path.exists(paths['responses']):
            with open(paths['responses'], 'r', encoding='utf-8') as f:
                ml_responses = json.load(f)
                for tag, resps in ml_responses.items():
                    ml_intents[tag] = {
                        "patterns": [],
                        "responses": resps if isinstance(resps, list) else [resps]
                    }

        ml_enabled = ml_model is not None and ml_vectorizer is not None and hasattr(ml_model, 'predict')
        if ml_enabled:
            print("✅ Modelo ML cargado y listo para usar.")
        else:
            print("⚠️ ML no disponible. Modo reglas activado.")
    except Exception as e:
        print(f"⚠️ Error al cargar ML: {e}")

# ============================================================================
# CARGA DE KNOWLEDGE BASE (JSONs)
# ============================================================================
loader = JsonLoader()
knowledge_base = loader.load_all_knowledge_optimized(max_files=100)

# ============================================================================
# INICIALIZACIÓN DEL CHATBOT
# ============================================================================
chatbot = EnhancedChatbot(
    ml_model=ml_model,
    ml_vectorizer=ml_vectorizer,
    ml_encoder=ml_encoder,
    ml_intents=ml_intents
)
chatbot.load_knowledge(knowledge_base)

# ============================================================================
# INICIAR INTERFAZ
# ============================================================================
def main():
    try:
        from AniaChatbotGUI import AniaChatbotGUI
        import tkinter as tk
        root = tk.Tk()
        app = AniaChatbotGUI(root, chatbot)
        root.mainloop()
    except ImportError as e:
        print(f"⚠️ GUI no disponible: {e}. Iniciando en modo consola...")
        run_console()

def run_console():
    print("\n💬 Modo consola activado. Escribe '/ayuda' para comandos o 'salir' para terminar.")
    while True:
        try:
            user = input("\nTú: ").strip()
            if not user:
                continue
            if user.lower() in ['salir', 'exit', 'quit']:
                print("Ania: ¡Hasta pronto! ✨")
                break
            print(f"Ania: {chatbot.get_response(user)}")
        except (KeyboardInterrupt, EOFError):
            print("\nAnia: ¡Nos vemos! 😊")
            break

if __name__ == "__main__":
    main()