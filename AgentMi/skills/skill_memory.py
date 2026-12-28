# skills/skill_memory.py
"""
Sistema de memoria contextual para aprendizaje continuo.
Recuerda conversaciones, decisiones, patrones y mejora con el tiempo.
"""

import json
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from collections import defaultdict
import hashlib
from .skill_utils import guardar_json, cargar_json, fecha_actual

class ContextualMemory:
    """Memoria avanzada con aprendizaje continuo"""
    
    def __init__(self):
        self.short_term = []  # Memoria reciente (últimas 50 interacciones)
        self.long_term = {}   # Memoria persistente
        self.patterns = defaultdict(int)  # Patrones detectados
        self.decisions = []   # Historial de decisiones
        self.learning_rate = 0.1
        
    def remember(self, key: str, value: Any, importance: float = 0.5):
        """Almacena información con nivel de importancia"""
        
        # Memoria a corto plazo
        self.short_term.append({
            "key": key,
            "value": value,
            "timestamp": fecha_actual(),
            "importance": importance
        })
        
        # Limitar tamaño de memoria corta
        if len(self.short_term) > 50:
            self.short_term = self.short_term[-50:]
        
        # Memoria a largo plazo (si es importante o se repite)
        count = self.patterns.get(key, 0) + 1
        self.patterns[key] = count
        
        if importance > 0.7 or count > 3:
            if key not in self.long_term:
                self.long_term[key] = []
            self.long_term[key].append({
                "value": value,
                "timestamp": fecha_actual(),
                "occurrences": count
            })
            
            # Persistir
            self._persist_memory()
    
    def recall(self, key: str, context: str = "") -> Optional[Any]:
        """Recupera información relevante"""
        
        # Buscar en memoria corta primero
        for item in reversed(self.short_term):
            if item["key"] == key or (context and key in context):
                return item["value"]
        
        # Buscar en memoria larga
        if key in self.long_term and self.long_term[key]:
            # Retorna el valor más reciente
            return self.long_term[key][-1]["value"]
        
        # Búsqueda semántica aproximada
        for memory_key in self.long_term:
            if key in memory_key or memory_key in key:
                return self.long_term[memory_key][-1]["value"]
        
        return None
    
    def learn_from_interaction(self, query: str, response: str, success: bool):
        """Aprende de interacciones pasadas"""
        
        # Detectar patrones en consultas
        words = query.lower().split()
        for word in words:
            if len(word) > 3:
                self.patterns[word] += 1
        
        # Registrar decisión
        self.decisions.append({
            "query": query,
            "response": response[:200],
            "success": success,
            "timestamp": fecha_actual(),
            "learned": True
        })
        
        # Mantener solo últimas 100 decisiones
        if len(self.decisions) > 100:
            self.decisions = self.decisions[-100:]
        
        self._persist_memory()
    
    def get_suggestions(self, context: str) -> List[str]:
        """Genera sugerencias basadas en memoria"""
        suggestions = []
        
        # Sugerencias basadas en patrones comunes
        common_patterns = sorted(self.patterns.items(), key=lambda x: x[1], reverse=True)[:5]
        if common_patterns:
            suggestions.append(f"Basado en patrones previos: los temas más frecuentes son {', '.join([p[0] for p in common_patterns[:3]])}")
        
        # Sugerencias basadas en decisiones exitosas
        successful_decisions = [d for d in self.decisions if d.get("success", False)]
        if successful_decisions:
            last_success = successful_decisions[-1]
            suggestions.append(f"La última decisión exitosa fue: '{last_success['query'][:50]}...'")
        
        return suggestions
    
    def _persist_memory(self):
        """Persiste la memoria en JSON"""
        memory_data = {
            "long_term": self.long_term,
            "patterns": dict(self.patterns),
            "decisions": self.decisions,
            "last_update": fecha_actual()
        }
        guardar_json("memoria_contextual", memory_data)
    
    def load_memory(self):
        """Carga memoria persistida"""
        data = cargar_json("memoria_contextual", default={})
        self.long_term = data.get("long_term", {})
        self.patterns = defaultdict(int, data.get("patterns", {}))
        self.decisions = data.get("decisions", [])

