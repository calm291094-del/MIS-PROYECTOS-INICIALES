# ============================
# CLASE 7: MobileMemorySystem (SUPER OPTIMIZADA)
# ============================
import os
import json
import re
import datetime
import threading
import time
from collections import Counter
from typing import Dict, List

class MobileMemorySystem:
    """Sistema de memoria avanzado con persistencia, caché y aprendizaje"""

    def __init__(self, memory_file="ania_memory_advanced.json"):
        # Configuración de memoria
        self.memory_file = memory_file
        self.user_name = "Viajero"  # Nombre más personalizado
        self.user_data = {}  # Datos extendidos del usuario
        self.conversation_history = []
        self.user_preferences = {}  # Preferencias aprendidas
        self.conversation_topics = {}  # Temas frecuentes

        # Configuración optimizada
        self.max_history = 50  # Incrementado con compresión
        self.max_memory_size_mb = 2  # Límite de tamaño de archivo
        self.compression_enabled = True  # Compresión para móviles
        self.auto_save_interval = 5  # Guardar cada 5 mensajes

        # Estadísticas y métricas
        self.memory_stats = {
            'total_conversations': 0,
            'saved_memories': 0,
            'load_attempts': 0,
            'save_attempts': 0,
            'errors': 0,
            'last_save': None,
            'memory_size_bytes': 0
        }

        # Caché para acceso rápido
        self._name_cache = {}
        self._topic_cache = {}
        self._preference_cache = {}

        # Inicialización optimizada
        self._initialize_memory_system()

        print(f"✅ Memoria avanzada inicializada: {self.user_name}")

    def _initialize_memory_system(self):
        """Inicialización optimizada del sistema de memoria"""
        # 1. Cargar memoria existente en hilo separado
        threading.Thread(target=self._async_load_memory, daemon=True).start()

        # 2. Inicializar con datos básicos si no hay memoria
        self._initialize_default_data()

        # 3. Configurar guardado automático
        self._setup_auto_save()

    def _async_load_memory(self):
        """Carga asíncrona de memoria con manejo de errores"""
        try:
            if not os.path.exists(self.memory_file):
                print("📝 Creando nuevo archivo de memoria...")
                self._create_default_memory()
                return

            # Verificar tamaño del archivo
            file_size = os.path.getsize(self.memory_file)
            self.memory_stats['memory_size_bytes'] = file_size

            if file_size > self.max_memory_size_mb * 1024 * 1024:
                print(f"⚠️ Archivo de memoria grande ({file_size/1024/1024:.1f}MB), optimizando...")
                self._optimize_memory_file()

            # Cargar con reintentos
            for attempt in range(3):
                try:
                    with open(self.memory_file, 'r', encoding='utf-8') as f:
                        data = json.load(f)

                    # Cargar datos básicos
                    self.user_name = data.get('user_name', self.user_name)
                    self.conversation_history = data.get('history', [])[-self.max_history:]

                    # Cargar datos extendidos
                    self.user_data = data.get('user_data', {})
                    self.user_preferences = data.get('preferences', {})
                    self.conversation_topics = data.get('topics', {})

                    # Cargar estadísticas
                    self.memory_stats.update(data.get('stats', self.memory_stats))
                    self.memory_stats['load_attempts'] += 1
                    self.memory_stats['total_conversations'] = len(self.conversation_history)

                    # Inicializar cachés
                    self._initialize_caches()

                    print(f"📚 Memoria cargada: {self.user_name} ({len(self.conversation_history)} conversaciones)")
                    return

                except json.JSONDecodeError:
                    print(f"⚠️ Intento {attempt+1}: Error en JSON, intentando reparar...")
                    if attempt == 2:
                        self._repair_memory_file()
                except Exception as e:
                    print(f"⚠️ Error carga intento {attempt+1}: {e}")

            # Si fallan todos los intentos
            print("❌ No se pudo cargar memoria, usando valores por defecto")
            self._create_default_memory()

        except Exception as e:
            print(f"❌ Error crítico cargando memoria: {e}")
            self._create_default_memory()

    def _initialize_caches(self):
        """Inicializa cachés desde datos cargados"""
        self._preference_cache = self.user_preferences.copy()
        
        # Construir caché de temas
        for topic, count in self.conversation_topics.items():
            self._topic_cache[topic] = count

    def _initialize_default_data(self):
        """Inicializa datos por defecto"""
        self.user_data = {
            'first_seen': datetime.datetime.now().isoformat(),
            'interaction_count': 0,
            'preferred_topics': [],
            'mood_history': [],
            'last_interaction': None
        }

        self.user_preferences = {
            'language': 'es',
            'formality_level': 'informal',
            'response_length': 'medium',
            'emoji_usage': True,
            'anime_references': True,
            'coffee_references': True
        }

    def _setup_auto_save(self):
        """Configura guardado automático"""
        def auto_save_task():
            while True:
                time.sleep(300)  # 5 minutos
                if self.memory_stats['saved_memories'] % 10 == 0:
                    self.save_memory(force=True)

        threading.Thread(target=auto_save_task, daemon=True).start()

    def _create_default_memory(self):
        """Crea memoria por defecto"""
        default_data = {
            'user_name': self.user_name,
            'history': [],
            'user_data': self.user_data,
            'preferences': self.user_preferences,
            'topics': {},
            'stats': self.memory_stats,
            'created': datetime.datetime.now().isoformat(),
            'version': 'memory_v2'
        }

        try:
            with open(self.memory_file, 'w', encoding='utf-8') as f:
                json.dump(default_data, f, ensure_ascii=False, indent=2)
            print("📝 Memoria por defecto creada")
        except Exception as e:
            print(f"⚠️ Error creando memoria por defecto: {e}")

    def _optimize_memory_file(self):
        """Optimiza el archivo de memoria"""
        try:
            with open(self.memory_file, 'r', encoding='utf-8') as f:
                data = json.load(f)

            # 1. Limpiar historial antiguo
            if 'history' in data and len(data['history']) > self.max_history:
                data['history'] = data['history'][-self.max_history:]

            # 2. Comprimir si está habilitado
            if self.compression_enabled:
                data = self._compress_memory_data(data)

            # 3. Guardar optimizado
            with open(self.memory_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False)

            print("🔄 Memoria optimizada")

        except Exception as e:
            print(f"⚠️ Error optimizando memoria: {e}")

    def _compress_memory_data(self, data):
        """Comprime datos de memoria"""
        if 'history' in data:
            # Acortar mensajes muy largos
            for entry in data['history']:
                if 'user' in entry and len(entry['user']) > 200:
                    entry['user'] = entry['user'][:197] + "..."
                if 'bot' in entry and len(entry['bot']) > 200:
                    entry['bot'] = entry['bot'][:197] + "..."

        return data

    def _repair_memory_file(self):
        """Intenta reparar el archivo de memoria dañado"""
        print("🔧 Intentando reparar archivo de memoria...")

        try:
            # Leer como texto
            with open(self.memory_file, 'r', encoding='utf-8') as f:
                content = f.read()

            # Intentar extraer datos válidos
            repaired_data = self._extract_valid_json(content)

            if repaired_data:
                # Guardar reparado
                with open(self.memory_file, 'w', encoding='utf-8') as f:
                    json.dump(repaired_data, f, ensure_ascii=False, indent=2)
                print("✅ Memoria reparada")
            else:
                # Crear nueva
                self._create_default_memory()

        except Exception as e:
            print(f"❌ No se pudo reparar memoria: {e}")
            self._create_default_memory()

    def _extract_valid_json(self, content):
        """Extrae JSON válido de contenido dañado"""
        try:
            # Buscar estructura JSON
            start = content.find('{')
            end = content.rfind('}') + 1

            if start != -1 and end > start:
                json_str = content[start:end]
                return json.loads(json_str)
        except:
            pass

        return None

    def extract_name_from_text(self, text):
        """Extrae nombre de manera inteligente - VERSIÓN CORREGIDA"""
        if not text:
            return None
        
        # Guardar el texto original y crear versión en minúsculas
        original_text = text
        text_lower = text.lower()  # ¡ESTA ES LA LÍNEA QUE FALTABA!
        
        # ========== FILTROS DE EXCLUSIÓN ==========
        # Si el texto es muy corto
        if len(text_lower) < 5:
            return None

        # Excluir frases comunes que contienen "soy" pero no son nombres
        common_phrases = [
            'soy programador', 'soy desarrollador', 'soy estudiante',
            'soy de ', 'soy español', 'soy mexicano', 'soy argentino',
            'soy ingeniero', 'soy doctor', 'soy profesor', 'soy teacher',
            'soy nuevo', 'soy nueva', 'soy bueno', 'soy buena',
            'soy malo', 'soy mala', 'soy feliz', 'soy triste',
            'soy alto', 'soy baja', 'soy joven', 'soy viejo',
            'soy fan', 'soy admirador', 'soy seguidor', 'soy usuario',
            'soy humano', 'soy real', 'soy verdadero', 'soy falso',
            'soy así', 'soy como', 'soy el que', 'soy la que',
            'soy tu ', 'soy su ', 'soy mi ', 'soy nuestro',
            'soy mejor', 'soy peor', 'soy igual', 'soy diferente',
            'soy capaz', 'soy incapaz', 'soy libre', 'soy esclavo'
        ]

        for phrase in common_phrases:
            if phrase in text_lower:
                return None

        # ========== PATRONES MEJORADOS CON CONTEXTO ==========
        patterns_with_context = [
            # Patrón 1: "me llamo [Nombre]" (muy específico para nombres)
            (r"me\s+llamo\s+([A-ZÁÉÍÓÚÑ][a-záéíóúñ]+(?:\s+[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+)*)", 0.9),

            # Patrón 2: "mi nombre es [Nombre]" (muy específico)
            (r"mi\s+nombre\s+es\s+([A-ZÁÉÍÓÚÑ][a-záéíóúñ]+(?:\s+[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+)*)", 0.9),

            # Patrón 3: "puedes llamarme [Nombre]" (específico)
            (r"puedes\s+llamarme\s+([A-ZÁÉÍÓÚÑ][a-záéíóúñ]+(?:\s+[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+)*)", 0.85),

            # Patrón 4: "me dicen [Apodo]" (apodos)
            (r"me\s+dicen\s+([A-ZÁÉÍÓÚÑ][a-záéíóúñ]+)", 0.8),

            # Patrón 5: "soy [Nombre]" SOLO si hay contexto de presentación
            (r"^soy\s+([A-ZÁÉÍÓÚÑ][a-záéíóúñ]+(?:\s+[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+)*)$", 0.7),

            # Patrón 6: "yo soy [Nombre]" (un poco más específico)
            (r"^yo\s+soy\s+([A-ZÁÉÍÓÚÑ][a-záéíóúñ]+(?:\s+[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+)*)$", 0.75),

            # Patrón 7: "para ti soy [Nombre]" (muy específico)
            (r"para\s+ti\s+soy\s+([A-ZÁÉÍÓÚÑ][a-záéíóúñ]+)", 0.85),

            # Patrón 8: "puedes decirme [Nombre]"
            (r"puedes\s+decirme\s+([A-ZÁÉÍÓÚÑ][a-záéíóúñ]+)", 0.8),

            # Patrón 9: "me conocen como [Nombre]"
            (r"me\s+conocen\s+como\s+([A-ZÁÉÍÓÚÑ][a-záéíóúñ]+)", 0.8),

            # Patrón 10: "aquí [Nombre]" en contexto de chat
            (r"^aqu[ií]\s+([A-ZÁÉÍÓÚÑ][a-záéíóúñ]+)$", 0.6),

            # Patrón 11: "Nombre:" al inicio (formato común)
            (r"^([A-ZÁÉÍÓÚÑ][a-záéíóúñ]+(?:\s+[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+)*)\s*:\s*", 0.65),

            # Patrón 12: "[Nombre], mucho gusto" o similar
            (r"^([A-ZÁÉÍÓÚÑ][a-záéíóúñ]+)\s*,\s*(?:mucho\s+gusto|encantado|hola)", 0.7),
        ]

        # ========== ANÁLISIS DE CONTEXTO ==========
        context_score = self._analyze_name_context(text_lower)

        # ========== BUSCAR PATRONES ==========
        best_match = None
        best_score = 0

        for pattern, base_score in patterns_with_context:
            match = re.search(pattern, original_text, re.IGNORECASE)
            if match:
                potential_name = match.group(1).title()

                # Calcular puntuación combinada
                name_score = base_score * context_score

                # Ajustar por longitud y características del nombre
                name_score *= self._calculate_name_quality(potential_name)

                # Si es el mejor hasta ahora, guardarlo
                if name_score > best_score:
                    best_score = name_score
                    best_match = potential_name

        # ========== VALIDACIÓN FINAL ==========
        if best_match and best_score >= 0.5:  # Umbral mínimo de confianza
            # Verificar que no sea una palabra común
            if self._is_valid_name(best_match):
                # Limpiar y formatear el nombre
                cleaned_name = self._clean_extracted_name(best_match)

                # Actualizar estadísticas
                self._record_name_extraction(cleaned_name, original_text, best_score)

                return cleaned_name

        return None
    
    def _analyze_name_context(self, text_lower):
        """Analiza el contexto para determinar si es probable que haya un nombre"""
        context_score = 1.0

        # INDICADORES POSITIVOS (aumentan probabilidad)
        positive_indicators = [
            'llamo', 'nombre', 'llamarme', 'decirme', 'conocen',
            'presento', 'presentar', 'saludo', 'hola', 'mucho gusto',
            'encantado', 'encantada', 'placer', 'dime tu nombre',
            'como te llamas', 'cual es tu nombre', 'yo me llamo',
            'mi nombre', 'para ti', 'soy nuevo', 'soy nueva aquí'
        ]

        for indicator in positive_indicators:
            if indicator in text_lower:
                context_score *= 1.2  # Aumentar confianza

        # INDICADORES NEGATIVOS (disminuyen probabilidad)
        negative_indicators = [
            'soy de ', 'soy el ', 'soy la ', 'soy un ', 'soy una ',
            'soy muy ', 'soy más ', 'soy menos ', 'soy tan ',
            'soy así', 'soy como', 'soy porque', 'soy para',
            'soy que ', 'soy en ', 'soy con ', 'soy sin ',
            'soy programador', 'soy estudiante', 'soy profesor',
            'soy doctor', 'soy ingeniero', 'soy abogado',
            'soy feliz', 'soy triste', 'soy contento', 'soy enojado',
            'soy bueno', 'soy malo', 'soy mejor', 'soy peor',
            'soy capaz', 'soy incapaz', 'soy libre', 'soy ocupado'
        ]

        for indicator in negative_indicators:
            if indicator in text_lower:
                context_score *= 0.6  # Reducir confianza

        # ANÁLISIS DE ESTRUCTURA
        words = text_lower.split()

        # Si la frase es muy corta, menos confianza
        if len(words) < 3:
            context_score *= 0.8

        # Si contiene signos de pregunta, menos confianza
        if '?' in text_lower:
            context_score *= 0.7

        return min(max(context_score, 0.1), 2.0)  # Limitar entre 0.1 y 2.0

    def _calculate_name_quality(self, name):
        """Calcula la calidad de un nombre potencial"""
        quality_score = 1.0

        # Verificar longitud
        if len(name) < 2:
            return 0.1  # Demasiado corto

        if len(name) > 30:
            return 0.5  # Demasiado largo

        # Verificar si parece un nombre (empieza con mayúscula, resto minúscula)
        if name[0].isupper() and name[1:].islower():
            quality_score *= 1.2

        # Verificar nombres compuestos (ej: "María José")
        if ' ' in name:
            parts = name.split()
            # Todos los partes deben empezar con mayúscula
            if all(part[0].isupper() for part in parts):
                quality_score *= 1.3

        # Excluir palabras comunes que no son nombres
        common_non_names = [
            'Hola', 'Adios', 'Gracias', 'Por', 'Favor', 'Como', 'Estas',
            'Que', 'Tal', 'Buenos', 'Dias', 'Tardes', 'Noches', 'Si',
            'No', 'Ok', 'Vale', 'Bien', 'Mal', 'Regular', 'Contento',
            'Triste', 'Feliz', 'Enojado', 'Programador', 'Estudiante',
            'Profesor', 'Doctor', 'Ingeniero', 'Abogado', 'Médico',
            'Español', 'Mexicano', 'Argentino', 'Colombiano', 'Chileno',
            'Joven', 'Viejo', 'Alto', 'Bajo', 'Gordo', 'Flaco'
        ]

        if name in common_non_names:
            return 0.1

        # Verificar si contiene números
        if any(char.isdigit() for char in name):
            quality_score *= 0.3

        # Verificar caracteres especiales (permitir acentos y ñ)
        special_chars = re.findall(r'[^A-Za-zÁÉÍÓÚáéíóúÑñ\s]', name)
        if special_chars:
            quality_score *= 0.5

        return quality_score

    def _is_valid_name(self, name):
        """Valida si un string es probablemente un nombre real"""
        name_lower = name.lower()

        # Lista de nombres comunes en español (puedes expandir esto)
        common_spanish_names = {
            # Hombres
            'juan', 'josé', 'carlos', 'luis', 'miguel', 'manuel', 'francisco',
            'antonio', 'david', 'javier', 'alejandro', 'pedro', 'rafael',
            'daniel', 'jorge', 'sergio', 'andrés', 'fernando', 'alberto',
            'ricardo', 'eduardo', 'mario', 'victor', 'roberto', 'raul',
            'enrique', 'oscar', 'arturo', 'guillermo', 'gustavo',
            # Mujeres
            'maría', 'carmen', 'ana', 'isabel', 'laura', 'luisa', 'elena',
            'cristina', 'marta', 'patricia', 'rocio', 'teresa', 'silvia',
            'andrea', 'claudia', 'natalia', 'verónica', 'monica', 'alicia',
            'sandra', 'raquel', 'susana', 'ángeles', 'concepción', 'mercedes',
            'rosario', 'dolores', 'pilar', 'juana', 'antonia',
            # Apodos/comunes
            'pepe', 'paco', 'luisito', 'manolo', 'juanito', 'che', 'chavo',
            'chava', 'güero', 'flaco', 'gordo', 'negro', 'blanco', 'rubio'
        }

        # Si está en la lista de nombres comunes, es válido
        if name_lower in common_spanish_names:
            return True

        # Reglas de validación
        rules = [
            # Debe tener al menos 2 caracteres
            (len(name) >= 2, "Demasiado corto"),

            # No debe contener números
            (not any(char.isdigit() for char in name), "Contiene números"),

            # No debe ser solo caracteres especiales
            (any(char.isalpha() for char in name), "Sin letras"),

            # No debe contener palabras prohibidas
            (name_lower not in ['puto', 'puta', 'mierda', 'coño', 'cabron'], "Palabra ofensiva"),

            # Debe tener una estructura razonable
            (re.match(r'^[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+(?:\s+[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+)*$', name), "Estructura inválida")
        ]

        # Verificar todas las reglas
        for rule_valid, rule_message in rules:
            if not rule_valid:
                print(f"⚠️ Nomre rechazado: {rule_message} - '{name}'")
                return False

        return True

    def _clean_extracted_name(self, name):
        """Limpia y formatea el nombre extraído"""
        # Eliminar espacios extra
        name = ' '.join(name.split())

        # Capitalizar correctamente (primera letra de cada palabra)
        parts = name.split()
        cleaned_parts = []

        for part in parts:
            # Manejar nombres compuestos como "María José"
            if '-' in part:
                sub_parts = part.split('-')
                cleaned_sub_parts = [sp[0].upper() + sp[1:].lower() for sp in sub_parts]
                cleaned_parts.append('-'.join(cleaned_sub_parts))
            else:
                cleaned_parts.append(part[0].upper() + part[1:].lower())

        cleaned_name = ' '.join(cleaned_parts)

        # Limitar longitud
        if len(cleaned_name) > 30:
            cleaned_name = cleaned_name[:27] + "..."

        return cleaned_name

    def _record_name_extraction(self, name, original_text, confidence):
        """Registra la extracción de nombre para análisis"""
        extraction_record = {
            'timestamp': datetime.datetime.now().isoformat(),
            'extracted_name': name,
            'original_text': original_text[:100],  # Limitar longitud
            'confidence_score': round(confidence, 2),
            'context_words': original_text.lower().split()[:5]
        }

        # Guardar en estadísticas o logs
        if not hasattr(self, 'name_extraction_log'):
            self.name_extraction_log = []

        self.name_extraction_log.append(extraction_record)

        # Mantener solo las últimas 20 extracciones
        if len(self.name_extraction_log) > 20:
            self.name_extraction_log = self.name_extraction_log[-20:]

        print(f"📝 Nombre extraído: '{name}' (confianza: {confidence:.2f})")

    def extract_name_advanced(self, text):
        """Versión avanzada con múltiples estrategias"""
        # Estrategia 1: Patrones regex (ya implementada)
        regex_name = self.extract_name_from_text(text)
        if regex_name:
            return regex_name

        # Estrategia 2: Análisis de entidades nombradas simple
        named_entity = self._simple_named_entity_recognition(text)
        if named_entity:
            return named_entity

        # Estrategia 3: Búsqueda en diccionario de nombres
        dictionary_name = self._dictionary_name_lookup(text)
        if dictionary_name:
            return dictionary_name

        return None

    def _simple_named_entity_recognition(self, text):
        """Reconocimiento simple de entidades nombradas"""
        words = text.split()

        # Buscar palabras que parecen nombres (empiezan con mayúscula en medio de frase)
        for i, word in enumerate(words):
            if (len(word) > 2 and word[0].isupper() and word[1:].islower() and
                i > 0 and i < len(words) - 1):  # No al inicio ni al final

                # Verificar contexto alrededor
                context = ' '.join(words[max(0, i-2):min(len(words), i+3)])
                if self._analyze_name_context(context.lower()) > 0.7:
                    return word.title()

        return None

    def _dictionary_name_lookup(self, text):
        """Búsqueda en diccionario de nombres"""
        # Diccionario expandido de nombres (puedes ampliarlo)
        name_dictionary = {
            # Nombres internacionales comunes
            'alex', 'alexander', 'alexandra', 'alice', 'alicia',
            'andrew', 'andy', 'angel', 'angelo', 'anna', 'anne',
            'anthony', 'antonio', 'armando', 'arthur', 'beatriz',
            'benjamin', 'bernardo', 'brandon', 'brian', 'bruce',
            'carlos', 'carmen', 'carolina', 'catherine', 'cecilia',
            'charles', 'christian', 'christina', 'christopher',
            'clara', 'claudia', 'cristian', 'cristina', 'daniel',
            'daniela', 'david', 'diana', 'diego', 'dominique',
            'eduardo', 'elena', 'elias', 'elizabeth', 'emilia',
            'emily', 'emmanuel', 'enrique', 'eric', 'esteban',
            'eugenia', 'eva', 'fabian', 'felipe', 'fernanda',
            'fernando', 'francesca', 'francis', 'francisco',
            'gabriel', 'gabriela', 'george', 'gerald', 'german',
            'gilberto', 'giovanni', 'gloria', 'gonzalo', 'gregory',
            'guadalupe', 'guillermo', 'gustavo', 'hector', 'helen',
            'henry', 'herman', 'hugo', 'ignacio', 'irene',
            'iris', 'isabel', 'isabella', 'ismael', 'ivan',
            'jack', 'jacob', 'james', 'jaime', 'jason',
            'javiera', 'jennifer', 'jessica', 'jesus', 'jimena',
            'joaquin', 'joel', 'john', 'johnny', 'jonathan',
            'jordan', 'jorge', 'jose', 'josefina', 'joshua',
            'juan', 'juana', 'julian', 'juliana', 'julio',
            'karina', 'katherine', 'kevin', 'kimberly', 'laura',
            'leonardo', 'lilia', 'liliana', 'linda', 'lorena',
            'lorenzo', 'lucas', 'luciana', 'lucio', 'luis',
            'luisa', 'luz', 'manuel', 'marcela', 'marcelo',
            'marco', 'marcos', 'margarita', 'maria', 'mariana',
            'mariano', 'mario', 'marta', 'martin', 'mateo',
            'matias', 'matthew', 'mauricio', 'max', 'maximiliano',
            'mayra', 'melissa', 'michael', 'michelle', 'miguel',
            'miriam', 'moises', 'monica', 'nancy', 'natalia',
            'natalie', 'nelson', 'nico', 'nicolas', 'nicole',
            'noelia', 'noemi', 'nora', 'norma', 'octavio',
            'olga', 'oliver', 'olivia', 'omar', 'orlando',
            'oscar', 'pablo', 'paola', 'patricia', 'patrick',
            'paula', 'paulina', 'pedro', 'peter', 'philip',
            'rachel', 'rafael', 'ramiro', 'ramon', 'raquel',
            'raul', 'rebeca', 'regina', 'renata', 'rene',
            'ricardo', 'roberto', 'rocio', 'rodolfo', 'rodrigo',
            'rogelio', 'rolando', 'roman', 'romina', 'ronald',
            'rosa', 'rosario', 'ruben', 'ruth', 'salvador',
            'samuel', 'sandra', 'santiago', 'sara', 'sarai',
            'sebastian', 'sergio', 'silvia', 'simon', 'sofia',
            'soledad', 'sonia', 'steven', 'susan', 'susana',
            'tania', 'tatiana', 'tere', 'teresa', 'timothy',
            'tomas', 'tony', 'ulises', 'valeria', 'valerie',
            'vanessa', 'veronica', 'victor', 'victoria', 'violeta',
            'virginia', 'viviana', 'walter', 'william', 'xavier',
            'ximena', 'yolanda', 'yuri', 'zacarias', 'zoe'
        }

        words = text.lower().split()

        # Buscar palabras que coincidan con el diccionario
        for word in words:
            clean_word = re.sub(r'[^a-záéíóúñ]', '', word)
            if clean_word in name_dictionary:
                # Verificar que no sea una palabra común en otro contexto
                if len(clean_word) > 2 and self._analyze_name_context(text.lower()) > 0.5:
                    return clean_word.title()

        return None

    def configure_name_extraction(self, settings):
        """Configura la extracción de nombres"""
        if 'min_confidence' in settings:
            self.min_name_confidence = settings['min_confidence']

        if 'enable_dictionary' in settings:
            self.enable_name_dictionary = settings['enable_dictionary']

        if 'common_names' in settings:
            # Añadir a la lista existente
            if not hasattr(self, 'common_spanish_names'):
                self.common_spanish_names = {}
            self.common_spanish_names.update(settings['common_names'])

    def get_extraction_stats(self):
        """Obtiene estadísticas de extracción"""
        if hasattr(self, 'name_extraction_log'):
            total = len(self.name_extraction_log)
            successful = sum(1 for log in self.name_extraction_log
                           if log['confidence_score'] > 0.7)

            return {
                'total_attempts': total,
                'successful_extractions': successful,
                'success_rate': (successful/total*100) if total > 0 else 0,
                'recent_extractions': self.name_extraction_log[-5:] if total >= 5 else self.name_extraction_log
            }

        return {'total_attempts': 0, 'success_rate': 0}

    def _is_common_word(self, word):
        """Verifica si una palabra es común (no un nombre)"""
        common_words = {
            'hola', 'adios', 'gracias', 'por', 'favor', 'como', 'estas',
            'que', 'tal', 'buenos', 'dias', 'tardes', 'noches', 'si',
            'no', 'ok', 'vale', 'gracias', 'porfa', 'plis', 'hey', 'hi'
        }

        return word.lower() in common_words

    def is_creator_name(self, text):
        """Verifica creador con más flexibilidad"""
        creator_keywords = [
            "carlos lorenzo", "lorenzo marro", "marro",
            "carlos lorenzo marro", "creador", "programador",
            "carlos", "lorenzo", "autor", "desarrollador",
            "quien te hizo", "quien te creo", "quien te programo"
        ]

        # También buscar variantes
        variants = [
            text.lower(),
            re.sub(r'[^a-záéíóúñ]', ' ', text.lower()),
            text.lower().replace('carlos', 'karlos').replace('lorenzo', 'lorentso')
        ]

        for variant in variants:
            if any(keyword in variant for keyword in creator_keywords):
                return True

        return False

    def add_to_history(self, user_msg, bot_msg, metadata=None):
        """Añade al historial con metadatos"""
        entry = {
            'timestamp': datetime.datetime.now().isoformat(),
            'user': user_msg,
            'bot': bot_msg,
            'user_length': len(user_msg),
            'bot_length': len(bot_msg)
        }

        # Añadir metadatos si existen
        if metadata:
            entry.update(metadata)

        # Extraer y almacenar temas
        user_topics = self._extract_topics(user_msg)
        bot_topics = self._extract_topics(bot_msg)

        if user_topics or bot_topics:
            entry['topics'] = list(set(user_topics + bot_topics))

            # Actualizar contador de temas
            for topic in entry['topics']:
                self.conversation_topics[topic] = self.conversation_topics.get(topic, 0) + 1
                self._topic_cache[topic] = self._topic_cache.get(topic, 0) + 1

        # Añadir al historial
        self.conversation_history.append(entry)

        # Actualizar estadísticas
        self.user_data['interaction_count'] = self.user_data.get('interaction_count', 0) + 1
        self.user_data['last_interaction'] = entry['timestamp']
        self.memory_stats['total_conversations'] += 1

        # Limitar tamaño del historial
        if len(self.conversation_history) > self.max_history:
            # Mantener solo las conversaciones más recientes e importantes
            self.conversation_history = self._select_important_conversations(self.conversation_history)

        # Guardar cada N mensajes
        if len(self.conversation_history) % self.auto_save_interval == 0:
            threading.Thread(target=self.save_memory, daemon=True).start()

    def _extract_topics(self, text):
        """Extrae temas importantes del texto"""
        text_lower = text.lower()
        topics = []

        # Temas predefinidos de Ania
        topic_keywords = {
            'anime': ['anime', 'manga', 'isekai', 'rimuru', 'overlord', 'naruto', 'opening'],
            'cafe': ['café', 'coffee', 'espresso', 'latte', 'barista', 'taza', 'cafeína'],
            'pan': ['pan', 'masa madre', 'hornear', 'fermentación', 'harina', 'levadura'],
            'tecnologia': ['código', 'programa', 'computadora', 'wifi', 'internet', 'app', 'software'],
            'matematicas': ['calcula', 'suma', 'resta', 'multiplica', 'divide', 'ecuación', 'número'],
            'zombies': ['zombie', 'apocalipsis', 'supervivencia', 'walkers', 'infectados'],
            'astronomia': ['estrella', 'planeta', 'universo', 'galaxia', 'nebulosa', 'cosmos'],
            'musica': ['música', 'canción', 'artista', 'banda', 'ritmo', 'melodía'],
            'cine': ['película', 'cine', 'actor', 'director', 'pelicula', 'film'],
            'deporte': ['fútbol', 'baloncesto', 'tenis', 'natación', 'ejercicio', 'deporte']
        }

        for topic, keywords in topic_keywords.items():
            if any(keyword in text_lower for keyword in keywords):
                topics.append(topic)

        # También buscar temas emergentes (palabras repetidas)
        words = re.findall(r'\b[a-záéíóúñ]{4,}\b', text_lower)
        word_counts = Counter(words)

        for word, count in word_counts.items():
            if count >= 2 and word not in ['hola', 'gracias', 'adios', 'como', 'estas']:
                topics.append(f"emergente:{word}")

        return list(set(topics))

    def _select_important_conversations(self, history):
        """Selecciona las conversaciones más importantes para mantener"""
        if len(history) <= self.max_history:
            return history

        # Puntuar cada conversación
        scored_conversations = []
        for i, conv in enumerate(history):
            score = 0

            # Más reciente = más puntos
            recency = i / len(history)
            score += recency * 0.3

            # Más larga = más puntos
            length_score = (conv.get('user_length', 0) + conv.get('bot_length', 0)) / 500
            score += min(length_score, 0.3)

            # Con temas = más puntos
            if 'topics' in conv and conv['topics']:
                score += 0.2

            # Interacción de nombre = más puntos
            if 'name_extraction' in str(conv.get('user', '')):
                score += 0.2

            scored_conversations.append((score, conv))

        # Ordenar por puntuación y mantener las mejores
        scored_conversations.sort(key=lambda x: x[0], reverse=True)
        return [conv for _, conv in scored_conversations[:self.max_history]]

    def save_memory(self, force=False):
        """Guarda memoria en hilo separado"""
        def save_task():
            try:
                self.memory_stats['save_attempts'] += 1

                # Preparar datos
                data = {
                    'user_name': self.user_name,
                    'history': self.conversation_history[-self.max_history:],
                    'user_data': self.user_data,
                    'preferences': self.user_preferences,
                    'topics': self.conversation_topics,
                    'stats': self.memory_stats,
                    'last_updated': datetime.datetime.now().isoformat(),
                    'version': 'memory_v2_optimized'
                }

                # Aplicar compresión si está habilitada
                if self.compression_enabled and not force:
                    data = self._compress_memory_data(data)

                # Guardar con manejo de errores
                temp_file = self.memory_file + '.tmp'
                final_file = self.memory_file

                # Escribir en archivo temporal primero
                with open(temp_file, 'w', encoding='utf-8') as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)

                # Reemplazar archivo original
                if os.path.exists(final_file):
                    os.replace(temp_file, final_file)
                else:
                    os.rename(temp_file, final_file)

                # Actualizar estadísticas
                self.memory_stats['saved_memories'] += 1
                self.memory_stats['last_save'] = datetime.datetime.now().isoformat()
                self.memory_stats['memory_size_bytes'] = os.path.getsize(final_file)

                print(f"💾 Memoria guardada ({len(self.conversation_history)} conversaciones)")

            except Exception as e:
                self.memory_stats['errors'] += 1
                print(f"⚠️ Error guardando memoria: {e}")

        if force or self.memory_stats['saved_memories'] % 10 == 0:
            threading.Thread(target=save_task, daemon=True).start()

    def update_preference(self, key, value):
        """Actualiza una preferencia del usuario"""
        self.user_preferences[key] = value
        self._preference_cache[key] = value

        # Guardar si es una preferencia importante
        if key in ['language', 'formality_level', 'response_length']:
            self.save_memory()

    def get_preference(self, key, default=None):
        """Obtiene una preferencia del usuario"""
        return self._preference_cache.get(key, default)

    def get_favorite_topics(self, limit=5):
        """Obtiene los temas favoritos del usuario"""
        sorted_topics = sorted(self.conversation_topics.items(),
                              key=lambda x: x[1], reverse=True)
        return [topic for topic, count in sorted_topics[:limit]]

    def get_conversation_summary(self, last_n=10):
        """Obtiene un resumen de las últimas conversaciones"""
        recent = self.conversation_history[-last_n:]

        summary = {
            'total': len(recent),
            'topics': Counter(),
            'avg_user_length': 0,
            'avg_bot_length': 0,
            'time_span': None
        }

        if recent:
            # Calcular promedios
            user_lengths = [c.get('user_length', 0) for c in recent]
            bot_lengths = [c.get('bot_length', 0) for c in recent]

            summary['avg_user_length'] = sum(user_lengths) / len(user_lengths)
            summary['avg_bot_length'] = sum(bot_lengths) / len(bot_lengths)

            # Extraer temas
            for conv in recent:
                if 'topics' in conv:
                    summary['topics'].update(conv['topics'])

            # Calcular span de tiempo
            if len(recent) >= 2:
                first_time = datetime.datetime.fromisoformat(recent[0]['timestamp'])
                last_time = datetime.datetime.fromisoformat(recent[-1]['timestamp'])
                summary['time_span'] = str(last_time - first_time)

        return summary

    def clear_memory(self, keep_user_data=True):
        """Limpia la memoria (útil para depuración)"""
        self.conversation_history = []
        self.conversation_topics = {}
        self._topic_cache = {}

        if not keep_user_data:
            self.user_data = self._initialize_default_data()
            self.user_preferences = {}
            self._preference_cache = {}

        self.save_memory(force=True)
        print("🗑️ Memoria limpiada")

    def get_memory_stats(self):
        """Obtiene estadísticas de memoria"""
        return {
            'user_name': self.user_name,
            'conversation_count': len(self.conversation_history),
            'total_interactions': self.user_data.get('interaction_count', 0),
            'memory_size_mb': self.memory_stats['memory_size_bytes'] / 1024 / 1024,
            'topics_tracked': len(self.conversation_topics),
            'preferences_stored': len(self.user_preferences),
            'first_seen': self.user_data.get('first_seen'),
            'last_interaction': self.user_data.get('last_interaction'),
            'save_count': self.memory_stats['saved_memories'],
            'error_count': self.memory_stats['errors']
        }

    def export_memory(self, filename=None):
        """Exporta la memoria a un archivo"""
        if not filename:
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"ania_memory_export_{timestamp}.json"

        try:
            data = {
                'user_name': self.user_name,
                'history': self.conversation_history,
                'user_data': self.user_data,
                'preferences': self.user_preferences,
                'topics': self.conversation_topics,
                'stats': self.memory_stats,
                'export_date': datetime.datetime.now().isoformat(),
                'export_version': '1.0'
            }

            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)

            print(f"📤 Memoria exportada a {filename}")
            return True

        except Exception as e:
            print(f"❌ Error exportando memoria: {e}")
            return False

    def import_memory(self, filename):
        """Importa memoria desde un archivo"""
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                data = json.load(f)

            # Validar estructura básica
            required_keys = ['user_name', 'history', 'user_data']
            if not all(key in data for key in required_keys):
                print("❌ Archivo de memoria inválido")
                return False

            # Importar datos
            self.user_name = data.get('user_name', self.user_name)
            self.conversation_history = data.get('history', [])
            self.user_data = data.get('user_data', {})
            self.user_preferences = data.get('preferences', {})
            self.conversation_topics = data.get('topics', {})

            # Reconstruir cachés
            self._initialize_caches()

            # Guardar
            self.save_memory(force=True)

            print(f"📥 Memoria importada desde {filename}")
            return True

        except Exception as e:
            print(f"❌ Error importando memoria: {e}")
            return False

    def get_user_data_summary(self) -> Dict:
        """Obtiene resumen de datos del usuario"""
        return {
            'name': self.user_name,
            'interaction_count': self.user_data.get('interaction_count', 0),
            'first_seen': self.user_data.get('first_seen'),
            'last_interaction': self.user_data.get('last_interaction'),
            'preferred_topics': self.user_data.get('preferred_topics', []),
            'conversation_count': len(self.conversation_history),
            'topics_tracked': len(self.conversation_topics)
        }
    
    def get_recent_conversations(self, limit: int = 10) -> List[Dict]:
        """Obtiene conversaciones recientes"""
        return self.conversation_history[-limit:] if self.conversation_history else []