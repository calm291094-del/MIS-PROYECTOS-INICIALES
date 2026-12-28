# clases/JsonLoader.py - Versión corregida
import os
import json
import glob

class JsonLoader:
    def __init__(self, json_dir=None):
        self.json_dir = json_dir or os.path.join(os.path.dirname(__file__), '..', 'knowledge_base')
        
    def load_all_knowledge_optimized(self, max_files=100, folder_path=None):
        """Carga todos los archivos JSON de una carpeta"""
        if folder_path:
            self.json_dir = folder_path
        
        knowledge = {}
        
        if not os.path.exists(self.json_dir):
            print(f"⚠️ Carpeta no encontrada: {self.json_dir}")
            # Crear conocimiento básico
            knowledge["saludo"] = {
                "tag": "saludo",
                "patterns": ["hola", "buenos días", "buenas tardes", "hey"],
                "responses": ["¡Hola! ¿Cómo estás?", "¡Buenos días! ¿En qué puedo ayudarte?"]
            }
            return knowledge
        
        # Buscar archivos JSON
        json_pattern = os.path.join(self.json_dir, "*.json")
        json_files = glob.glob(json_pattern)[:max_files]
        
        print(f"🔍 Encontrados {len(json_files)} archivos JSON")
        
        for file_path in json_files:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                # Procesar según el formato
                if isinstance(data, dict):
                    if "intents" in data:
                        # Formato con array de intents
                        for intent in data["intents"]:
                            tag = intent.get("tag")
                            if tag:
                                knowledge[tag] = intent
                    else:
                        # Formato directo con tags como keys
                        for tag, intent_data in data.items():
                            if isinstance(intent_data, dict):
                                intent_data["tag"] = tag
                                knowledge[tag] = intent_data
                elif isinstance(data, list):
                    # Lista de intents
                    for intent in data:
                        tag = intent.get("tag")
                        if tag:
                            knowledge[tag] = intent
                            
            except Exception as e:
                print(f"⚠️ Error cargando {os.path.basename(file_path)}: {e}")
        
        if not knowledge:
            print("⚠️ No se cargó ningún patrón, creando conocimiento básico...")
            knowledge["saludo"] = {
                "tag": "saludo",
                "patterns": ["hola", "hey", "buenos días"],
                "responses": ["¡Hola! Soy Ania, ¿en qué puedo ayudarte?", "¡Hola! ¿Cómo estás?"]
            }
        
        print(f"✅ Carga completada: {len(json_files)} archivos, {len(knowledge)} tags")
        return knowledge