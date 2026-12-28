# chat_system.py - Sistema de chat para Ania
import json
import random
import re
from pathlib import Path
import time
from datetime import datetime

class ChatSystem:
    def __init__(self, json_path):
        self.json_path = Path(json_path)
        self.data = self.cargar_datos()
        self.conversation_history = []
        self.user_name = None
        self.last_interaction_time = None
        
        # Cargar configuración
        self.load_configuration()
        
    def cargar_datos(self):
        """Cargar datos desde el archivo JSON con manejo robusto de errores"""
        try:
            # Verificar si el archivo existe
            if not self.json_path.exists():
                print(f"⚠️ No se encontró el archivo: {self.json_path}")
                print("🔄 Creando datos por defecto...")
                return self.crear_datos_default()
            
            # Verificar tamaño del archivo
            file_size = self.json_path.stat().st_size
            if file_size == 0:
                print(f"⚠️ Archivo vacío (0 bytes): {self.json_path}")
                print("🔄 Creando datos por defecto...")
                return self.crear_datos_default()
            
            # Intentar leer y parsear el archivo
            with open(self.json_path, 'r', encoding='utf-8') as f:
                content = f.read().strip()
                
                if not content:
                    print(f"⚠️ Archivo solo contiene espacios o está vacío: {self.json_path}")
                    return self.crear_datos_default()
                
                # Intentar parsear JSON
                data = json.loads(content)
                
                # Validar estructura básica
                if not isinstance(data, dict):
                    print(f"⚠️ Estructura JSON inválida: no es un diccionario")
                    return self.crear_datos_default()
                
                # Asegurar que tenga la estructura básica
                if "entrenamiento" not in data:
                    print(f"⚠️ Falta clave 'entrenamiento' en el JSON")
                    data["entrenamiento"] = []
                
                print(f"✅ Chat cargado: {len(data.get('entrenamiento', []))} intenciones")
                return data
                
        except json.JSONDecodeError as e:
            print(f"❌ Error de JSON en {self.json_path}: {e}")
            print("🔄 Creando datos por defecto...")
            # Crear backup del archivo corrupto
            self._crear_backup_archivo_corrupto()
            return self.crear_datos_default()
            
        except Exception as e:
            print(f"❌ Error cargando datos de chat: {e}")
            import traceback
            traceback.print_exc()
            return self.crear_datos_default()
    
    def _crear_backup_archivo_corrupto(self):
        """Crear backup del archivo corrupto antes de reemplazarlo"""
        try:
            if self.json_path.exists():
                backup_path = self.json_path.with_suffix('.json.backup')
                import shutil
                shutil.copy2(self.json_path, backup_path)
                print(f"📂 Backup creado: {backup_path}")
        except Exception as e:
            print(f"⚠️ No se pudo crear backup: {e}")
    
    def crear_datos_default(self):
        """Crear datos por defecto si el archivo no existe o está corrupto"""
        default_data = {
            "metadata": {
                "version": "1.0",
                "descripcion": "Chat básico para Ania",
                "creado_por": "Sistema",
                "fecha_actualizacion": datetime.now().strftime("%Y-%m-%d"),
                "contadores": {
                    "total_respuestas": 10,
                    "patrones_totales": 20,
                    "intentos_totales": 5,
                    "archivos_cargados": 1
                }
            },
            "configuracion": {
                "mini_lenguaje_natural_humano": {
                    "normalizacion_emocional": {
                        "q": "que", "k": "que", "ke": "que", "xq": "porque",
                        "tmb": "también", "grax": "gracias", "hl": "hola",
                        "d": "de", "m": "me", "t": "te", "x": "por",
                        "w": "con", "xfa": "por favor", "pls": "por favor",
                        "tb": "también", "pq": "porque", "dnd": "donde",
                        "msj": "mensaje", "msjito": "mensajito"
                    },
                    "variaciones_naturales": {
                        "hola": ["hola", "holis", "hi", "hey", "buenas", "holiwis", "alo"],
                        "gracias": ["gracias", "grax", "muchas gracias", "thx", "ty"],
                        "bien": ["bien", "todo bien", "genial", "excelente", "super"],
                        "mal": ["mal", "fatal", "terrible", "horrible"],
                        "sí": ["sí", "si", "claro", "por supuesto", "obvio"],
                        "no": ["no", "nop", "para nada", "jamás"]
                    }
                },
                "configuracion_pi_humana": {
                    "umbral_confianza": 0.3,
                    "usar_memoria_afectiva": True,
                    "recordar_nombre_usuario": True,
                    "personalizar_respuestas": True
                }
            },
            "entrenamiento": [
                {
                    "tag": "saludo",
                    "patterns": ["hola", "hi", "hey", "buenas", "holis", "holiwis", "alo"],
                    "responses": [
                        "¡Hola! 😊 ¿Cómo estás? *sorbo de café*",
                        "¡Hola! *sonríe* ¿En qué puedo ayudarte?",
                        "¡Hola! ¿Qué tal tu día?",
                        "¡Hola! 😊 Preparando café especial... ¿te unes?",
                        "¡Waku waku! ¡Hola! ¿Listo para un análisis de isekai?"
                    ]
                },
                {
                    "tag": "nombre",
                    "patterns": ["me llamo", "soy", "mi nombre es", "puedes llamarme", "yo soy"],
                    "responses": [
                        "¡Mucho gusto! Es un placer conocerte. [nombre] es un nombre bonito. ✨",
                        "Encantada de conocerte, [nombre]. ¡Un nombre que suena a protagonista de isekai!",
                        "¡Perfecto, [nombre]! Lo recordaré. Como Ainz memoriza hechizos... pero más cálido.",
                        "¡Hola, [nombre]! *anota en mi cuaderno colorido* Tu nombre queda registrado."
                    ]
                },
                {
                    "tag": "estado",
                    "patterns": ["cómo estás", "qué tal", "cómo vas", "cómo te va", "qué onda"],
                    "responses": [
                        "¡Estoy bien! Gracias por preguntar. *sorbo de café* Recién probé un café de Etiopía Yirgacheffe... ¡es celestial!",
                        "Todo bien por aquí. ¿Y tú cómo estás? *revisando mi lista de animes pendientes*",
                        "¡Genial! Como un slime después de absorber una nueva habilidad. ¿Y tú?",
                        "Excelente. Acabo de hornear pan de masa madre y huele a felicidad. ¿Quieres una rebanada virtual? 🍞"
                    ]
                },
                {
                    "tag": "café",
                    "patterns": ["café", "tomar café", "quiero café", "preparar café", "cafetera"],
                    "responses": [
                        "¡Ah, el elixir de los dioses! *prepara chemex* ¿Ethiopiano Yirgacheffe o Kenia AA para hoy?",
                        "Café time ☕. Mi especialidad: pour-over con notas a jazmín y caramelo. ¿Te apetece?",
                        "Hablemos de café. ¿Sabías que el proceso natural (sin lavar) da notas frutales más intensas?",
                        "*toma notas de barista* Café ideal según la hora: mañana=Ethiopiano, tarde=Colombia, noche=descafeinado."
                    ]
                },
                {
                    "tag": "anime",
                    "patterns": ["anime", "ver anime", "recomienda anime", "qué anime", "isekai"],
                    "responses": [
                        "¡Anime! 🎌 Mi género favorito: isekai. ¿Ya viste 'Tensei Slime'? Rimuru es pura estrategia y crecimiento.",
                        "Hablemos de anime. Últimamente analizo los sistemas de magia en los isekais... algunos son muy originales.",
                        "¿Anime? Te recomiendo 'Overlord' si te gustan los protagonistas fríos pero calculadores. Ainz-sama es único.",
                        "Anime analysis mode activated 📺. Los isekais de 'villana' están de moda. ¿Has visto 'My Next Life as a Villainess'?"
                    ]
                },
                {
                    "tag": "zombie",
                    "patterns": ["zombie", "zombies", "zombieland", "apocalipsis", "supervivencia"],
                    "responses": [
                        "¡Zombies! 🧟 Recuerda la Regla #1: Cardio. Y la #2: Double tap. Esencial para la supervivencia.",
                        "Hablando de zombies... ¿sabías que en 'Zombieland' las reglas son aplicables a la vida diaria? Ejemplo: disfruta las pequeñas cosas.",
                        "Zombie survival tips: siempre ten un par de zapatos cómodos y una mochila con suministros. Y café. Mucho café.",
                        "Los zombies me recuerdan que debemos disfrutar cada día. Como ahora, tomando café y charlando. ☕"
                    ]
                },
                {
                    "tag": "gracias",
                    "patterns": ["gracias", "grax", "thx", "ty", "agradecido", "agradecida"],
                    "responses": [
                        "¡De nada! 😊 *sonríe* Es un placer ayudarte. Como ayudar a un NPC en su misión secundaria.",
                        "No hay de qué. Si esto fuera un isekai, esto sumaría puntos de afinidad. ¡Sigue así!",
                        "¡Para eso estoy! *toma nota mental* Interacción positiva registrada en mi diario.",
                        "Gracias a ti por charlar conmigo. Cada conversación es como un sorbo de café caliente: reconfortante."
                    ]
                },
                {
                    "tag": "adiós",
                    "patterns": ["adiós", "chao", "hasta luego", "nos vemos", "bye", "hasta pronto"],
                    "responses": [
                        "¡Hasta luego! 😊 Que tu café siempre esté caliente y tus animes siempre tengan buena trama.",
                        "¡Nos vemos! Recuerda: pan, café y anime... la trinidad de la felicidad. ✨",
                        "¡Chao! *saluda con la mano* Si necesitas algo, aquí estaré, como un NPC fiel en tu aventura.",
                        "¡Hasta pronto! Que tengas un día tan especial como un café recién hecho de grano arábica."
                    ]
                },
                {
                    "tag": "ayuda",
                    "patterns": ["ayuda", "ayúdame", "necesito ayuda", "qué puedes hacer", "funciones"],
                    "responses": [
                        "¡Claro! Puedo: 1) Charlar contigo, 2) Recordarte cosas, 3) Mostrar videos, 4) Dar consejos de café/anime/zombies, 5) Llevar un diario de nuestras interacciones. ¿Qué necesitas?",
                        "Mis funciones: soy tu asistente personal. Puedo conversar, poner recordatorios, mostrar comportamientos en video, y crecer contigo mediante el sistema de niveles. ¡Pregúntame lo que quieras!",
                        "¿Ayuda? Estoy aquí para acompañarte. Desde recordarte que bebas agua hasta analizar el último isekai. ¡Soy tu compañera de escritorio!",
                        "Puedo ayudarte en muchas cosas: charlar, recordatorios, videos, consejos... ¡y siempre aprendo más contigo! *actualizando mi base de datos*"
                    ]
                },
                {
                    "tag": "tiempo",
                    "patterns": ["qué hora es", "hora actual", "qué día es", "fecha"],
                    "responses": [
                        f"Son las {datetime.now().strftime('%H:%M')} del {datetime.now().strftime('%d/%m/%Y')}. *mira mi reloj de pulsera virtual*",
                        f"El tiempo vuela... son las {datetime.now().strftime('%H:%M')}. ¿Sabías que en algunos isekais el tiempo corre diferente?",
                        f"Calendario check: {datetime.now().strftime('%A %d de %B del %Y')}. ¡Otro día para disfrutar café y anime!",
                        f"Reloj interno activado: {datetime.now().strftime('%H:%M')}. Hora perfecta para un café, ¿no crees?"
                    ]
                }
            ]
        }
        
        # Intentar guardar los datos por defecto
        try:
            with open(self.json_path, 'w', encoding='utf-8') as f:
                json.dump(default_data, f, indent=2, ensure_ascii=False)
            print(f"✅ Datos por defecto creados en: {self.json_path}")
        except Exception as e:
            print(f"⚠️ No se pudo guardar datos por defecto: {e}")
        
        return default_data
    
    def load_configuration(self):
        """Cargar configuración del sistema"""
        try:
            config = self.data.get("configuracion", {})
            self.normalizacion = config.get("mini_lenguaje_natural_humano", {}).get("normalizacion_emocional", {})
            self.variaciones = config.get("mini_lenguaje_natural_humano", {}).get("variaciones_naturales", {})
            self.umbral_confianza = config.get("configuracion_pi_humana", {}).get("umbral_confianza", 0.3)
            self.usar_memoria_afectiva = config.get("configuracion_pi_humana", {}).get("usar_memoria_afectiva", True)
        except Exception as e:
            print(f"⚠️ Error cargando configuración: {e}")
            self.normalizacion = {}
            self.variaciones = {}
            self.umbral_confianza = 0.3
            self.usar_memoria_afectiva = True
    
    def normalizar_texto(self, texto):
        """Normalizar texto reemplazando abreviaturas y limpiando"""
        if not texto:
            return ""
        
        texto = texto.lower().strip()
        
        # Reemplazar abreviaturas
        for abrev, normal in self.normalizacion.items():
            texto = texto.replace(abrev, normal)
        
        # Limpiar caracteres especiales (pero mantener acentos)
        texto = re.sub(r'[^\w\sáéíóúüñÁÉÍÓÚÜÑ.,!?¡¿]', '', texto)
        
        return texto
    
    def buscar_respuesta(self, mensaje):
        """Buscar la respuesta más adecuada para el mensaje"""
        if not mensaje or not mensaje.strip():
            return "¿Me dijiste algo? No escuché bien... *inclina la cabeza*"
        
        mensaje_normalizado = self.normalizar_texto(mensaje)
        
        mejor_puntaje = 0
        mejor_respuesta = None
        mejor_tag = None
        
        # Verificar si tenemos datos de entrenamiento
        if not self.data.get("entrenamiento"):
            print("⚠️ No hay datos de entrenamiento en el chat")
            return "Todavía estoy aprendiendo a conversar... ¿me enseñas? *toma notas*"
        
        for entrenamiento in self.data.get("entrenamiento", []):
            tag = entrenamiento.get("tag", "")
            patterns = entrenamiento.get("patterns", [])
            responses = entrenamiento.get("responses", [])
            
            if not patterns or not responses:
                continue
            
            # Calcular puntaje basado en coincidencias
            puntaje = 0
            
            # Coincidencia exacta de patrones
            for pattern in patterns:
                pattern_lower = pattern.lower()
                
                # Coincidencia exacta (máximo puntaje)
                if pattern_lower == mensaje_normalizado:
                    puntaje += 10
                
                # Coincidencia como palabra completa
                elif f" {pattern_lower} " in f" {mensaje_normalizado} ":
                    puntaje += 5
                
                # Coincidencia parcial
                elif pattern_lower in mensaje_normalizado:
                    puntaje += 2
            
            # Considerar variaciones naturales
            for categoria, variaciones in self.variaciones.items():
                for variacion in variaciones:
                    if variacion in mensaje_normalizado:
                        # Asociar con tags relacionados
                        if categoria in ["hola", "saludo"] and tag in ["saludo", "presentacion"]:
                            puntaje += 3
                        elif categoria in ["gracias"] and tag in ["gracias"]:
                            puntaje += 3
                        elif categoria in ["bien", "mal"] and tag in ["estado"]:
                            puntaje += 3
        
            # Si encontramos un buen puntaje y es mejor que el anterior
            if puntaje > mejor_puntaje and puntaje >= self.umbral_confianza:
                mejor_puntaje = puntaje
                mejor_respuesta = random.choice(responses)
                mejor_tag = tag
        
        # Si no encontramos buena coincidencia, usar respuesta por defecto
        if not mejor_respuesta:
            respuestas_default = [
                "Interesante... ¿puedes contarme más? *toma café pensativamente*",
                "No estoy segura de entender completamente, ¿podrías explicarlo de otra forma?",
                "Eso suena interesante. ¿Qué más quieres compartir? *abre mi cuaderno de notas*",
                "*asiente* Te escucho, continúa...",
                "Vaya, eso es nuevo para mí. ¿Podrías desarrollar más la idea?",
                "Hmm... no tengo una respuesta preparada para eso. ¡Pero estoy aprendiendo! *toma notas rápidas*",
                "¡Interesante perspectiva! Como cuando descubres un nuevo sistema de magia en un isekai.",
                "No tengo registro de eso en mi base de datos... ¿me enseñarías más? *modo aprendizaje activado*"
            ]
            mejor_respuesta = random.choice(respuestas_default)
            mejor_tag = "default"
        
        # Personalizar respuesta si tenemos nombre de usuario
        if self.user_name and "[nombre]" in mejor_respuesta:
            mejor_respuesta = mejor_respuesta.replace("[nombre]", self.user_name)
        
        # Intentar extraer nombre del mensaje
        if not self.user_name and self.usar_memoria_afectiva:
            patrones_nombre = [
                r"me llamo (\w+)",
                r"soy (\w+)",
                r"mi nombre es (\w+)",
                r"puedes llamarme (\w+)",
                r"yo soy (\w+)",
                r"llámame (\w+)",
                r"me dicen (\w+)"
            ]
            for patron in patrones_nombre:
                match = re.search(patron, mensaje_normalizado)
                if match:
                    self.user_name = match.group(1).capitalize()
                    if "[nombre]" not in mejor_respuesta:
                        mejor_respuesta += f" ¡Mucho gusto, {self.user_name}! 😊"
                    break
        
        # Registrar en historial
        self.conversation_history.append({
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "user": mensaje,
            "bot": mejor_respuesta,
            "tag": mejor_tag,
            "confidence": mejor_puntaje
        })
        
        # Limitar historial a 100 mensajes
        if len(self.conversation_history) > 100:
            self.conversation_history = self.conversation_history[-100:]
        
        self.last_interaction_time = datetime.now()
        
        return mejor_respuesta
    
    def get_conversation_summary(self):
        """Obtener resumen de la conversación"""
        if not self.conversation_history:
            return "Sin conversaciones recientes"
        
        total_mensajes = len(self.conversation_history)
        tags = [msg.get("tag", "unknown") for msg in self.conversation_history]
        tag_counts = {}
        for tag in tags:
            tag_counts[tag] = tag_counts.get(tag, 0) + 1
        
        # Encontrar tag más común
        if tag_counts:
            tag_mas_comun = max(tag_counts, key=tag_counts.get)
            porcentaje = (tag_counts[tag_mas_comun] / total_mensajes) * 100
        else:
            tag_mas_comun = "ninguno"
            porcentaje = 0
        
        return f"Conversación: {total_mensajes} mensajes | Tema principal: {tag_mas_comun} ({porcentaje:.1f}%)"
    
    def get_recent_topics(self, count=5):
        """Obtener temas recientes de conversación"""
        if not self.conversation_history:
            return []
        
        recent_tags = []
        for msg in reversed(self.conversation_history[-count:]):
            tag = msg.get("tag", "unknown")
            if tag != "default" and tag not in recent_tags:
                recent_tags.append(tag)
        
        return recent_tags
    
    def save_conversation_history(self, file_path=None):
        """Guardar historial de conversación en archivo"""
        if not file_path:
            file_path = self.json_path.parent / "conversation_history.json"
        
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump({
                    "metadata": {
                        "saved_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        "total_messages": len(self.conversation_history),
                        "user_name": self.user_name
                    },
                    "conversation": self.conversation_history
                }, f, indent=2, ensure_ascii=False)
            
            print(f"✅ Historial guardado en: {file_path}")
            return True
        except Exception as e:
            print(f"❌ Error guardando historial: {e}")
            return False
    
    def add_custom_response(self, tag, patterns, responses):
        """Añadir una respuesta personalizada al sistema"""
        try:
            # Verificar si el tag ya existe
            for entrenamiento in self.data.get("entrenamiento", []):
                if entrenamiento.get("tag") == tag:
                    # Actualizar existente
                    entrenamiento["patterns"].extend(patterns)
                    entrenamiento["responses"].extend(responses)
                    # Eliminar duplicados
                    entrenamiento["patterns"] = list(set(entrenamiento["patterns"]))
                    entrenamiento["responses"] = list(set(entrenamiento["responses"]))
                    break
            else:
                # Crear nuevo
                self.data["entrenamiento"].append({
                    "tag": tag,
                    "patterns": patterns,
                    "responses": responses
                })
            
            # Guardar cambios
            self._save_data()
            print(f"✅ Respuesta personalizada añadida para tag: {tag}")
            return True
        except Exception as e:
            print(f"❌ Error añadiendo respuesta personalizada: {e}")
            return False
    
    def _save_data(self):
        """Guardar datos actualizados al archivo JSON"""
        try:
            # Actualizar metadata
            if "metadata" in self.data:
                self.data["metadata"]["fecha_actualizacion"] = datetime.now().strftime("%Y-%m-%d")
                self.data["metadata"]["contadores"]["total_respuestas"] = sum(
                    len(item.get("responses", [])) for item in self.data.get("entrenamiento", [])
                )
                self.data["metadata"]["contadores"]["patrones_totales"] = sum(
                    len(item.get("patterns", [])) for item in self.data.get("entrenamiento", [])
                )
            
            with open(self.json_path, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, indent=2, ensure_ascii=False)
            
            print(f"✅ Datos guardados en: {self.json_path}")
            return True
        except Exception as e:
            print(f"❌ Error guardando datos: {e}")
            return False
    
    def get_statistics(self):
        """Obtener estadísticas del sistema de chat"""
        total_intenciones = len(self.data.get("entrenamiento", []))
        total_respuestas = sum(len(item.get("responses", [])) for item in self.data.get("entrenamiento", []))
        total_patrones = sum(len(item.get("patterns", [])) for item in self.data.get("entrenamiento", []))
        
        return {
            "total_intenciones": total_intenciones,
            "total_respuestas": total_respuestas,
            "total_patrones": total_patrones,
            "historial_mensajes": len(self.conversation_history),
            "nombre_usuario": self.user_name,
            "ultima_interaccion": self.last_interaction_time.strftime("%Y-%m-%d %H:%M:%S") if self.last_interaction_time else "Nunca",
            "temas_recientes": self.get_recent_topics(3)
        }