# ============================
# CLASE 6: IntelligentResponseFinder (OPTIMIZADA CON CACHÉ)
# ============================
import re
import random

class IntelligentResponseFinder:
    """Buscador de respuestas optimizado con caché"""
    
    def __init__(self, knowledge_base, nlp_processor=None):
        self.knowledge_base = knowledge_base
        
        # Importar dentro del método para evitar import circular
        from .AdvancedNLPProcessor import AdvancedNLPProcessor
        from .AdvancedTextNormalizer import AdvancedTextNormalizer
        from .MathProcessor import MathProcessor
        
        self.nlp = nlp_processor or AdvancedNLPProcessor()
        self.normalizer = AdvancedTextNormalizer()
        self.math_processor = MathProcessor()
        
        # Caché para respuestas frecuentes
        self.response_cache = {}
        self.cache_hits = 0
        self.cache_misses = 0
        
        # Índice para búsqueda rápida
        self._build_search_index()
        
        print(f"✅ Response Finder: {len(self.knowledge_base.get('entrenar', []))} intenciones cargadas")
    
    def _build_search_index(self):
        """Construye un índice para búsqueda rápida"""
        self.keyword_index = {}
        
        for idx, intent in enumerate(self.knowledge_base.get("entrenar", [])):
            if "patterns" in intent:
                for pattern in intent["patterns"]:
                    try:
                        normalized_pattern = self.normalizer.normalize_text(pattern)
                        words = set(normalized_pattern.split())
                        for word in words:
                            if len(word) > 1:  # Ignorar palabras de 1 letra
                                if word not in self.keyword_index:
                                    self.keyword_index[word] = []
                                if idx not in self.keyword_index[word]:
                                    self.keyword_index[word].append(idx)
                    except:
                        continue
    
    def find_best_response(self, user_input, context=None):
        """Búsqueda rápida de respuesta optimizada"""
        # 1. Verificar caché primero
        cache_key = user_input[:100].lower().strip()
        if cache_key in self.response_cache:
            self.cache_hits += 1
            return self.response_cache[cache_key]
        
        self.cache_misses += 1
        
        # 2. Verificar operaciones matemáticas (rápido)
        math_result = self.math_processor.procesar_expresion_matematica(user_input)
        if math_result and math_result != "ERROR":
            response = self._format_math_response(math_result, user_input)
            self.response_cache[cache_key] = response
            return response
        
        # 3. Procesar con normalizador
        texto_procesado = self.normalizer.normalize_text(user_input)
        
        # 4. Búsqueda por palabras clave (más rápido)
        response = self._keyword_search_fast(texto_procesado)
        if response:
            self.response_cache[cache_key] = response
            return response
        
        # 5. Búsqueda por similitud (fallback)
        response = self._similarity_search_fast(texto_procesado)
        if response:
            self.response_cache[cache_key] = response
            return response
        
        # 6. Respuesta por defecto
        response = self._default_response_fast(texto_procesado)
        self.response_cache[cache_key] = response
        
        # Limpiar caché si es muy grande
        if len(self.response_cache) > 500:
            self.response_cache.clear()
        
        return response
    
    def _keyword_search_fast(self, texto_procesado):
        """Búsqueda por palabras clave optimizada"""
        palabras = set(texto_procesado.split())
        palabras = {p for p in palabras if len(p) > 2}  # Solo palabras de más de 2 letras
        
        if not palabras:
            return None
        
        # Buscar intents que contengan estas palabras
        intent_scores = {}
        
        for palabra in palabras:
            if palabra in self.keyword_index:
                for idx in self.keyword_index[palabra]:
                    if idx not in intent_scores:
                        intent_scores[idx] = 0
                    intent_scores[idx] += 1
        
        # Encontrar el intent con mejor puntuación
        if intent_scores:
            best_idx = max(intent_scores, key=intent_scores.get)
            if intent_scores[best_idx] >= 1:  # Al menos una palabra coincidente
                intent = self.knowledge_base["entrenar"][best_idx]
                return random.choice(intent["responses"])
        
        return None
    
    def _similarity_search_fast(self, texto_procesado):
        """Búsqueda por similitud simplificada"""
        palabras_input = set(texto_procesado.split())
        palabras_input = {p for p in palabras_input if len(p) > 2}
        
        if not palabras_input:
            return None
        
        best_score = 0
        best_response = None
        
        for intent in self.knowledge_base.get("entrenar", []):
            if "patterns" in intent:
                for pattern in intent["patterns"]:
                    try:
                        palabras_pattern = set(self.normalizer.normalize_text(pattern).split())
                        palabras_pattern = {p for p in palabras_pattern if len(p) > 2}
                        
                        if palabras_input and palabras_pattern:
                            # Similitud simple
                            comunes = len(palabras_input.intersection(palabras_pattern))
                            if comunes > 0:
                                score = comunes / len(palabras_input.union(palabras_pattern))
                                if score > best_score and score > 0.3:
                                    best_score = score
                                    best_response = random.choice(intent["responses"])
                    except:
                        continue
        
        return best_response
    
    def _default_response_fast(self, texto_procesado):
        """Respuesta por defecto optimizada"""
        # Usar NLP para detección rápida de intención
        from .AdvancedNLPProcessor import AdvancedNLPProcessor
        nlp_processor = AdvancedNLPProcessor()
        intencion = nlp_processor.detectar_intencion_rapida(texto_procesado)
        
        respuestas_por_intencion = {
            'saludo': [
                "¡Hola! ¿Cómo estás hoy? [sonríe]",
                "¡Saludos! Me alegra verte. [brilla]",
                "¡Hey! Lista para conversar. [toma café]"
            ],
            'despedida': [
                "¡Hasta luego! Que tengas buen día. [hace peace]",
                "¡Nos vemos! Cuídate. [sonríe]",
                "¡Adiós! Espero verte pronto. [lanza brillitos]"
            ],
            'pregunta': [
                "Interesante pregunta. [piensa]",
                "Vaya, buena pregunta. [acaricia collar]",
                "Hmm, me gusta tu curiosidad. [toma café]"
            ],
            'gratitud': [
                "¡De nada! Para eso estoy. [sonríe]",
                "No hay de qué. [brilla]",
                "¡Un honor! [hace reverencia]"
            ]
        }
        
        return random.choice(respuestas_por_intencion.get(intencion, [
            "Interesante. [sonríe] ¿Podrías contarme más?",
            "Vaya, eso suena fascinante. [toma café]",
            "Me gusta este tema. [acaricia collar]"
        ]))
    
    def _format_math_response(self, result, original_input):
        """Formatea respuesta matemática"""
        if "ERROR" in result:
            return "[acaricia su collar] No pude procesar esa operación. ¿Podrías formularla de otra forma?"

        # Usar NLP para enriquecer respuesta
        if hasattr(self, 'nlp'):
            categoria = self.nlp._detectar_categoria_en_respuesta("matemáticas")
            respuesta_base = f"[sonrie] ¡Calculado! {original_input} = {result}"
            respuesta_enriquecida = self.nlp.enriquecer_respuesta_con_jerga(respuesta_base, categoria)
            return respuesta_enriquecida

        responses = [
            f"[sonrie] ¡Calculado! {original_input} = {result} ¡Tan preciso como π!",
            f"[hace peace] Resultado: {result} ¡Nivel matemático Overlord!",
            f"[toma café] Aquí tienes: {result} ¡Las matemáticas son como magia de sistema!"
        ]
        return random.choice(responses)
    
    def get_cache_stats(self):
        """Obtiene estadísticas del caché de respuestas"""
        total = max(self.cache_hits + self.cache_misses, 1)
        return {
            'hits': self.cache_hits,
            'misses': self.cache_misses,
            'size': len(self.response_cache),
            'hit_rate': self.cache_hits / total,
            'total_searches': total
        }