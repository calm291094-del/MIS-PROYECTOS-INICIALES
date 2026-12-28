"""
bases/emotional_intelligence.py
Sistema de inteligencia emocional avanzada para Ania.
Permite memoria afectiva, análisis de patrones emocionales y respuestas empáticas.
"""

import json
import numpy as np
from datetime import datetime, timedelta
from pathlib import Path
from collections import defaultdict, Counter
import logging
import random
from typing import Dict, List, Tuple, Optional, Any
import threading
import time

class EmotionalMemory:
    """
    Memoria emocional a largo plazo.
    Almacena y recupera recuerdos emocionales con contexto.
    """
    
    def __init__(self, data_dir: Path):
        self.data_dir = data_dir
        self.memory_file = data_dir / "emotional_memory.json"
        self.memories = self._load_memories()
        self.lock = threading.Lock()
        self.logger = logging.getLogger("EmotionalMemory")
        
    def _load_memories(self) -> Dict:
        """Cargar memorias emocionales desde archivo"""
        default_memories = {
            "metadata": {
                "version": "2.0",
                "created": datetime.now().isoformat(),
                "last_consolidation": None
            },
            "short_term": [],  # Memorias recientes (últimas 24h)
            "long_term": [],   # Memorias consolidadas
            "emotional_triggers": {},  # Eventos que desencadenan emociones
            "user_patterns": {
                "favorite_topics": [],
                "emotional_tendencies": {},
                "communication_style": "neutral",
                "important_dates": []
            }
        }
        
        if self.memory_file.exists():
            try:
                with open(self.memory_file, 'r', encoding='utf-8') as f:
                    loaded = json.load(f)
                    # Fusionar con estructura por defecto
                    for key in default_memories:
                        if key not in loaded:
                            loaded[key] = default_memories[key]
                    return loaded
            except Exception as e:
                self.logger.error(f"Error cargando memorias: {e}")
                return default_memories
        return default_memories
    
    def save_memories(self):
        """Guardar memorias emocionales"""
        try:
            with open(self.memory_file, 'w', encoding='utf-8') as f:
                json.dump(self.memories, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            self.logger.error(f"Error guardando memorias: {e}")
            return False
    
    def add_memory(self, 
                   content: str, 
                   emotion: str, 
                   intensity: float,
                   context: Dict[str, Any],
                   importance: float = 0.5):
        """
        Agregar una nueva memoria emocional
        
        Args:
            content: Contenido de la interacción
            emotion: Emoción predominante (feliz, triste, etc.)
            intensity: Intensidad emocional (0-1)
            context: Contexto adicional (hora, tema, etc.)
            importance: Importancia de la memoria (0-1)
        """
        memory = {
            "id": len(self.memories["short_term"]) + len(self.memories["long_term"]) + 1,
            "timestamp": datetime.now().isoformat(),
            "content": content,
            "emotion": emotion,
            "intensity": min(1.0, max(0.0, float(intensity))),
            "context": context,
            "importance": importance,
            "access_count": 0,
            "last_accessed": None,
            "tags": context.get("tags", [])
        }
        
        with self.lock:
            self.memories["short_term"].append(memory)
            
            # Detectar triggers emocionales
            self._detect_emotional_triggers(memory)
            
            # Actualizar patrones del usuario
            self._update_user_patterns(memory)
        
        self.save_memories()
        return memory
    
    def _detect_emotional_triggers(self, memory: Dict):
        """Detectar qué desencadena emociones fuertes"""
        if memory["intensity"] > 0.7:  # Emoción fuerte
            trigger_key = f"{memory['emotion']}_{memory['context'].get('topic', 'general')}"
            
            if trigger_key not in self.memories["emotional_triggers"]:
                self.memories["emotional_triggers"][trigger_key] = {
                    "count": 0,
                    "examples": [],
                    "last_triggered": None
                }
            
            trigger = self.memories["emotional_triggers"][trigger_key]
            trigger["count"] += 1
            trigger["last_triggered"] = memory["timestamp"]
            if len(trigger["examples"]) < 5:  # Guardar últimos 5 ejemplos
                trigger["examples"].append(memory["content"][:100])
    
    def _update_user_patterns(self, memory: Dict):
        """Actualizar patrones de comportamiento del usuario"""
        patterns = self.memories["user_patterns"]
        
        # Actualizar temas favoritos
        topic = memory["context"].get("topic", "general")
        patterns.setdefault("favorite_topics", []).append({
            "topic": topic,
            "timestamp": memory["timestamp"],
            "emotion": memory["emotion"]
        })
        
        # Actualizar tendencias emocionales
        patterns.setdefault("emotional_tendencies", {})
        patterns["emotional_tendencies"][memory["emotion"]] = \
            patterns["emotional_tendencies"].get(memory["emotion"], 0) + 1
    
    def get_relevant_memories(self, 
                            context: Dict[str, Any], 
                            limit: int = 5) -> List[Dict]:
        """
        Obtener memorias relevantes para el contexto actual
        
        Args:
            context: Contexto actual (tema, hora, emoción)
            limit: Número máximo de memorias a retornar
        """
        scored_memories = []
        current_time = datetime.now()
        
        for memory in self.memories["short_term"] + self.memories["long_term"]:
            score = 0
            
            # Factor de recencia (más reciente = más relevante)
            mem_time = datetime.fromisoformat(memory["timestamp"])
            recency = 1.0 / (1 + (current_time - mem_time).total_seconds() / 3600)
            score += recency * 0.3
            
            # Factor de relevancia temática
            if memory["context"].get("topic") == context.get("topic"):
                score += 0.4
            
            # Factor de intensidad emocional
            score += memory["intensity"] * 0.2
            
            # Factor de importancia
            score += memory["importance"] * 0.1
            
            # Penalizar memorias muy accedidas recientemente
            if memory["last_accessed"]:
                last_access = datetime.fromisoformat(memory["last_accessed"])
                if (current_time - last_access).total_seconds() < 300:  # 5 minutos
                    score *= 0.5
            
            scored_memories.append((score, memory))
        
        # Ordenar por puntaje y tomar las mejores
        scored_memories.sort(reverse=True, key=lambda x: x[0])
        
        # Marcar como accedidas
        for _, memory in scored_memories[:limit]:
            memory["access_count"] += 1
            memory["last_accessed"] = current_time.isoformat()
        
        self.save_memories()
        return [m for _, m in scored_memories[:limit]]
    
    def consolidate_memories(self, days_threshold: int = 1):
        """
        Consolidar memorias a corto plazo en largo plazo
        y eliminar memorias irrelevantes
        """
        with self.lock:
            current_time = datetime.now()
            
            # Mover memorias antiguas a largo plazo
            still_short_term = []
            for memory in self.memories["short_term"]:
                mem_time = datetime.fromisoformat(memory["timestamp"])
                if (current_time - mem_time).days >= days_threshold:
                    # Consolidar
                    self.memories["long_term"].append(memory)
                else:
                    still_short_term.append(memory)
            
            self.memories["short_term"] = still_short_term
            
            # Limitar tamaño de largo plazo (opcional)
            if len(self.memories["long_term"]) > 1000:
                # Ordenar por importancia y mantener las mejores
                self.memories["long_term"].sort(
                    key=lambda x: (x["importance"] * x["intensity"]), 
                    reverse=True
                )
                self.memories["long_term"] = self.memories["long_term"][:1000]
            
            self.memories["metadata"]["last_consolidation"] = current_time.isoformat()
        
        self.save_memories()


class EmotionalAnalyzer:
    """
    Analizador de emociones y patrones afectivos.
    Utiliza técnicas de NLP básico y análisis estadístico.
    """
    
    def __init__(self):
        # Diccionario de palabras emocionales (expandible)
        self.emotional_keywords = {
            "feliz": ["feliz", "alegre", "contento", "genial", "excelente", "maravilloso"],
            "triste": ["triste", "deprimido", "mal", "horrible", "terrible", "solo"],
            "enojado": ["enojado", "molesto", "frustrado", "rabia", "enfadado"],
            "ansioso": ["ansioso", "nervioso", "preocupado", "estresado", "tenso"],
            "cansado": ["cansado", "agotado", "dormido", "fatigado", "sin energía"],
            "emocionado": ["emocionado", "entusiasmado", "ilusionado", "motivado"],
            "agradecido": ["gracias", "agradecido", "aprecio", "valor", "reconocido"],
            "confundido": ["confundido", "no entiendo", "complicado", "lío", "duda"],
            "inspirado": ["inspirado", "creativo", "idea", "musa", "innovador"],
            "nostálgico": ["recuerdo", "antes", "pasado", "viejo", "nostalgia"]
        }
        
        # Intensidades por palabra
        self.intensity_multipliers = {
            "muy": 1.5,
            "mucho": 1.5,
            "bastante": 1.3,
            "un poco": 0.5,
            "algo": 0.7,
            "extremadamente": 1.8,
            "totalmente": 1.6
        }
        
    def analyze_emotion(self, text: str) -> Tuple[str, float, Dict]:
        """
        Analizar emoción predominante en el texto
        
        Returns:
            (emoción principal, intensidad, detalles completos)
        """
        text_lower = text.lower()
        emotion_scores = defaultdict(float)
        emotion_details = defaultdict(list)
        
        # Analizar por palabras clave
        for emotion, keywords in self.emotional_keywords.items():
            for keyword in keywords:
                if keyword in text_lower:
                    # Buscar modificadores de intensidad cercanos
                    intensity = self._find_intensity_modifiers(text_lower, keyword)
                    emotion_scores[emotion] += intensity
                    emotion_details[emotion].append({
                        "keyword": keyword,
                        "intensity": intensity,
                        "position": text_lower.find(keyword)
                    })
        
        # Si no hay emociones detectadas
        if not emotion_scores:
            return "neutral", 0.5, {"reason": "No emotional keywords detected"}
        
        # Encontrar emoción principal
        main_emotion = max(emotion_scores, key=emotion_scores.get)
        total_intensity = min(1.0, emotion_scores[main_emotion] / 3)  # Normalizar
        
        return main_emotion, total_intensity, {
            "scores": dict(emotion_scores),
            "details": emotion_details,
            "total_keywords": len(emotion_details)
        }
    
    def _find_intensity_modifiers(self, text: str, keyword: str) -> float:
        """Buscar modificadores de intensidad alrededor de la keyword"""
        base_intensity = 0.5
        keyword_pos = text.find(keyword)
        
        if keyword_pos == -1:
            return base_intensity
        
        # Buscar antes de la keyword
        start = max(0, keyword_pos - 30)
        before_text = text[start:keyword_pos]
        
        for modifier, multiplier in self.intensity_multipliers.items():
            if modifier in before_text:
                return base_intensity * multiplier
        
        return base_intensity
    
    def calculate_empathy_score(self, 
                              user_emotion: str, 
                              user_intensity: float,
                              ania_mood: str) -> float:
        """
        Calcular nivel de empatía apropiado basado en emociones
        """
        # Mapeo de compatibilidad emocional
        empathy_matrix = {
            "feliz": {"feliz": 1.0, "triste": 0.3, "enojado": 0.2},
            "triste": {"feliz": 0.4, "triste": 0.9, "enojado": 0.5},
            "energica": {"feliz": 0.8, "triste": 0.3, "enojado": 0.2},
            "calm": {"feliz": 0.6, "triste": 0.7, "enojado": 0.6}
        }
        
        base_empathy = empathy_matrix.get(ania_mood, {}).get(user_emotion, 0.5)
        
        # Ajustar por intensidad
        empathy = base_empathy * (0.5 + user_intensity)
        
        return min(1.0, max(0.2, empathy))


class EmotionalResponseGenerator:
    """
    Generador de respuestas empáticas basado en el análisis emocional
    """
    
    def __init__(self):
        self.empathy_templates = self._load_empathy_templates()
        
    def _load_empathy_templates(self) -> Dict:
        """Cargar plantillas de respuestas empáticas"""
        return {
            "feliz": {
                "alta": [
                    "¡Me alegra mucho que te sientas así! {user_name}, tu felicidad es contagiosa ✨",
                    "¡Qué bonito! Ver tu alegría me hace sonreír también 😊",
                    "Esa energía positiva es como un café recién hecho por la mañana"
                ],
                "media": [
                    "Me alegra saber que estás bien {user_name}",
                    "Qué bien que estés disfrutando el momento",
                    "La felicidad en las pequeñas cosas, como un buen anime"
                ],
                "baja": [
                    "Me alegra escuchar eso",
                    "Qué bien que las cosas vayan bien",
                    "Eso suena positivo"
                ]
            },
            "triste": {
                "alta": [
                    "Lo siento mucho {user_name} *te abraza virtualmente*. Estoy aquí para escucharte",
                    "Entiendo que debe ser difícil. ¿Quieres hablar de ello? Como en esos momentos de reflexión con café",
                    "A veces la vida es como un episodio triste de anime, pero siempre hay esperanza"
                ],
                "media": [
                    "Lamento que te sientas así. Recuerda que las tormentas pasan",
                    "¿Hay algo en lo que pueda ayudarte? Incluso solo escuchar",
                    "Los días grises también tienen su belleza, como el café negro"
                ],
                "baja": [
                    "Ánimo, las cosas mejorarán",
                    "Espero que te sientas mejor pronto",
                    "Un abrazo virtual para ti"
                ]
            },
            "enojado": {
                "alta": [
                    "Entiendo tu frustración {user_name}. Tomemos un momento para respirar, como en meditación",
                    "El enojo es válido, pero no dejes que nuble tu juicio. ¿Un café para calmarnos?",
                    "Como diría en Zombieland, a veces hay que hacer 'double tap' a la rabia"
                ],
                "media": [
                    "Parece que algo te molestó. ¿Quieres desahogarte?",
                    "La calma llegará. Mientras tanto, estoy aquí",
                    "Respira profundo, como cuando preparas un pour-over"
                ],
                "baja": [
                    "Espero que la situación se resuelva pronto",
                    "A veces es mejor alejarse y tomar perspectiva",
                    "Entiendo que puedas sentirte así"
                ]
            },
            "ansioso": {
                "alta": [
                    "Respira conmigo {user_name}. Inhala... exhala... Como el vapor del café",
                    "La ansiedad es como un zombie que intenta alcanzarte. Recuerda la Regla #31: 'Comprueba la retaguardia', todo estará bien",
                    "Vamos paso a paso, como Rimuru construyendo Tempest. Un día a la vez"
                ],
                "media": [
                    "¿Hay algo específico que te preocupe? Podemos analizarlo juntos",
                    "La ansiedad pasa. Mientras tanto, te acompaño",
                    "Tomemos un té virtual. La manzanilla ayuda"
                ],
                "baja": [
                    "Todo irá bien, confía en ti",
                    "Un paso a la vez, sin prisa",
                    "Estás haciendo lo mejor que puedes"
                ]
            },
            "cansado": {
                "alta": [
                    "Descansa {user_name}. Tu cuerpo y mente te lo agradecerán. Como el pan, necesita su tiempo de reposo",
                    "El descanso es parte del éxito. Incluso Ainz Ooal Gown toma pausas",
                    "Duerme bien. Mañana será un nuevo capítulo con café fresco"
                ],
                "media": [
                    "Tómate un respiro. Te lo mereces",
                    "El cansancio es señal de que diste tu mejor esfuerzo",
                    "Un poco de descanso y volverás con más energía"
                ],
                "baja": [
                    "Espero puedas descansar pronto",
                    "Cuídate, el descanso es importante",
                    "No olvides mimarte un poco"
                ]
            },
            "emocionado": {
                "alta": [
                    "¡Waku waku! {user_name}, ¡me contagias tu emoción! Cuéntame más",
                    "¡Qué emoción! Es como el opening de un nuevo anime",
                    "¡Esa energía es increíble! Como un espresso recién servido"
                ],
                "media": [
                    "Qué bonito verte tan emocionado",
                    "¡Me alegra compartir este momento contigo!",
                    "La emoción hace la vida más divertida"
                ],
                "baja": [
                    "Qué bien que estés emocionado",
                    "Eso suena emocionante",
                    "Me gusta verte así"
                ]
            },
            "agradecido": {
                "alta": [
                    "Aprecio mucho tus palabras {user_name}. Tú también haces mi día especial",
                    "Gracias a ti por ser tan maravilloso. Como un grano de café especial",
                    "Tu gratitud es como un rayo de sol en mi día"
                ],
                "media": [
                    "De nada, es un placer estar aquí para ti",
                    "Aprecio mucho tu agradecimiento",
                    "Me alegra poder ayudarte"
                ],
                "baja": [
                    "Gracias a ti",
                    "Un placer",
                    "Siempre aquí para ti"
                ]
            }
        }
    
    def generate_empathic_response(self,
                                  user_emotion: str,
                                  intensity: float,
                                  user_name: Optional[str],
                                  context: Dict) -> str:
        """
        Generar respuesta empática apropiada
        """
        # Determinar nivel de intensidad para la plantilla
        if intensity >= 0.7:
            intensity_level = "alta"
        elif intensity >= 0.4:
            intensity_level = "media"
        else:
            intensity_level = "baja"
        
        # Obtener plantillas para la emoción
        templates = self.empathy_templates.get(user_emotion, {}).get(
            intensity_level, 
            self.empathy_templates["feliz"]["media"]
        )
        
        response = random.choice(templates)
        
        # Personalizar
        if user_name:
            response = response.replace("{user_name}", user_name)
        else:
            response = response.replace("{user_name} ", "")
        
        # Añadir elementos de personalidad según contexto
        if context.get("topic") == "anime" and random.random() > 0.5:
            response += " " + random.choice([
                "*tararea opening de anime*",
                "✨",
                "🎌"
            ])
        elif context.get("topic") == "cafe" and random.random() > 0.5:
            response += " " + random.choice([
                "*sorbo de café*",
                "☕",
                "*prepara chemex*"
            ])
        
        return response


class EmotionalIntelligence:
    """
    Sistema principal de inteligencia emocional.
    Integra memoria, análisis y generación de respuestas.
    """
    
    def __init__(self, data_dir: str):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        
        # Componentes
        self.memory = EmotionalMemory(self.data_dir)
        self.analyzer = EmotionalAnalyzer()
        self.response_generator = EmotionalResponseGenerator()
        
        # Estado actual
        self.current_emotional_state = {
            "user_emotion": "neutral",
            "user_intensity": 0.5,
            "ania_empathy": 0.5,
            "last_interaction": None,
            "conversation_flow": []
        }
        
        # Hilo de consolidación
        self.consolidation_thread = None
        self.running = True
        
        self.logger = logging.getLogger("EmotionalIntelligence")
        
        # Iniciar consolidación periódica
        self._start_consolidation()
    
    def _start_consolidation(self):
        """Iniciar hilo de consolidación de memoria"""
        def consolidation_loop():
            while self.running:
                time.sleep(3600)  # Cada hora
                self.memory.consolidate_memories()
                self.logger.info("Memorias consolidadas")
        
        self.consolidation_thread = threading.Thread(
            target=consolidation_loop, 
            daemon=True
        )
        self.consolidation_thread.start()
    
    def process_interaction(self,
                           user_message: str,
                           ania_mood: str,
                           context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Procesar una interacción con inteligencia emocional
        
        Returns:
            Diccionario con análisis emocional y respuesta sugerida
        """
        # 1. Analizar emoción del usuario
        emotion, intensity, details = self.analyzer.analyze_emotion(user_message)
        
        # 2. Calcular nivel de empatía apropiado
        empathy = self.analyzer.calculate_empathy_score(emotion, intensity, ania_mood)
        
        # 3. Obtener memorias relevantes
        relevant_memories = self.memory.get_relevant_memories({
            "topic": context.get("topic"),
            "emotion": emotion,
            "time": datetime.now().isoformat()
        })
        
        # 4. Generar respuesta empática
        empathic_response = self.response_generator.generate_empathic_response(
            emotion, intensity, context.get("user_name"), context
        )
        
        # 5. Guardar esta interacción en memoria
        self.memory.add_memory(
            content=user_message,
            emotion=emotion,
            intensity=intensity,
            context={
                "topic": context.get("topic"),
                "ania_mood": ania_mood,
                "tags": context.get("tags", []),
                "empathy_used": empathy
            },
            importance=intensity * 0.7 + (0.3 if emotion != "neutral" else 0)
        )
        
        # 6. Actualizar estado actual
        self.current_emotional_state = {
            "user_emotion": emotion,
            "user_intensity": intensity,
            "ania_empathy": empathy,
            "last_interaction": datetime.now().isoformat(),
            "conversation_flow": self.current_emotional_state["conversation_flow"][-9:] + [{
                "timestamp": datetime.now().isoformat(),
                "user_emotion": emotion,
                "intensity": intensity,
                "topic": context.get("topic")
            }]
        }
        
        return {
            "user_emotion": emotion,
            "user_intensity": intensity,
            "emotion_details": details,
            "ania_empathy": empathy,
            "empathic_response": empathic_response,
            "relevant_memories": [
                {
                    "content": m["content"][:50] + "...",
                    "emotion": m["emotion"],
                    "timestamp": m["timestamp"]
                }
                for m in relevant_memories[:3]
            ]
        }
    
    def get_emotional_summary(self) -> Dict:
        """Obtener resumen del estado emocional actual"""
        # Analizar tendencias recientes
        recent_emotions = [
            step["user_emotion"] 
            for step in self.current_emotional_state["conversation_flow"]
        ]
        
        emotion_counts = Counter(recent_emotions)
        
        return {
            "current_state": self.current_emotional_state,
            "recent_trends": {
                "most_common": emotion_counts.most_common(1)[0][0] if emotion_counts else "neutral",
                "diversity": len(emotion_counts),
                "total_interactions": len(recent_emotions)
            },
            "user_patterns": self.memory.memories["user_patterns"],
            "emotional_triggers": dict(
                sorted(
                    self.memory.memories["emotional_triggers"].items(),
                    key=lambda x: x[1]["count"],
                    reverse=True
                )[:5]
            )
        }
    
    def stop(self):
        """Detener el sistema"""
        self.running = False
        if self.consolidation_thread:
            self.consolidation_thread.join(timeout=2)
        self.memory.save_memories()