# Instancia global
memory = ContextualMemory()
memory.load_memory()

def memory_command(mensaje: str) -> str:
    """Comandos del sistema de memoria"""
    
    # Recordar algo
    if "recordar" in mensaje:
        import re
        # Extraer "recordar [clave] = [valor]"
        match = re.search(r'recordar\s+(\w+)\s*=\s*(.+)', mensaje)
        if match:
            key = match.group(1)
            value = match.group(2)
            importance = 0.7  # Importancia media
            
            # Detectar importancia por palabras clave
            if any(word in mensaje for word in ["importante", "crítico", "urgente"]):
                importance = 0.9
            elif any(word in mensaje for word in ["quizás", "tal vez", "opcional"]):
                importance = 0.3
            
            memory.remember(key, value, importance)
            return f"🧠 Recordado: {key} = {value} (importancia: {importance:.0%})"
        
        return "❌ Formato: recordar [clave] = [valor]"
    
    # Recordar algo (aliado de IA)
    if "recuerda" in mensaje and "que soy" in mensaje:
        # Extraer información sobre el usuario/CEO
        info = mensaje.replace("recuerda que soy", "").strip()
        memory.remember("user_profile", info, 0.95)
        return f"✅ Memoria actualizada. Hecho, recordaré que eres: {info}"
    
    # Consultar memoria
    if "què recuerdas sobre" in mensaje or "quê recuerdas sobre" in mensaje:
        topic = mensaje.split("sobre")[-1].strip()
        result = memory.recall(topic)
        if result:
            return f"🧠 Según mi memoria: {result}"
        else:
            return f"🤔 No recuerdo nada sobre '{topic}'. ¿Quieres que lo recuerde? Usa 'recordar {topic} = [información]'"
    
    # Aprender de interacción
    if "aprender" in mensaje and "feedback" in mensaje:
        # Extraer si fue exitoso
        exito = "éxito" in mensaje or "exito" in mensaje or "positivo" in mensaje
        consulta = mensaje.replace("aprender", "").replace("feedback", "").strip()
        
        memory.learn_from_interaction(consulta, "Feedback aprendido", exito)
        return f"📚 Aprendizaje registrado. {'✅' if exito else '⚠️'} Consulta: '{consulta[:50]}...'"
    
    # Mostrar estadísticas de memoria
    if "estado memoria" in mensaje or "stats memoria" in mensaje:
        return f"""
🧠 **ESTADO DE MEMORIA**

📝 Memoria corta: {len(memory.short_term)} items activos
💾 Memoria larga: {len(memory.long_term)} claves almacenadas
📊 Patrones detectados: {len(memory.patterns)} palabras clave
🎯 Decisiones registradas: {len(memory.decisions)}
📅 Última actualización: {memory.decisions[-1]['timestamp'] if memory.decisions else 'Nunca'}

🎯 **Sugerencias activas:**
{chr(10).join(['• ' + s for s in memory.get_suggestions('')])}
"""
    
    # Olvidar algo (reset parcial)
    if "olvidar" in mensaje:
        topic = mensaje.replace("olvidar", "").strip()
        if topic and topic in memory.long_term:
            del memory.long_term[topic]
            memory._persist_memory()
            return f"🗑️ He olvidado todo sobre '{topic}'"
        return f"No encontré nada sobre '{topic}' en mi memoria"
    
    return """
🧠 **MEMORIA CONTEXTUAL AVANZADA**

Comandos:
• `recordar [clave] = [valor]` - Almacena información importante
• `recuerda que soy [descripción]` - Registra perfil de usuario
• `qué recuerdas sobre [tema]` - Consulta memoria
• `aprender feedback [consulta] [éxito/fracaso]` - Aprendizaje supervisado
• `estado memoria` - Estadísticas y sugerencias
• `olvidar [tema]` - Elimina información específica

Características: 
• Aprendizaje continuo
• Memoria corta/larga
• Detección de patrones
• Sugerencias contextuales
• Persistencia automática
"""

skill_memory = memory_command