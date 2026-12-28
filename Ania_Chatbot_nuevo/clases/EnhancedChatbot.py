# clases/EnhancedChatbot.py - Versión corregida y mejorada para ML + JSON
import os
import re
import random
import datetime
import math
from difflib import SequenceMatcher
import numpy as np

class EnhancedChatbot:
    """Chatbot robusto con soporte para JSON + modelo ML integrado"""
    
    def __init__(self, ml_model=None, ml_vectorizer=None, ml_encoder=None, ml_intents=None):
        # Conocimiento basado en reglas (diccionario y lista)
        self.knowledge_dict = {}  # Diccionario para acceso rápido por tag
        self.knowledge_list = []  # Lista para iteración
        self.user_name = "Viajero"
        self.conversation_history = []
        self.conversation_count = 0
        
        # Componentes de Machine Learning
        self.ml_model = ml_model
        self.ml_vectorizer = ml_vectorizer
        self.ml_encoder = ml_encoder
        self.ml_intents = ml_intents or {}
        
        # Verificar que el modelo tenga método predict (CORRECCIÓN CRÍTICA)
        self.ml_enabled = (
            self.ml_model is not None and 
            self.ml_vectorizer is not None and
            hasattr(self.ml_model, 'predict')  # VERIFICACIÓN AÑADIDA
        )
        
        # Mapeo interno para respuestas ML rápidas
        self.ml_tag_to_responses = {}
        if self.ml_enabled and self.ml_intents:
            for tag, intent_data in self.ml_intents.items():
                responses = intent_data.get("responses", [])
                if responses:
                    self.ml_tag_to_responses[tag] = responses
        
        # Caché y estadísticas
        self.response_cache = {}
        self.stats = {
            "rule_based": 0,
            "ml_predictions": 0,
            "total_requests": 0,
            "cache_hits": 0
        }

    def load_knowledge(self, knowledge_base):
        """Carga conocimientos desde lista o diccionario de intents"""
        self.knowledge_dict = {}
        self.knowledge_list = []
        
        if isinstance(knowledge_base, dict):
            # Si es diccionario (tag -> intent)
            for tag, intent in knowledge_base.items():
                if isinstance(intent, dict):
                    intent['tag'] = tag
                    self.knowledge_list.append(intent)
                    self.knowledge_dict[tag] = intent
        elif isinstance(knowledge_base, list):
            # Si es lista de intents
            for item in knowledge_base:
                if isinstance(item, dict):
                    tag = item.get('tag', f"tag_{len(self.knowledge_list)}")
                    self.knowledge_list.append(item)
                    self.knowledge_dict[tag] = item
        else:
            # Formato desconocido
            print(f"⚠️ Formato de conocimiento no reconocido: {type(knowledge_base)}")
            return 0
        
        print(f"✅ Conocimiento cargado: {len(self.knowledge_list)} intents, {len(self.knowledge_dict)} tags únicos")
        return len(self.knowledge_list)

    @property
    def knowledge_base(self):
        """Propiedad para compatibilidad con la GUI"""
        return self.knowledge_dict

    def _predict_ml(self, user_input):
        """Predice intención usando modelo ML - CORREGIDO"""
        if not self.ml_enabled:
            return None, 0.0

        try:
            # Preprocesar entrada
            clean_input = re.sub(r'[^\w\sáéíóúñ]', '', user_input.lower()).strip()
            if not clean_input:
                return None, 0.0
                
            # Vectorizar
            X = self.ml_vectorizer.transform([clean_input])
            
            # Verificar que el modelo tenga método predict
            if not hasattr(self.ml_model, 'predict'):
                print("⚠️ Modelo ML no tiene método predict")
                self.ml_enabled = False
                return None, 0.0
            
            # Predecir
            pred = self.ml_model.predict(X)
            if len(pred) == 0:
                return None, 0.0
                
            pred_value = pred[0]
            confidence = 0.0
            
            # Obtener confianza si está disponible
            if hasattr(self.ml_model, 'predict_proba'):
                try:
                    proba = self.ml_model.predict_proba(X)
                    if proba.size > 0:
                        confidence = float(proba.max())
                except:
                    pass
            
            # Decodificar etiqueta
            tag = str(pred_value)
            if self.ml_encoder and hasattr(self.ml_encoder, 'inverse_transform'):
                try:
                    tag = self.ml_encoder.inverse_transform([pred_value])[0]
                except Exception as e:
                    print(f"⚠️ Error decodificando tag: {e}")

            # Buscar respuestas
            if tag in self.ml_tag_to_responses:
                responses = self.ml_tag_to_responses[tag]
                if responses:
                    response = random.choice(responses)
                    self.stats["ml_predictions"] += 1
                    return response, confidence
            else:
                # Intentar buscar respuestas en ml_intents
                if tag in self.ml_intents:
                    responses = self.ml_intents[tag].get("responses", [])
                    if responses:
                        response = random.choice(responses)
                        self.stats["ml_predictions"] += 1
                        return response, confidence

        except Exception as e:
            print(f"⚠️ Error en predicción ML: {e}")
        return None, 0.0

    def _find_rule_based(self, user_input):
        """Busca respuesta en conocimiento basado en reglas"""
        user_lower = user_input.lower().strip()
        best_score = 0.0
        best_response = None
        best_tag = None

        for item in self.knowledge_list:
            patterns = item.get("patterns", [])
            responses = item.get("responses", [])
            tag = item.get("tag", "")
            
            if not patterns or not responses:
                continue

            for pattern in patterns:
                pattern_lower = pattern.lower()
                
                # Coincidencia exacta
                if pattern_lower == user_lower:
                    self.stats["rule_based"] += 1
                    return random.choice(responses), tag
                
                # Coincidencia parcial con SequenceMatcher
                score = SequenceMatcher(None, user_lower, pattern_lower).ratio()
                
                # Bonus por palabras clave comunes
                user_words = set(re.findall(r'\w+', user_lower))
                pattern_words = set(re.findall(r'\w+', pattern_lower))
                common_words = user_words & pattern_words
                
                if common_words:
                    score += len(common_words) * 0.1
                    # Bonus extra si hay palabras importantes
                    important_words = {'hola', 'adiós', 'gracias', 'por favor', 'ayuda', 'cómo', 'qué', 'dónde'}
                    if any(word in important_words for word in common_words):
                        score += 0.2
                
                if score > best_score:
                    best_score = score
                    best_response = responses
                    best_tag = tag

        # Umbral de confianza
        if best_score > 0.4 and best_response:
            self.stats["rule_based"] += 1
            return random.choice(best_response), best_tag
        
        return None, None

    def get_response(self, user_input, context=None):
        """Obtiene respuesta usando ML (prioridad) o reglas"""
        self.conversation_count += 1
        self.stats["total_requests"] += 1
        user_input = user_input.strip()

        # Comandos especiales
        if user_input.lower() in ['/help', '/ayuda', '/comandos']:
            return self._get_help_response()
        elif user_input.lower() in ['/stats', '/estadisticas']:
            return self._get_stats_response()
        elif user_input.lower().startswith('/calcula'):
            return self._calculate_expression(user_input)
        elif user_input.lower().startswith('/tag'):
            return self._predict_tag_response(user_input)

        # Respuesta en caché
        if user_input in self.response_cache:
            self.stats["cache_hits"] += 1
            return self.response_cache[user_input]

        # 1. Intentar con ML primero
        if self.ml_enabled and len(user_input) > 2:
            ml_resp, conf = self._predict_ml(user_input)
            if ml_resp and conf > 0.3:  # Umbral de confianza más bajo
                # Formatear respuesta con indicador de confianza
                if conf > 0.7:
                    final_resp = f"{ml_resp} [🤖ML {conf:.2f}]"
                elif conf > 0.5:
                    final_resp = f"{ml_resp} [⚡ML {conf:.2f}]"
                else:
                    final_resp = ml_resp
                
                self.response_cache[user_input] = final_resp
                self.conversation_history.append({
                    "user": user_input,
                    "bot": final_resp,
                    "timestamp": datetime.datetime.now().isoformat(),
                    "source": "ml",
                    "confidence": conf
                })
                return final_resp

        # 2. Buscar en reglas
        rule_resp, tag = self._find_rule_based(user_input)
        if rule_resp:
            response_text = f"{rule_resp}"
            if tag:
                response_text += f" [🏷️{tag}]"
            
            self.response_cache[user_input] = response_text
            self.conversation_history.append({
                "user": user_input,
                "bot": response_text,
                "timestamp": datetime.datetime.now().isoformat(),
                "source": "rules",
                "tag": tag
            })
            return response_text

        # 3. Respuesta por defecto inteligente
        fallbacks = [
            f"¡Waku waku! {self.user_name}, esa pregunta es interesante pero aún no la tengo en mi base. [toma un sorbo de café]",
            f"Analizando tu consulta... Parece que necesito aprender más sobre eso. [anota en su libreta digital]",
            f"Vaya, {self.user_name}, eso es nuevo para mí. ¿Podrías reformular la pregunta? [lanza brillitos de curiosidad]",
            f"Mi algoritmo está procesando... Déjame consultar mis fuentes. [parpadea sus ojos anime]",
            f"Interesante pregunta. Todavía estoy aprendiendo sobre ese tema. ¿Algo más en lo que pueda ayudarte?",
            f"¡Oh! Parece que he encontrado un vacío en mi conocimiento. Lo registraré para aprender. [💾]"
        ]
        
        response = random.choice(fallbacks)
        self.response_cache[user_input] = response
        self.conversation_history.append({
            "user": user_input,
            "bot": response,
            "timestamp": datetime.datetime.now().isoformat(),
            "source": "fallback"
        })
        return response

    def _get_help_response(self):
        """Genera respuesta de ayuda"""
        help_text = """
¡Hola! Soy Ania π+, tu asistente virtual. Puedo ayudarte con:

🔍 **COMANDOS DISPONIBLES:**
/ayuda, /help - Muestra esta ayuda
/estadisticas, /stats - Estadísticas del chatbot
/conocimientos - Info sobre mi base de conocimiento
/tag [texto] - Predice el tag de un texto
/respuesta [tag] - Obtiene respuesta por tag
/preguntas [tag] - Muestra preguntas de un tag
/calcula [expresión] - Calculadora básica

💬 **INTERACCIÓN:**
Solo escribe tu pregunta normalmente
Uso ML cuando tengo alta confianza
Tengo personalidad anime + café

¿En qué más puedo ayudarte? ☕✨
"""
        return help_text

    def _get_stats_response(self):
        """Genera respuesta con estadísticas"""
        stats = self.get_knowledge_stats()
        return f"""
📊 **ESTADÍSTICAS DE ANIA:**
• Conversaciones: {self.conversation_count}
• Patrones cargados: {stats['total_patterns']}
• Respuestas disponibles: {stats['total_responses']}
• ML activado: {'✅ Sí' if self.ml_enabled else '❌ No'}
• Cache hits: {stats['cache_hits']}
• Historial: {len(self.conversation_history)} mensajes
✨ ¡Sigo aprendiendo cada día! 🤖
"""

    def _calculate_expression(self, user_input):
        """Calcula expresión matemática"""
        try:
            expr = user_input[8:].strip()  # Quitar "/calcula "
            if not expr:
                return "Uso: /calcula [expresión matemática]\nEj: /calcula 5+3*2"
            
            # Reemplazar palabras por operadores
            expr = expr.replace('por', '*').replace('dividido entre', '/')
            expr = expr.replace('más', '+').replace('menos', '-')
            
            # Evaluar de forma segura
            allowed_chars = set('0123456789+-*/(). ')
            if not all(c in allowed_chars for c in expr):
                return "❌ Expresión contiene caracteres no permitidos"
            
            result = eval(expr, {"__builtins__": {}}, {})
            return f"🧮 Resultado: {expr} = {result}"
        except Exception as e:
            return f"❌ Error en cálculo: {str(e)}"

    def _predict_tag_response(self, user_input):
        """Predice el tag para un texto"""
        if not user_input.startswith('/tag '):
            return "Uso: /tag [texto a analizar]"
        
        text = user_input[5:].strip()
        if not text:
            return "Por favor, escribe un texto después de /tag"
        
        if self.ml_enabled:
            try:
                # Usar la lógica de predicción ML
                clean_input = re.sub(r'[^\w\sáéíóúñ]', '', text.lower()).strip()
                X = self.ml_vectorizer.transform([clean_input])
                pred = self.ml_model.predict(X)[0]
                
                tag = str(pred)
                if self.ml_encoder and hasattr(self.ml_encoder, 'inverse_transform'):
                    try:
                        tag = self.ml_encoder.inverse_transform([pred])[0]
                    except:
                        pass
                
                confidence = 0.0
                if hasattr(self.ml_model, 'predict_proba'):
                    proba = self.ml_model.predict_proba(X)
                    confidence = float(proba.max())
                
                return f"🔍 Predicción: '{text}'\n🏷️ Tag: {tag}\n🎯 Confianza: {confidence:.2%}"
            except Exception as e:
                return f"❌ Error en predicción: {str(e)}"
        else:
            return "❌ ML no está disponible para predicciones"

    def get_knowledge_stats(self):
        """Devuelve estadísticas de uso y conocimiento"""
        total_patterns = sum(len(item.get("patterns", [])) for item in self.knowledge_list)
        total_responses = sum(len(item.get("responses", [])) for item in self.knowledge_list)
        
        # Contar patrones por tag
        tags_info = {}
        for tag, intent in self.knowledge_dict.items():
            patterns = intent.get("patterns", [])
            if patterns:
                tags_info[tag] = len(patterns)
        
        return {
            "total_items": len(self.knowledge_list),
            "total_patterns": total_patterns,
            "total_responses": total_responses,
            "unique_tags": len(self.knowledge_dict),
            "tags": tags_info,
            "ml_enabled": self.ml_enabled,
            "ml_tags": len(self.ml_tag_to_responses),
            "conversation_count": self.conversation_count,
            "ml_predictions": self.stats["ml_predictions"],
            "rule_based_responses": self.stats["rule_based"],
            "cache_hits": self.stats["cache_hits"],
            "total_requests": self.stats["total_requests"],
            "history_length": len(self.conversation_history)
        }

    def get_questions_by_tag(self, tag):
        """Obtiene preguntas asociadas a un tag específico"""
        if tag in self.knowledge_dict:
            intent = self.knowledge_dict[tag]
            patterns = intent.get("patterns", [])
            responses = intent.get("responses", [])
            
            return {
                "tag": tag,
                "patterns": patterns,
                "responses": responses,
                "pattern_count": len(patterns),
                "response_count": len(responses)
            }
        elif tag in self.ml_intents:
            # Buscar en intents ML
            patterns = self.ml_intents[tag].get("patterns", [])
            responses = self.ml_intents[tag].get("responses", [])
            
            return {
                "tag": tag,
                "patterns": patterns,
                "responses": responses,
                "pattern_count": len(patterns),
                "response_count": len(responses),
                "source": "ml"
            }
        else:
            return None

    def get_response_by_tag(self, tag):
        """Obtiene una respuesta específica por tag"""
        if tag in self.knowledge_dict:
            responses = self.knowledge_dict[tag].get("responses", [])
            if responses:
                return random.choice(responses)
        elif tag in self.ml_tag_to_responses:
            responses = self.ml_tag_to_responses[tag]
            if responses:
                return random.choice(responses)
        elif tag in self.ml_intents:
            responses = self.ml_intents[tag].get("responses", [])
            if responses:
                return random.choice(responses)
        
        return f"No tengo respuestas para el tag '{tag}'"

    def clear_cache(self):
        """Limpia la caché de respuestas"""
        self.response_cache.clear()
        return "✅ Caché limpiada correctamente"

    def export_conversation(self, filename=None):
        """Exporta el historial de conversación"""
        if not filename:
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"ania_conversation_{timestamp}.json"
        
        try:
            import json
            export_data = {
                "metadata": {
                    "export_date": datetime.datetime.now().isoformat(),
                    "total_messages": len(self.conversation_history),
                    "user_name": self.user_name
                },
                "conversation": self.conversation_history
            }
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, ensure_ascii=False, indent=2)
            
            return f"✅ Historial exportado a {filename}"
        except Exception as e:
            return f"❌ Error al exportar: {str(e)}"