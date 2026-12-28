# JsonKnowledgeLoader.py - Versión simplificada que funciona
import os
import json
import glob

class JsonKnowledgeLoader:
    def __init__(self, callback=None):
        self.callback = callback
        self.knowledge_base = {"entrenar": []}
    
    def load_all_knowledge_optimized(self):
        """Carga conocimientos desde archivos JSON"""
        if self.callback:
            self.callback("🔍 Buscando archivos JSON...")
        
        # Buscar archivos JSON en varias ubicaciones
        json_files = []
        search_paths = [
            ".",
            "./knowledge_base",
            "knowledge_base",
            "/storage/emulated/0/knowledge_base",
            "/storage/emulated/0/Download",
            "/sdcard/knowledge_base",
        ]
        
        for path in search_paths:
            if os.path.exists(path):
                # Buscar archivos .json
                for ext in ['*.json', '*.JSON']:
                    files = glob.glob(os.path.join(path, ext))
                    json_files.extend(files)
        
        # Cargar cada archivo
        total_responses = 0
        for json_file in json_files[:10]:  # Limitar a 10 archivos
            try:
                responses = self._load_json_file(json_file)
                total_responses += responses
                if self.callback:
                    self.callback(f"✅ {os.path.basename(json_file)}: {responses} respuestas")
            except Exception as e:
                if self.callback:
                    self.callback(f"❌ Error en {os.path.basename(json_file)}: {str(e)[:30]}")
        
        # Añadir datos mínimos si no se cargó nada
        if total_responses == 0:
            self._add_fallback_knowledge()
            total_responses = len(self.knowledge_base["entrenar"])
        
        self.knowledge_base["contadores"] = {
            "total_responses": total_responses,
            "patrones_totales": sum(len(i.get("patterns", [])) for i in self.knowledge_base["entrenar"]),
            "intentos_totales": len(self.knowledge_base["entrenar"])
        }
        
        if self.callback:
            self.callback(f"📊 Total: {total_responses} respuestas cargadas")
        
        return self.knowledge_base
    
    def _load_json_file(self, filepath):
        """Carga un archivo JSON individual"""
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            data = json.load(f)
        
        responses_added = 0
        
        # Procesar diferentes formatos
        if isinstance(data, dict):
            # Formato "entrenar"
            if "entrenar" in data and isinstance(data["entrenar"], list):
                for item in data["entrenar"]:
                    if isinstance(item, dict) and "patterns" in item and "responses" in item:
                        self.knowledge_base["entrenar"].append(item)
                        responses_added += len(item["responses"])
            
            # Formato "intenciones"
            elif "intenciones" in data and isinstance(data["intenciones"], list):
                for intent in data["intenciones"]:
                    if "patrones" in intent and "respuestas" in intent:
                        item = {
                            "tag": intent.get("tag", "intento"),
                            "patterns": intent["patrones"],
                            "responses": intent["respuestas"]
                        }
                        self.knowledge_base["entrenar"].append(item)
                        responses_added += len(intent["respuestas"])
        
        # Formato lista de Q&A
        elif isinstance(data, list):
            for item in data:
                if isinstance(item, dict) and "pregunta" in item and "respuesta" in item:
                    intent = {
                        "tag": "faq",
                        "patterns": [item["pregunta"]],
                        "responses": [item["respuesta"]]
                    }
                    self.knowledge_base["entrenar"].append(intent)
                    responses_added += 1
        
        return responses_added
    
    def _add_fallback_knowledge(self):
        """Añadir conocimientos básicos si no hay archivos"""
        basic_intents = [
            {
                "tag": "saludo",
                "patterns": ["hola", "buenos días", "buenas tardes", "hey", "hi"],
                "responses": [
                    "¡Hola! Soy Ania, tu asistente personal. 😊",
                    "¡Saludos! ¿En qué puedo ayudarte?",
                    "¡Hola! Lista para conversar. ☕"
                ]
            },
            {
                "tag": "despedida",
                "patterns": ["adiós", "hasta luego", "nos vemos", "chao", "bye"],
                "responses": [
                    "¡Hasta luego! Fue genial conversar contigo. 👋",
                    "¡Nos vemos! Cuídate mucho. 💖",
                    "¡Adiós! Vuelve cuando quieras. 😊"
                ]
            }
        ]
        
        self.knowledge_base["entrenar"].extend(basic_intents)