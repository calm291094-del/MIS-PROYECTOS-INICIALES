"""
bases/nlp_processor.py
Procesador de lenguaje natural avanzado para Ania.
Incluye análisis de intenciones, entidades y sentimientos.
"""

import re
import json
from collections import defaultdict
from datetime import datetime
from pathlib import Path
import logging
import math

class NLPProcessor:
    """
    Procesador de lenguaje natural para entender mejor las intenciones del usuario.
    """
    
    def __init__(self, data_dir):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        
        # Archivos de entrenamiento
        self.intents_file = self.data_dir / "nlp_intents.json"
        
        # Cargar o crear intenciones
        self.intents = self._load_intents()
        
        # Modelos de lenguaje (simplificados)
        self.word_vectors = {}  # Para futura expansión
        self.intent_patterns = self._compile_patterns()
        
        self.logger = logging.getLogger("NLPProcessor")
        print(f"✅ NLPProcessor inicializado con {len(self.intents)} intenciones")
    
    def _load_intents(self):
        """Cargar intenciones predefinidas"""
        default_intents = {
            "saludar": {
                "patterns": [
                    r"\bhola\b", r"\bbuenos? días?\b", r"\bbuenas? (tardes|noches)\b",
                    r"\bhey\b", r"\bhi\b", r"\bqué tal\b", r"\bcomo andas\b"
                ],
                "responses": ["saludo"],
                "entities": [],
                "priority": 1
            },
            "despedirse": {
                "patterns": [
                    r"\badiós\b", r"\bhasta luego\b", r"\bnos vemos\b", 
                    r"\bchao\b", r"\bbye\b", r"\bhasta pronto\b"
                ],
                "responses": ["adios"],
                "entities": [],
                "priority": 1
            },
            "preguntar_nombre": {
                "patterns": [
                    r"\bcómo te llamas\b", r"\bquién eres\b", r"\btu nombre\b",
                    r"\bpresentate\b", r"\bquién soy\b"
                ],
                "responses": ["presentacion"],
                "entities": [],
                "priority": 2
            },
            "decir_nombre": {
                "patterns": [
                    r"\bme llamo (\w+)\b", r"\bsoy (\w+)\b", 
                    r"\bmi nombre es (\w+)\b", r"\bpuedes llamarme (\w+)\b"
                ],
                "responses": ["nombre_registrado"],
                "entities": ["nombre"],
                "priority": 3
            },
            "pedir_recomendacion_anime": {
                "patterns": [
                    r"\brecomienda (?:un |algún )?anime\b", 
                    r"\bqué anime (?:ver|mirar|recomiendas)\b",
                    r"\bbusco anime (?:de|para)\b",
                    r"\bme gusta el anime\b",
                    r"\bquiero ver (?:un )?anime\b"
                ],
                "responses": ["recomendacion_anime"],
                "entities": ["genero"],
                "priority": 2
            },
            "pedir_recomendacion_cafe": {
                "patterns": [
                    r"\brecomienda (?:un |algún )?café\b", 
                    r"\bqué café (?:comprar|probar|recomiendas)\b",
                    r"\bme gusta el café\b",
                    r"\bquiero (?:probar|tomar) café\b"
                ],
                "responses": ["recomendacion_cafe"],
                "entities": ["tipo"],
                "priority": 2
            },
            "expresar_emocion": {
                "patterns": [
                    r"\bestoy (triste|feliz|enojado|ansioso|cansado|emocionado)\b",
                    r"\bme siento (mal|bien|genial|terrible)\b",
                    r"\bqué (?:triste|feliz|difícil)\b",
                    r"\bno me siento (?:bien|feliz)\b"
                ],
                "responses": ["apoyo_emocional"],
                "entities": ["emoción"],
                "priority": 3
            },
            "preguntar_hora": {
                "patterns": [
                    r"\bqué hora es\b", r"\bhora actual\b", 
                    r"\bme dices la hora\b", r"\bqué horas son\b"
                ],
                "responses": ["hora"],
                "entities": [],
                "priority": 1
            },
            "pedir_ayuda": {
                "patterns": [
                    r"\bayuda\b", r"\bqué puedes hacer\b", r"\bfunciones\b",
                    r"\bcómo (?:funcionas|trabajas)\b", r"\bpara qué sirves\b"
                ],
                "responses": ["ayuda"],
                "entities": [],
                "priority": 1
            },
            "agradecer": {
                "patterns": [
                    r"\bgracias\b", r"\bgrax\b", r"\bthx\b", 
                    r"\bte agradezco\b", r"\bmuchas gracias\b"
                ],
                "responses": ["de_nada"],
                "entities": [],
                "priority": 1
            },
            "planificar_actividad": {
                "patterns": [
                    r"\bquiero planificar\b", r"\bayúdame a organizar\b",
                    r"\bnecesito un plan (?:para|de)\b", r"\bvamos a (?:hacer|organizar)\b",
                    r"\bqué puedo hacer (?:hoy|esta noche|mañana)\b"
                ],
                "responses": ["planificacion"],
                "entities": ["actividad", "tiempo"],
                "priority": 2
            },
            "hablar_zombies": {
                "patterns": [
                    r"\bzombies?\b", r"\bapocalipsis\b", r"\bsupervivencia\b",
                    r"\bzombieland\b", r"\bwalking dead\b", r"\breglas? zombie\b"
                ],
                "responses": ["consejos_zombie"],
                "entities": ["regla"],
                "priority": 2
            }
        }
        
        if self.intents_file.exists():
            try:
                with open(self.intents_file, 'r', encoding='utf-8') as f:
                    loaded = json.load(f)
                    # Combinar con default (priorizar loaded)
                    for key, value in default_intents.items():
                        if key not in loaded:
                            loaded[key] = value
                    return loaded
            except Exception as e:
                self.logger.error(f"Error cargando intents: {e}")
                return default_intents
        
        # Guardar intents por defecto
        try:
            with open(self.intents_file, 'w', encoding='utf-8') as f:
                json.dump(default_intents, f, indent=2, ensure_ascii=False)
        except Exception as e:
            self.logger.error(f"Error guardando intents: {e}")
        
        return default_intents
    
    def _compile_patterns(self):
        """Compilar patrones regex para búsqueda rápida"""
        patterns = {}
        for intent_name, intent_data in self.intents.items():
            compiled = []
            for pattern in intent_data.get("patterns", []):
                try:
                    compiled.append(re.compile(pattern, re.IGNORECASE))
                except re.error as e:
                    self.logger.warning(f"Error compilando patrón '{pattern}': {e}")
            patterns[intent_name] = compiled
        return patterns
    
    def analyze(self, text):
        """
        Analizar texto completo: intención + entidades + sentimiento
        
        Returns:
            dict: Resultado del análisis
        """
        # 1. Detectar intención principal
        intent, confidence = self.detect_intent(text)
        
        # 2. Extraer entidades
        entities = self.extract_entities(text, intent)
        
        # 3. Analizar sentimiento
        sentiment = self.analyze_sentiment(text)
        
        # 4. Detectar temas secundarios
        topics = self.detect_topics(text)
        
        return {
            "primary_intent": intent,
            "confidence": confidence,
            "entities": entities,
            "sentiment": sentiment,
            "topics": topics,
            "original_text": text,
            "timestamp": datetime.now().isoformat()
        }
    
    def detect_intent(self, text):
        """
        Detectar la intención principal del texto
        
        Returns:
            tuple: (intent_name, confidence_score)
        """
        text_lower = text.lower()
        scores = defaultdict(float)
        
        for intent_name, patterns in self.intent_patterns.items():
            intent_score = 0
            matches = 0
            
            for pattern in patterns:
                if pattern.search(text):
                    matches += 1
                    # Longitud del match como factor de confianza
                    match_length = len(pattern.pattern)
                    intent_score += min(1.0, match_length / 20)  # Normalizar
            
            if matches > 0:
                # Normalizar por número de patrones
                total_patterns = len(patterns)
                if total_patterns > 0:
                    normalized_score = intent_score / total_patterns
                    # Ajustar por prioridad
                    priority = self.intents[intent_name].get("priority", 1)
                    scores[intent_name] = normalized_score * (1 + priority * 0.1)
        
        if not scores:
            return "conversacion_general", 0.3
        
        # Obtener mejor intención
        best_intent = max(scores, key=scores.get)
        best_score = min(1.0, scores[best_intent])
        
        return best_intent, best_score
    
    def extract_entities(self, text, intent):
        """
        Extraer entidades del texto basado en la intención
        
        Args:
            text: Texto a analizar
            intent: Intención detectada
            
        Returns:
            dict: Entidades extraídas
        """
        entities = {}
        text_lower = text.lower()
        
        # Entidades comunes para todas las intenciones
        # Nombre
        nombre_match = re.search(r'(?:me llamo|soy|mi nombre es|llámame)\s+(\w+)', text_lower)
        if nombre_match:
            entities["nombre"] = nombre_match.group(1).capitalize()
        
        # Tiempo
        tiempo_match = re.search(r'\b(hoy|mañana|esta noche|esta tarde|esta mañana)\b', text_lower)
        if tiempo_match:
            entities["tiempo"] = tiempo_match.group(1)
        
        # Números
        numero_match = re.search(r'\b(\d+)\b', text_lower)
        if numero_match:
            entities["numero"] = int(numero_match.group(1))
        
        # Entidades específicas por intención
        if intent == "expresar_emocion":
            emociones = ["triste", "feliz", "enojado", "ansioso", "cansado", "emocionado"]
            for emocion in emociones:
                if emocion in text_lower:
                    entities["emocion"] = emocion
                    break
        
        elif intent == "pedir_recomendacion_anime":
            generos = ["isekai", "shonen", "shojo", "mecha", "romance", "comedia", "drama"]
            for genero in generos:
                if genero in text_lower:
                    entities["genero"] = genero
                    break
        
        elif intent == "pedir_recomendacion_cafe":
            tipos = ["etíope", "colombiano", "brasileño", "keniata", "espresso", "pour-over"]
            for tipo in tipos:
                if tipo in text_lower:
                    entities["tipo"] = tipo
                    break
        
        elif intent == "hablar_zombies":
            reglas = ["cardio", "double tap", "cinturón", "viajar ligero", "baños"]
            for regla in reglas:
                if regla in text_lower:
                    entities["regla"] = regla
                    break
        
        return entities
    
    def analyze_sentiment(self, text):
        """
        Analizar sentimiento del texto (positivo/negativo/neutral)
        
        Returns:
            dict: Análisis de sentimiento
        """
        text_lower = text.lower()
        
        # Palabras positivas
        positive_words = [
            "bien", "genial", "excelente", "feliz", "contento", "alegre",
            "maravilloso", "fantástico", "increíble", "me encanta", "amor",
            "gracias", "bonito", "lindo", "perfecto", "estupendo"
        ]
        
        # Palabras negativas
        negative_words = [
            "mal", "triste", "horrible", "terrible", "odio", "peor",
            "fatal", "deprimido", "enojado", "frustrado", "molesto",
            "difícil", "problema", "error", "fallo", "arrepentido"
        ]
        
        # Intensificadores
        intensifiers = ["muy", "mucho", "bastante", "extremadamente", "totalmente"]
        
        positive_score = 0
        negative_score = 0
        intensity = 1.0
        
        # Buscar intensificadores
        for intensifier in intensifiers:
            if intensifier in text_lower:
                intensity = 1.5
                break
        
        # Contar palabras positivas y negativas
        for word in positive_words:
            if word in text_lower:
                positive_score += 1
        
        for word in negative_words:
            if word in text_lower:
                negative_score += 1
        
        # Calcular sentimiento
        total = positive_score + negative_score
        if total == 0:
            sentiment = "neutral"
            score = 0.5
        else:
            raw_score = (positive_score - negative_score) / total
            # Normalizar a 0-1
            score = (raw_score + 1) / 2
            # Aplicar intensidad
            score = min(1.0, max(0.0, score * intensity))
            
            if score > 0.6:
                sentiment = "positivo"
            elif score < 0.4:
                sentiment = "negativo"
            else:
                sentiment = "neutral"
        
        return {
            "sentiment": sentiment,
            "score": score,
            "positive_count": positive_score,
            "negative_count": negative_score,
            "intensity": intensity
        }
    
    def detect_topics(self, text):
        """
        Detectar temas secundarios en el texto
        
        Returns:
            list: Temas detectados
        """
        text_lower = text.lower()
        topics = []
        
        topic_keywords = {
            "cafe": ["café", "cafe", "espresso", "barista", "taza", "granos"],
            "anime": ["anime", "manga", "isekai", "personaje", "temporada"],
            "zombie": ["zombie", "apocalipsis", "supervivencia", "zombieland"],
            "comida": ["pan", "receta", "cocinar", "postre", "horno", "masa"],
            "tecnologia": ["programar", "código", "python", "computadora"],
            "productividad": ["tarea", "recordatorio", "organizar", "plan"],
            "emociones": ["triste", "feliz", "siento", "emoción", "ánimo"],
            "tiempo": ["hora", "día", "fecha", "hoy", "mañana", "noche"]
        }
        
        for topic, keywords in topic_keywords.items():
            for keyword in keywords:
                if keyword in text_lower:
                    if topic not in topics:
                        topics.append(topic)
                    break
        
        return topics
    
    def add_intent(self, name, patterns, responses, entities=None, priority=1):
        """
        Agregar una nueva intención al sistema
        
        Args:
            name: Nombre de la intención
            patterns: Lista de patrones regex
            responses: Lista de respuestas asociadas
            entities: Lista de entidades esperadas
            priority: Prioridad (1-5)
        """
        self.intents[name] = {
            "patterns": patterns,
            "responses": responses,
            "entities": entities or [],
            "priority": min(5, max(1, priority))
        }
        
        # Recompilar patrones
        self.intent_patterns[name] = []
        for pattern in patterns:
            try:
                self.intent_patterns[name].append(re.compile(pattern, re.IGNORECASE))
            except re.error as e:
                self.logger.error(f"Error compilando patrón para {name}: {e}")
        
        # Guardar
        self._save_intents()
        
        return True
    
    def _save_intents(self):
        """Guardar intenciones en archivo"""
        try:
            with open(self.intents_file, 'w', encoding='utf-8') as f:
                json.dump(self.intents, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            self.logger.error(f"Error guardando intents: {e}")
            return False
    
    def get_suggested_responses(self, intent, entities=None):
        """
        Obtener respuestas sugeridas para una intención
        
        Args:
            intent: Nombre de la intención
            entities: Entidades extraídas
            
        Returns:
            list: Respuestas sugeridas
        """
        intent_data = self.intents.get(intent, {})
        responses = intent_data.get("responses", [])
        
        # Aquí se podría personalizar según entidades
        return responses