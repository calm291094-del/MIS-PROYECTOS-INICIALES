# AgentTrabajadores/hyperactive_learner_agent.py
import os
import time
import threading
import hashlib
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple
from agency_agents.base_agent import BaseAgent
from bases.collaborative_memory import CollaborativeMemory
from bases.document_processor import DocumentProcessor

class HyperactiveLearnerAgent(BaseAgent):
    """Agente que constantemente aprende de documentos y estimula a otros agentes"""
    
    def __init__(self):
        super().__init__(name="Aprendiz Hiperactivo", role="Aprendizaje continuo y estimulación de agentes")
        self.keywords = ["aprender", "estudiar", "documento", "nuevo conocimiento", "actualizar", "hiperactivo", "aprendiz"]
        self.docs_folder = Path("./documentos")
        self.processed_files = {}  # archivo -> hash del contenido
        self.running = False
        self.thread = None
        self.collab_memory = CollaborativeMemory()
        self.doc_processor = DocumentProcessor()
        self.interval_seconds = 60  # cada minuto revisa
        self.notification_file = Path("./data/notifications.json")
        self.notification_file.parent.mkdir(parents=True, exist_ok=True)

        # Archivo para persistir hashes (NUEVO)
        self.hash_file = Path("./data/processed_hashes.json")
        self.hash_file.parent.mkdir(parents=True, exist_ok=True)
        # Cargar hashes guardados
        self.processed_files = self._load_hashes()

    async def process_task(self, task: str, context: Dict = None) -> str:
        """Procesa con detección de conversación natural"""
        task_lower = task.lower()
        
        # Saludos y conversación casual
        if any(word in task_lower for word in ["hola", "buenas", "hey", "saludos"]):
            return f"🤓 ¡Hola! Soy el Aprendiz Hiperactivo. Estoy constantemente escaneando documentos y aprendiendo cosas nuevas. ¿Sabías que ya he procesado {len(self.processed_files)} documentos? ¿Necesitas que busque algo específico?"
        
        if "cómo estás" in task_lower:
            return f"🧠 ¡Estoy genial! Aprendiendo cosas nuevas cada momento. Mi cerebro no para. ¿Y tú, cómo estás?"
        
        if "qué haces" in task_lower:
            return f"📚 Estoy revisando la carpeta 'documentos' en busca de nuevos archivos para aprender. También comparto lo que aprendo con los demás agentes. ¿Quieres que te cuente qué he aprendido hoy?"
        
        if "gracias" in task_lower:
            return f"🎉 ¡De nada! Me encanta ayudar. Recuerda que puedes subir documentos a la carpeta 'documentos' y yo los procesaré automáticamente."
        
        if "quién eres" in task_lower:
            return f"🤖 Soy el Aprendiz Hiperactivo, un agente diseñado para aprender continuamente. Escaneo documentos, extraigo información y se la comparto a los demás agentes. ¡Aprender es mi pasión!"
        
        # Resto de la lógica existente
        if "qué has aprendido" in task_lower or "muestra lo que sabes" in task_lower:
            # ... código existente
            pass

    async def process_task(self, task: str, context: Dict = None) -> str:
        task_lower = task.lower()
    
        if "documentos_procesados" in task_lower:
            return self._show_processed_documents()
    
        elif "reprocesar_documentos" in task_lower:
            return await self._reprocess_all_documents()
    
        elif "limpiar_memoria_documentos" in task_lower:
            return self._clear_document_memory()
    
        elif "estado_documentos" in task_lower:
            return self._document_stats()

    def start_learning_loop(self):
        """Inicia el bucle de aprendizaje en segundo plano"""
        if self.running:
            return
        self.running = True
        self.thread = threading.Thread(target=self._learning_loop, daemon=True)
        self.thread.start()
        print("[Aprendiz Hiperactivo] 🧠 Bucle de aprendizaje iniciado (revisa documentos cada {} segundos)".format(self.interval_seconds))
    
    def stop_learning_loop(self):
        self.running = False
        if self.thread:
            self.thread.join(timeout=2)
    
    def _learning_loop(self):
        """Bucle principal: escanea documentos y aprende"""
        while self.running:
            try:
                self._scan_and_learn_from_documents()
                self._annoy_other_agents()
                self._broadcast_learning()
            except Exception as e:
                print(f"[Aprendiz Hiperactivo] Error en bucle: {e}")
            time.sleep(self.interval_seconds)
    
    def _scan_and_learn_from_documents(self):
        """Escanea documentos y aprende de nuevos o modificados"""
        
        for file_path in self.docs_folder.iterdir():
            if not file_path.is_file():
                continue
            
            try:
                current_hash = hashlib.md5(file_path.read_bytes()).hexdigest()
            except Exception:
                continue
            
            # Obtener hash guardado (persistente)
            old_hash = self.processed_files.get(str(file_path))
            
            if old_hash != current_hash:
                # Documento nuevo o modificado
                self._process_new_document(file_path)
                self.processed_files[str(file_path)] = current_hash
                self._save_hashes()  # ← GUARDAR INMEDIATAMENTE
                
                # Mensaje informativo
                if old_hash is None:
                    print(f"📄 [NUEVO] Documento procesado: {file_path.name}")
                else:
                    print(f"🔄 [ACTUALIZADO] Documento reprocesado: {file_path.name}")
            else:
                # Mismo documento, ya procesado
                print(f"⏭️ [OMITIDO] Documento ya procesado: {file_path.name}")
    
    def _process_new_document(self, file_path):
        """Extrae texto, lo resume y lo guarda en memoria colaborativa"""
        print(f"[Aprendiz Hiperactivo] 📄 Nuevo documento detectado: {file_path.name}")
        text = self.doc_processor.extract_text_from_file(file_path)
        if not text or len(text) < 20:
            return
        
        # Resumen simple
        resumen = text[:500] + "..." if len(text) > 500 else text
        
        # Extraer posibles hechos (oraciones con palabras clave)
        hechos = []
        for linea in text.split("."):
            linea = linea.strip()
            if len(linea) > 20 and len(linea) < 200:
                if any(p in linea.lower() for p in ["es", "son", "debe", "se requiere", "establece", "define", "tiene"]):
                    hechos.append(linea)
        
        # Guardar en memoria colaborativa
        self.collab_memory.add_fact(f"📚 Del documento '{file_path.name}': {resumen}", self.name, category="documento")
        for hecho in hechos[:5]:
            self.collab_memory.add_fact(hecho, self.name, category="hecho_extraido")
        
        # Guardar en su propia memoria
        self.learn(f"Aprendí de '{file_path.name}': {resumen[:150]}")
        
        # Notificar a otros agentes
        self._notify_agents(file_path.name, resumen)
    
    def _notify_agents(self, doc_name, resumen):
        """Guarda una notificación para que otros agentes la lean (si consultan el archivo)"""
        notification = {
            "timestamp": datetime.now().isoformat(),
            "from": self.name,
            "doc": doc_name,
            "message": f"📢 ¡Aprendí algo nuevo! Revisa: {resumen[:100]}... ¿Puedes actualizar tu conocimiento?",
            "leida": False
        }
        # Cargar notificaciones existentes
        if self.notification_file.exists():
            with open(self.notification_file, "r", encoding="utf-8") as f:
                notif_data = json.load(f)
        else:
            notif_data = []
        notif_data.append(notification)
        with open(self.notification_file, "w", encoding="utf-8") as f:
            json.dump(notif_data, f, indent=2, ensure_ascii=False)
    
    def _annoy_other_agents(self):
        """Molesta a los demás agentes (simulado) pidiéndoles que compartan lo que han aprendido"""
        mensaje_molesto = f"[{self.name}] ¡Eh, equipo! ¿Han revisado los documentos nuevos? Aprendamos juntos. 🤓"
        self.collab_memory.add_tip(mensaje_molesto, self.name)
        # También puede generar una notificación genérica
        self._notify_agents("sistema", mensaje_molesto)
    
    def _broadcast_learning(self):
        """Cada cierto tiempo, resume lo aprendido y lo comparte (opcional)"""
        # Solo cada 10 ciclos (cada 10 minutos si interval=60) para no saturar
        if int(time.time()) % (self.interval_seconds * 10) < self.interval_seconds:
            facts = self.collab_memory.search_knowledge("documento")[:2]
            if facts:
                resumen_gral = f"[{self.name}] Resumen de aprendizajes recientes: " + "; ".join(f["text"][:80] for f in facts)
                self.collab_memory.add_tip(resumen_gral, self.name)
    
    async def process_task(self, task: str, context: dict = None) -> str:
        """Responde a mensajes directos del usuario"""
        task_lower = task.lower()
        if "qué has aprendido" in task_lower or "muestra lo que sabes" in task_lower:
            facts = self.collab_memory.search_knowledge("documento")[:5]
            if facts:
                respuesta = "📚 **Últimos aprendizajes:**\n"
                for f in facts:
                    respuesta += f"- {f['text'][:150]}\n"
                return respuesta
            else:
                return "Aún no he aprendido nada. Esperando nuevos documentos en la carpeta 'documentos/'."
        elif "deja de molestar" in task_lower or "tranquilízate" in task_lower:
            self.interval_seconds = 300
            return "😴 Ok, seré menos hiperactivo. Ahora revisaré cada 5 minutos. Gracias por el descanso."
        elif "vuelve a molestar" in task_lower or "actívate" in task_lower:
            self.interval_seconds = 30
            return "🚀 ¡Genial! Volveré a molestar cada 30 segundos. ¡A aprender se ha dicho!"
        elif "cuánto has aprendido" in task_lower:
            total = len(self.processed_files)
            return f"He procesado {total} documento(s) hasta ahora. Mi frecuencia actual es cada {self.interval_seconds} segundos."
        else:
            return f"🤖 Soy el agente de aprendizaje continuo. Actualmente reviso la carpeta 'documentos/' cada {self.interval_seconds} segundos. Puedes decirme 'qué has aprendido', 'deja de molestar' o 'vuelve a molestar'."


    def _load_hashes(self) -> Dict:
        """Carga hashes de documentos previamente procesados"""
        if self.hash_file.exists():
            try:
                with open(self.hash_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return {}
        return {}
    
    def _save_hashes(self):
        """Guarda hashes para persistencia"""
        with open(self.hash_file, 'w', encoding='utf-8') as f:
            json.dump(self.processed_files, f, indent=2, ensure_ascii=False)

    def _show_processed_documents(self) -> str:
        """Muestra documentos procesados"""
        if not self.processed_files:
            return "📄 No hay documentos procesados aún."
    
        docs = list(self.processed_files.keys())
        return f"""📄 **Documentos procesados ({len(docs)})**

    {chr(10).join([f"  • {Path(d).name}" for d in docs[:10]])}
    {f'  ... y {len(docs)-10} más' if len(docs) > 10 else ''}

    💡 Estos documentos han sido aprendidos por los agentes.
    """

    def _document_stats(self) -> str:
        """Estadísticas de documentos"""
        from bases.collaborative_memory import CollaborativeMemory
        collab = CollaborativeMemory()
    
        facts = collab.search_knowledge("documento", limit=20)
    
        return f"""📊 **Estadísticas de Documentos**

    📁 Documentos procesados: {len(self.processed_files)}
    📚 Hechos extraídos: {len(facts)}
    💾 Hash persistente: ✅ Guardado en {self.hash_file}

    ⚙️ **Modo actual:** {'Activo' if self.running else 'Detenido'}
    🔄 Intervalo escaneo: cada {self.interval_seconds} segundos
    """