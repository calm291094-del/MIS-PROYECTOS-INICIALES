"""
bases/chat_system.py

Sistema de chat para Ania con soporte multi-agente
VERSIÓN COMPLETA CON CARGA DE JSON Y AGENTES
"""

import json
import random
import re
from pathlib import Path
from datetime import datetime
from collections import defaultdict
import logging
import traceback


class ChatSystem:
    """
    Sistema de chat principal de Ania con integración multi-agente
    """

    def __init__(self, json_path, orchestrator=None, emotional_intelligence=None):
        """
        Inicializar sistema de chat

        Args:
            json_path: Ruta al archivo JSON con respuestas
            orchestrator: Sistema multi-agente (opcional)
            emotional_intelligence: Inteligencia emocional (opcional)
        """
        self.json_path = Path(json_path)
        self.orchestrator = orchestrator
        self.emotional_intelligence = emotional_intelligence

        # Configuración por defecto
        self.umbral_confianza = 0.3
        self.usar_multi_agente = True
        self.usar_emociones = True
        self.recordar_nombre_usuario = True
        self.personalizar_respuestas = True

        # Estado del chat
        self.conversation_history = []
        self.user_name = None
        self.user_interests = defaultdict(int)
        self.last_interaction_time = None
        self.conversation_context = {
            "topic": "general",
            "mood": "neutral",
            "turn_count": 0
        }

        # Logger
        self.logger = logging.getLogger("ChatSystem")
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
            self.logger.setLevel(logging.INFO)

        # Cargar datos del JSON
        self.data = self._cargar_datos()
        self._cargar_configuracion()

        self.logger.info(f"✅ ChatSystem inicializado con {len(self.data.get('entrenamiento', []))} intenciones")
        if orchestrator:
            self.logger.info(f"   - Orquestador con {len(orchestrator.agents)} agentes")
        if emotional_intelligence:
            self.logger.info("   - Inteligencia emocional activa")

    def _cargar_datos(self):
        """
        Cargar datos desde el archivo JSON con la estructura completa
        """
        try:
            # Verificar si el archivo existe
            if not self.json_path.exists():
                self.logger.warning(f"⚠️ Archivo no encontrado: {self.json_path}")
                self.logger.info("🔄 Usando respuestas por defecto...")
                return self._crear_datos_default()

            # Leer el archivo
            with open(self.json_path, 'r', encoding='utf-8') as f:
                data = json.load(f)

            # Validar estructura básica
            if "entrenamiento" not in data:
                self.logger.warning("⚠️ El JSON no tiene la clave 'entrenamiento'")
                data["entrenamiento"] = []

            if "metadata" not in data:
                data["metadata"] = {
                    "version": "3.0",
                    "fecha_actualizacion": datetime.now().strftime("%Y-%m-%d")
                }

            self.logger.info(f"✅ JSON cargado: {len(data.get('entrenamiento', []))} intenciones")
            self.logger.info(f"   - Versión: {data.get('metadata', {}).get('version', 'desconocida')}")
            
            # Mostrar estadísticas si existen
            if "metadata" in data and "contadores" in data["metadata"]:
                contadores = data["metadata"]["contadores"]
                self.logger.info(f"   - Respuestas: {contadores.get('total_respuestas', 0)}")
                self.logger.info(f"   - Patrones: {contadores.get('patrones_totales', 0)}")

            return data

        except json.JSONDecodeError as e:
            self.logger.error(f"❌ Error de JSON: {e}")
            return self._crear_datos_default()
        except Exception as e:
            self.logger.error(f"❌ Error cargando datos: {e}")
            traceback.print_exc()
            return self._crear_datos_default()

    def _cargar_configuracion(self):
        """
        Cargar configuración desde el JSON
        """
        try:
            config = self.data.get("configuracion", {})
            
            # Configuración de lenguaje natural
            lenguaje = config.get("mini_lenguaje_natural_humano", {})
            self.normalizacion = lenguaje.get("normalizacion_emocional", {})
            self.variaciones = lenguaje.get("variaciones_naturales", {})
            self.detectores_emocionales = lenguaje.get("detectores_emocionales", {})

            # Configuración PI Humana
            pi_humana = config.get("configuracion_pi_humana", {})
            self.umbral_confianza = pi_humana.get("umbral_confianza", 0.3)
            self.usar_memoria_afectiva = pi_humana.get("usar_memoria_afectiva", True)
            self.recordar_nombre_usuario = pi_humana.get("recordar_nombre_usuario", True)
            self.personalizar_respuestas = pi_humana.get("personalizar_respuestas", True)
            self.usar_multi_agente = pi_humana.get("usar_multi_agente", True)
            self.usar_emociones = pi_humana.get("usar_emociones", True)

            self.logger.info("✅ Configuración cargada correctamente")

        except Exception as e:
            self.logger.error(f"⚠️ Error cargando configuración: {e}")

    def _crear_datos_default(self):
        """
        Crear datos por defecto si no hay JSON
        """
        default_data = {
            "metadata": {
                "version": "3.0",
                "descripcion": "Chat mejorado para Ania con soporte multi-agente",
                "creado_por": "Sistema",
                "fecha_actualizacion": datetime.now().strftime("%Y-%m-%d"),
                "contadores": {
                    "total_respuestas": 15,
                    "patrones_totales": 30,
                    "intentos_totales": 10
                }
            },
            "configuracion": {
                "mini_lenguaje_natural_humano": {
                    "normalizacion_emocional": {},
                    "variaciones_naturales": {},
                    "detectores_emocionales": {}
                },
                "configuracion_pi_humana": {
                    "umbral_confianza": 0.3,
                    "usar_memoria_afectiva": True,
                    "recordar_nombre_usuario": True,
                    "personalizar_respuestas": True,
                    "usar_multi_agente": True,
                    "usar_emociones": True
                },
                "legado_alice": {
                    "activo": False,
                    "peso": 0.0
                }
            },
            "entrenamiento": []
        }
        return default_data

    # ==================== MÉTODO PRINCIPAL ====================
    def buscar_respuesta(self, mensaje, context_adicional=None):
        """
        Buscar respuesta usando el orquestador de agentes
        """
        # Validar mensaje
        if not mensaje or not mensaje.strip():
            return "¿Me dijiste algo? No escuché bien..."

        if mensaje.startswith('/'):
            from bases.agent_charlie.command_executor import CommandExecutor
            executor = CommandExecutor()
            command_text = mensaje[1:].strip()
            result = executor.execute(command_text)
            return result

        # Verificar si es un comando de Charlie
        if mensaje.lower().startswith(('charlie ', 'charlie')):
            return self._handle_charlie_command(mensaje)

        self.logger.info(f"💬 Procesando: '{mensaje[:50]}...'")
    
        # ===== USAR ORQUESTADOR SI ESTÁ DISPONIBLE =====
        if hasattr(self, 'agent_orchestrator') and self.agent_orchestrator:
            try:
                # Preparar contexto
                context = {
                    "user_name": self.user_name,
                    "topic": self.conversation_context.get("topic", "general"),
                    "turn_count": self.conversation_context["turn_count"],
                    "user_interests": dict(self.user_interests),
                    "mood": self.conversation_context.get("mood", "neutral")
                }
            
                # Decidir modo según el contexto
                if self.conversation_context["turn_count"] < 3:
                    mode = "fast"  # Modo rápido para inicio de conversación
                elif "colabora" in mensaje.lower() or "todos" in mensaje.lower():
                    mode = "collaborative"  # Modo colaborativo si se pide explícitamente
                else:
                    mode = "intelligent"  # Modo inteligente por defecto
            
                # Procesar con orquestador
                result = self.agent_orchestrator.process_request(
                    message=mensaje,
                    context=context,
                    mode=mode
                )
            
                if result and "response" in result:
                    response = result["response"]
                    agent_used = result.get("primary_agent", result.get("agents_involved", ["unknown"]))
                
                self.logger.info(f"✅ Respuesta usando: {agent_used}")
                
                # Registrar en historial
                self._add_to_history(mensaje, response, "orchestrator", agent_used)
                
                return response
                
            except Exception as e:
                self.logger.error(f"Error en orquestador: {e}")
                traceback.print_exc()
                self.logger.info("↩️ Fallback al sistema tradicional")
    
        # ===== FALLBACK AL SISTEMA TRADICIONAL =====
        return self._buscar_respuesta_tradicional(mensaje)

    def _buscar_respuesta_tradicional(self, mensaje_normalizado):
        """
        Buscar respuesta en el sistema tradicional de intenciones
        """
        mejor_puntaje = 0
        mejor_respuesta = None
        mejor_tag = None

        # Recorrer todas las intenciones
        for intent in self.data.get("entrenamiento", []):
            tag = intent.get("tag", "")
            patterns = intent.get("patterns", [])
            responses = intent.get("responses", [])

            if not patterns or not responses:
                continue

            # Calcular puntaje de coincidencia
            puntaje = self._calcular_puntaje(patterns, mensaje_normalizado, tag)

            if puntaje > mejor_puntaje and puntaje >= self.umbral_confianza * 10:
                mejor_puntaje = puntaje
                mejor_respuesta = random.choice(responses)
                mejor_tag = tag

        # Si encontramos respuesta
        if mejor_respuesta:
            self.logger.info(f"✅ Coincidencia: {mejor_tag} (puntaje: {mejor_puntaje})")

            # Personalizar respuesta
            respuesta_final = self._personalizar_respuesta(mejor_respuesta)

            # Registrar en historial
            self._add_to_history(mensaje_normalizado, respuesta_final, "traditional", [mejor_tag])

            return respuesta_final

        # Respuestas por defecto
        return self._respuesta_por_defecto()

    def _calcular_puntaje(self, patterns, mensaje, tag):
        """
        Calcular puntaje de coincidencia entre patrones y mensaje
        """
        puntaje = 0

        for pattern in patterns:
            pattern_lower = pattern.lower()

            # Coincidencia exacta
            if pattern_lower == mensaje:
                puntaje += 10
            # Coincidencia como palabra completa
            elif f" {pattern_lower} " in f" {mensaje} ":
                puntaje += 5
            # Coincidencia parcial
            elif pattern_lower in mensaje:
                puntaje += 2
            # Coincidencia al inicio
            elif mensaje.startswith(pattern_lower):
                puntaje += 3

        # Considerar variaciones naturales
        for categoria, variaciones in self.variaciones.items():
            for variacion in variaciones:
                if variacion in mensaje:
                    if categoria == "hola" and tag in ["saludo", "presentacion"]:
                        puntaje += 3
                    elif categoria == "gracias" and tag == "gracias":
                        puntaje += 3
                    elif categoria in ["bien", "mal"] and tag == "estado":
                        puntaje += 3

        return puntaje

    def _personalizar_respuesta(self, respuesta):
        """
        Personalizar respuesta con nombre del usuario y datos dinámicos
        """
        # Reemplazar [nombre] con el nombre del usuario
        if self.user_name and "[nombre]" in respuesta:
            respuesta = respuesta.replace("[nombre]", self.user_name)

        # Reemplazar marcadores de tiempo
        ahora = datetime.now()
        if "{hora}" in respuesta:
            respuesta = respuesta.replace("{hora}", ahora.strftime("%H:%M"))
        if "{fecha}" in respuesta:
            respuesta = respuesta.replace("{fecha}", ahora.strftime("%d/%m/%Y"))
        if "{fecha_larga}" in respuesta:
            respuesta = respuesta.replace("{fecha_larga}", ahora.strftime("%A %d de %B del %Y"))

        return respuesta

    def _respuesta_por_defecto(self):
        """
        Respuestas cuando no hay coincidencia
        """
        respuestas = [
            "¡Interesante! ¿Puedes contarme más? *toma café pensativamente*",
            "No estoy segura de entender completamente, ¿podrías explicarlo de otra forma?",
            "Eso suena interesante. ¿Qué más quieres compartir?",
            "*asiente* Te escucho, continúa...",
            "Vaya, eso es nuevo para mí. ¡Pero estoy aprendiendo!",
            "¡Interesante perspectiva! Como cuando descubres un nuevo sistema de magia en un isekai.",
            "Cada conversación es única. ¿Qué más tienes en mente?",
            "Dime más, me encanta aprender de ti."
        ]
        return random.choice(respuestas)

    # ==================== MÉTODOS AUXILIARES ====================

    def _normalizar_texto(self, texto):
        """Normalizar texto"""
        if not texto:
            return ""
        texto = texto.lower().strip()
        texto = re.sub(r'[^\w\sáéíóúüñ]', ' ', texto)
        texto = re.sub(r'\s+', ' ', texto).strip()
        return texto

    def _detectar_tema(self, texto):
        """Detectar tema del mensaje"""
        texto_lower = texto.lower()
        temas = {
            "cafe": ["café", "cafe", "espresso", "barista", "taza", "granos"],
            "anime": ["anime", "manga", "isekai", "personaje", "temporada"],
            "zombie": ["zombie", "apocalipsis", "supervivencia", "walking dead"],
            "saludo": ["hola", "buenas", "hey", "hi"],
            "despedida": ["adios", "chao", "bye", "nos vemos"],
            "ayuda": ["ayuda", "ayúdame", "funciones"],
            "emocion": ["triste", "feliz", "siento", "ánimo"]
        }
        for tema, keywords in temas.items():
            for keyword in keywords:
                if keyword in texto_lower:
                    return tema
        return "general"

    def _extraer_nombre(self, texto):
        """Extraer nombre del usuario"""
        if not self.recordar_nombre_usuario:
            return

        patrones = [
            r"me llamo (\w+)",
            r"soy (\w+)",
            r"mi nombre es (\w+)",
            r"puedes llamarme (\w+)",
            r"llámame (\w+)"
        ]
        for patron in patrones:
            match = re.search(patron, texto)
            if match:
                nombre = match.group(1).capitalize()
                if len(nombre) > 2:
                    self.user_name = nombre
                    self.logger.info(f"👤 Nombre detectado: {nombre}")
                    break

    def _add_to_history(self, user_msg, bot_response, response_type, agents):
        """Agregar interacción al historial"""
        self.conversation_history.append({
            "timestamp": datetime.now().isoformat(),
            "user": user_msg,
            "bot": bot_response,
            "type": response_type,
            "agents": agents,
            "topic": self.conversation_context["topic"]
        })
        if len(self.conversation_history) > 100:
            self.conversation_history = self.conversation_history[-100:]

    # ==================== MÉTODOS PÚBLICOS ====================

    def get_recent_history(self, count=5):
        """Obtener historial reciente"""
        return self.conversation_history[-count:]

    def get_conversation_summary(self):
        """Obtener resumen de la conversación"""
        total = len(self.conversation_history)
        tipos = defaultdict(int)
        for msg in self.conversation_history:
            tipos[msg.get("type", "unknown")] += 1
        return {
            "total_mensajes": total,
            "tipos_respuesta": dict(tipos),
            "nombre_usuario": self.user_name
        }

    def get_statistics(self):
        """Obtener estadísticas"""
        return {
            "total_intenciones": len(self.data.get("entrenamiento", [])),
            "total_conversaciones": len(self.conversation_history),
            "nombre_usuario": self.user_name,
            "usar_multi_agente": self.usar_multi_agente,
            "orquestador_activo": self.orchestrator is not None
        }

    def _handle_charlie_command(self, mensaje):
        """Manejar comandos de Charlie desde el chat"""
        # Extraer el comando (remover "charlie" o "/charlie")
        command = mensaje.replace("charlie", "").replace("/charlie", "").strip()
    
        if not command or command == "ayuda" or command == "help":
            return ("🤖 **Agente Charlie - Comandos disponibles**\n\n"
                    "• Escribe cualquier comando directamente después de 'charlie'\n"
                    "• Ejemplos:\n"
                    "  - 'charlie dime la hora'\n"
                    "  - 'charlie abrir navegador'\n"
                    "  - 'charlie escribir hola mundo'\n"
                    "  - 'charlie buscar en internet python'\n\n"
                    "💡 También puedes usar /charlie para abrir la ventana de texto")
    
        # Verificar si Charlie está disponible
        if hasattr(self, 'charlie_assistant') and self.charlie_assistant:
            try:
                response = self.charlie_assistant.executor.execute(command)
                return f"🤖 **Charlie dice:**\n\n{response}"
            except Exception as e:
                return f"❌ Error ejecutando comando: {e}"
        else:
            return "❌ El agente Charlie no está disponible en este momento."

    def _handle_charlie_command(self, mensaje):
        """Manejar comandos de Charlie desde el chat"""
        command = mensaje.replace("charlie", "").replace("/charlie", "").strip()
    
        # ✅ Nuevo comando para control de voz
        if command.startswith("voz"):
            subcmd = command.replace("voz", "").strip()
            if hasattr(self, 'charlie_assistant') and self.charlie_assistant:
                if subcmd == "on":
                    if self.charlie_assistant.voice_engine:
                        self.charlie_assistant.voice_engine.set_voice_enabled(True)
                        return "🔊 Voz de Charlie ACTIVADA"
                elif subcmd == "off":
                    if self.charlie_assistant.voice_engine:
                        self.charlie_assistant.voice_engine.set_voice_enabled(False)
                        return "🔇 Voz de Charlie DESACTIVADA"
                elif subcmd == "test":
                    if self.charlie_assistant.voice_engine:
                        self.charlie_assistant.speak("Hola, soy Charlie. Prueba de voz exitosa.")
                        return "🔊 Probando voz... ¿Puedes escucharme?"
            return "❌ No se puede controlar la voz"