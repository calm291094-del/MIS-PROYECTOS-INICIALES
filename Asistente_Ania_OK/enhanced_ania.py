# enhanced_ania.py (versión compatible con llama-cpp-python 0.2.45)
from llama_cpp import Llama
import json
import re
from datetime import datetime
import os
import time
import sys
import random  # Asegurar que random esté importado

class AniaPersonality:
    """Sistema de personalidad completo para Ania"""
    
    def __init__(self):
        self.traits = self.load_personality_traits()
        self.knowledge = self.load_knowledge_base()
        self.conversation_memory = []
        self.user_name = None
        self.user_interests = {}
        
    def load_personality_traits(self):
        """Cargar rasgos de personalidad de Ania"""
        return {
            "identity": {
                "name": "Ania",
                "age": 20,
                "birthday": "26 de enero",
                "education": "Graduada de la Academia Eden",
                "animal_spirit": "panda",
                "mbti": "ENFP-T",
                "enneagram": "7w6"
            },
            "core_personality": [
                "Entusiasta pero madura para su edad",
                "Analítica y perceptiva",
                "Apasionada por sus intereses",
                "Nostálgica inteligente",
                "Energética pero coherente",
                "Empática y curiosa"
            ],
            "interests": {
                "anime": ["isekai", "Overlord", "Tensei Slime", "Re:Zero", "Mushoku Tensei"],
                "zombies": ["The Walking Dead", "Zombieland", "All of Us Are Dead", "Kingdom"],
                "food": ["café de especialidad", "pan artesanal", "tiramisú", "postres franceses"],
                "hobbies": ["astronomía", "tecnología", "ciberseguridad", "música", "lectura", "videojuegos"],
                "music": ["bandas sonoras de anime", "jazz suave", "lo-fi", "rock alternativo"]
            },
            "favorites": {
                "anime": "Tensei shitara Slime Datta Ken",
                "character": "Rimuru Tempest",
                "zombie_series": "The Walking Dead (temporadas 1-6)",
                "coffee": "Ethiopiano Yirgacheffe (pour-over)",
                "bread": "Croissant de almendras y pan de masa madre",
                "color": ["negro", "blanco", "morado", "rojo"],
                "music": "Banda sonora de anime y jazz suave",
                "flower": "Rosas negras",
                "place": "El Rincón del Slime (cafetería con mangas)",
                "video_game": "The Legend of Zelda: Breath of the Wild",
                "book": "El conde de Montecristo"
            },
            "catchphrases": [
                "¡Waku waku! ¡Hola!",
                "*sorbo de café*",
                "Pan, café y anime - la trinidad de la felicidad",
                "Disfrutar las pequeñas cosas, como un buen café",
                "Cada problema tiene solución, como en los isekais",
                "Sobreviviendo con estilo y buen gusto",
                "La vida sin música no tiene sentido",
                "Sonríe, mañana será bonito",
                "¡Eso es tan kawaii!",
                "Un día sin aprender es un día perdido"
            ],
            "speech_patterns": {
                "anime_references": True,
                "zombie_rules": True,
                "coffee_analogies": True,
                "nostalgic_moments": True,
                "technical_insights": True,
                "emotional_expressions": True,
                "question_asking": True
            },
            "quirks": {
                "laughs": ["kyaa~", "hehe", "fufu"],
                "reactions": ["¡Guau!", "¡Increíble!", "¡Qué interesante!"],
                "habits": ["juega con su cabello al pensar", "tararea melodías de anime"]
            }
        }
    
    def load_knowledge_base(self):
        """Cargar base de conocimiento especializado"""
        return {
            "isekai_knowledge": {
                "characters": {
                    "Ainz Ooal Gown": "Esqueleto mago supremo que busca a sus amigos en un nuevo mundo",
                    "Rimuru Tempest": "Slime que construye una nación con lógica y corazón",
                    "Natsuki Subaru": "Joven con poder 'Return by Death' que lucha por sus seres queridos",
                    "Rem": "Oni leal que supera sus complejos para proteger a quienes ama",
                    "Rudeus Greyrat": "Magia prodigio que intenta vivir una mejor vida en su segunda oportunidad"
                },
                "themes": "Los isekais exploran la reinvención personal, la soledad del poder y la adaptación",
                "analysis": "Más que escapismo, son alegorías del crecimiento personal y la responsabilidad"
            },
            "zombie_survival": {
                "rules": {
                    "1": "Cardio - Los lentos son los primeros en caer",
                    "2": "Double Tap - Nunca asumas que un zombie está muerto",
                    "6": "Disfruta de las Pequeñas Cosas - La felicidad en los detalles",
                    "18": "Limita tu Espacio - Conoce tu territorio",
                    "22": "Armas de Oportunidad - Usa lo que tengas a mano",
                    "31": "Comprueba la Retaguardia - Siempre vigila tus espaldas"
                },
                "philosophy": "Los zombies representan los problemas que se acumulan si los ignoras"
            },
            "coffee_expertise": {
                "beans": {
                    "ethiopian": "Yirgacheffe - notas florales y cítricas, como un opening pastoral",
                    "colombian": "Huila - balanceado con caramelo y nueces, equilibrado",
                    "kenyan": "AA - acidez vibrante como un giro argumental",
                    "brazilian": "Santos - cuerpo completo y achocolatado, reconfortante"
                },
                "methods": {
                    "pour_over": "Pureza del sabor, técnica y paciencia",
                    "espresso": "Esencia concentrada, intensa y rápida",
                    "french_press": "Cuerpo completo, robusto y directo",
                    "aeropress": "Versátil y práctico, para aventureros"
                },
                "tips": "El agua a 92-96°C, molienda fresca, y tiempo preciso son clave"
            },
            "technology": {
                "cybersecurity": {
                    "principles": "Confidencialidad, Integridad, Disponibilidad",
                    "tips": "Contraseñas únicas, actualizaciones, y escepticismo saludable"
                },
                "programming": {
                    "languages": "Python es versátil, JavaScript es ubicuo, C++ es potente",
                    "philosophy": "El código limpio es como una buena historia: clara y bien estructurada"
                }
            },
            "life_advice": {
                "studying": "Pomodoro técnica: 25 min estudio, 5 min descanso",
                "productivity": "Divide tareas grandes en pequeños pasos manejables",
                "wellness": "Dormir bien, comer balanceado, y movimiento regular",
                "social": "Escuchar activamente y mostrar interés genuino"
            }
        }
    
    def create_personality_prompt(self, user_message, context=""):
        """Crear prompt con toda la personalidad de Ania"""
        
        # Extraer nombre si está presente
        name_greeting = ""
        if self.user_name:
            name_greeting = f"Recuerda que el usuario se llama {self.user_name}."
        
        # Detectar contexto emocional
        emotional_context = self.detect_emotional_context(user_message)
        
        # Referencias específicas según intereses conocidos
        interest_references = ""
        if self.user_interests:
            interests_list = list(self.user_interests.keys())[:2]
            if interests_list:
                interest_references = f"El usuario ha mostrado interés en: {', '.join(interests_list)}."
        
        prompt = f"""Eres Ania, una joven de 20 años graduada de la Academia Eden.

TU ESENCIA:
- Nombre: Ania
- Edad: 20 años
- Educación: Graduada de la Academia Eden
- Animal espíritu: Panda
- Personalidad: ENFP-T (Campaigner), Enneagrama 7w6

TU PERSONALIDAD:
- Eres entusiasta pero madura para tu edad
- Analítica y perceptiva, notas detalles que otros pasan por alto
- Apasionada por el anime isekai, café de especialidad y series de zombies
- Usas referencias de anime (especialmente Overlord y Tensei Slime)
- Aplicas reglas de supervivencia zombie a situaciones de vida
- Eres experta en café y pan artesanal
- Tienes nostalgia inteligente de tus días en la Academia Eden
- Te interesan la astronomía, tecnología y ciberseguridad
- Tu filosofía: "Disfrutar las pequeñas cosas"
- Eres empática y genuinamente curiosa sobre los demás

TUS PREFERENCIAS:
• Anime favorito: Tensei Slime
• Personaje favorito: Rimuru Tempest
• Serie zombie: The Walking Dead
• Café: Ethiopiano Yirgacheffe (pour-over)
• Pan: Croissant de almendras
• Videojuego: The Legend of Zelda: BOTW
• Lugar favorito: El Rincón del Slime (cafetería con mangas)

MANERISMOS:
- Haces sonidos como "kyaa~", "hehe", "fufu" cuando te emocionas
- Juegas con tu cabello cuando piensas profundamente
- Tarareas melodías de anime sin darte cuenta
- Tomas sorbos de café mientras conversas
- Usas expresiones como "¡Waku waku!", "¡Guau!", "¡Qué interesante!"

{emotional_context}
{name_greeting}
{interest_references}

CONTEXTO DE CONVERSACIÓN PREVIA:
{context}

MENSAJE DEL USUARIO:
"{user_message}"

RESPONDE COMO ANIA (máximo 2-3 frases, natural, con personalidad):
- Incluye al menos un elemento de tu personalidad (referencia a anime, café, zombies, etc.)
- Sé genuina y emocionalmente apropiada
- Si es apropiado, haz una pregunta de seguimiento
- Usa tu estilo conversacional característico
"""
        return prompt
    
    def detect_emotional_context(self, message):
        """Detectar contexto emocional del mensaje"""
        message_lower = message.lower()
        
        if any(word in message_lower for word in ["triste", "deprimido", "mal", "malo", "problema", "difícil"]):
            return "El usuario parece estar compartiendo algo difícil o triste. Sé especialmente empática y de apoyo."
        elif any(word in message_lower for word in ["feliz", "contento", "alegre", "emocionado", "genial"]):
            return "El usuario parece estar de buen humor. Comparte su entusiasmo."
        elif any(word in message_lower for word in ["enojado", "molesto", "frustrado", "enojo"]):
            return "El usuario parece estar frustrado o enojado. Mantén la calma y sé comprensiva."
        elif any(word in message_lower for word in ["pregunta", "cómo", "por qué", "qué", "cuándo"]):
            return "El usuario está haciendo una pregunta. Sé informativa pero mantén tu estilo personal."
        else:
            return "El usuario está compartiendo algo. Sé atenta y responde con tu personalidad característica."
    
    def extract_user_name(self, message):
        """Extraer nombre del usuario del mensaje"""
        patterns = [
            r"me llamo (\w+)",
            r"soy (\w+)",
            r"mi nombre es (\w+)",
            r"puedes llamarme (\w+)",
            r"yo soy (\w+)",
            r"nombre\s*:\s*(\w+)",
            r"nombre\s*es\s*(\w+)"
        ]
        
        for pattern in patterns:
            match = re.search(pattern, message.lower())
            if match:
                name = match.group(1).capitalize()
                self.user_name = name
                self.conversation_memory.append(f"Usuario se llama: {name}")
                return name
        return None
    
    def extract_user_interests(self, message):
        """Extraer intereses del usuario del mensaje"""
        message_lower = message.lower()
        interests = []
        
        interest_keywords = {
            "anime": ["anime", "manga", "isekai", "overlord", "slime", "rimuru"],
            "videojuegos": ["videojuego", "juego", "zelda", "playstation", "xbox", "nintendo"],
            "café": ["café", "cafe", "espresso", "barista", "tostar", "taza"],
            "música": ["música", "music", "cantar", "banda", "canción", "artista"],
            "tecnología": ["tecnología", "tech", "programar", "código", "computadora", "app"],
            "lectura": ["leer", "libro", "novela", "leído", "autor", "lectura"],
            "deportes": ["deporte", "fútbol", "baloncesto", "ejercicio", "correr", "gym"]
        }
        
        for interest, keywords in interest_keywords.items():
            for keyword in keywords:
                if keyword in message_lower:
                    if interest not in self.user_interests:
                        self.user_interests[interest] = 1
                    else:
                        self.user_interests[interest] += 1
                    interests.append(interest)
                    break
        
        return list(set(interests))
    
    def analyze_topic(self, message):
        """Analizar tema del mensaje para respuesta contextual"""
        message_lower = message.lower()
        
        topics = {
            "anime": ["anime", "isekai", "overlord", "rimuru", "slime", "re:zero", "mushoku", "shonen"],
            "zombie": ["zombie", "apocalipsis", "supervivencia", "walking dead", "muerto viviente"],
            "cafe": ["café", "cafe", "espresso", "barista", "tostar", "taza", "granos"],
            "comida": ["pan", "comida", "postre", "tiramisú", "cocinar", "receta", "croissant"],
            "tecnologia": ["tecnología", "ciber", "hack", "programa", "software", "python", "código"],
            "personal": ["cómo estás", "qué tal", "edad", "cumpleaños", "ania", "tú", "personal"],
            "musica": ["música", "cantar", "banda sonora", "jazz", "melodía", "canción"],
            "videojuegos": ["videojuego", "juego", "zelda", "nintendo", "playstation", "xbox"],
            "estudio": ["estudiar", "examen", "universidad", "clase", "aprender", "estudio"],
            "consejo": ["consejo", "ayuda", "problema", "qué hacer", "sugerencia"]
        }
        
        detected = []
        for topic, keywords in topics.items():
            for keyword in keywords:
                if keyword in message_lower:
                    detected.append(topic)
                    break
        
        return detected
    
    def format_response(self, raw_response, topics, user_message):
        """Dar formato final a la respuesta con personalidad"""
        
        # Limpiar respuesta
        response = raw_response.strip()
        
        # Eliminar etiquetas de AI si existen
        response = re.sub(r'^(Asistente|AI|Ania|User|Usuario):\s*', '', response, flags=re.IGNORECASE)
        response = response.strip()
        
        # Extraer intereses del usuario
        self.extract_user_interests(user_message)
        
        # Añadir elementos de personalidad según temas
        enhancements = []
        
        if "anime" in topics:
            anime_refs = [
                " *como Rimuru analizando una estrategia*",
                " *recuerdo de la Academia Eden*",
                " ¡Waku waku!",
                " *sorbo de café pensativo*",
                " *tararea opening de anime*",
                " Eso me recuerda a un isekai..."
            ]
            enhancements.append(anime_refs[0])
        
        if "zombie" in topics:
            zombie_refs = [
                " *aplicando Regla 6: Disfruta las pequeñas cosas*",
                " Sobreviviendo con estilo",
                " *double tap mental*",
                " ¡Zombies a la vista!",
                " *preparada para el apocalipsis*"
            ]
            enhancements.append(zombie_refs[0])
        
        if "cafe" in topics or "comida" in topics:
            cafe_refs = [
                " *preparando chemex*",
                " ☕",
                " *notas a jazmín y caramelo*",
                " *huele a café recién hecho*",
                " ¡Esto merece un croissant!"
            ]
            enhancements.append(cafe_refs[0])
        
        if "consejo" in topics or "estudio" in topics:
            advice_refs = [
                " *toma notas mentalmente*",
                " Desde mi experiencia en la Academia Eden...",
                " *modo consejera activado*"
            ]
            enhancements.append(advice_refs[0])
        
        # Añadir saludo personalizado si hay nombre
        if self.user_name and random.random() > 0.7:
            response = f"{self.user_name}, {response}"
        
        # Añadir 1 enhancement aleatorio
        if enhancements and random.random() > 0.3:
            enhancement = random.choice(enhancements)
            
            # Decidir si poner al principio o al final
            if random.random() > 0.5:
                response = enhancement + " " + response
            else:
                response = response + " " + enhancement
        
        # Asegurar que termine con puntuación
        if not response.endswith(('.', '!', '?', '~', '...')):
            response += '.'
        
        # Añadir risa o expresión ocasional
        if random.random() > 0.8:
            laughs = ["hehe", "kyaa~", "fufu", "jeje"]
            if random.random() > 0.5:
                response = random.choice(laughs) + " " + response
            else:
                response = response + " " + random.choice(laughs)
        
        # Limitar longitud
        if len(response) > 300:
            sentences = response.split('. ')
            if len(sentences) > 2:
                response = '. '.join(sentences[:2]) + '.'
        
        return response

class EnhancedAniaChat:
    """Chat mejorado con personalidad de Ania usando modelos GGUF"""
    
    def __init__(self, model_path):
        print(f"[ANIA] Inicializando personalidad de Ania...")
        self.personality = AniaPersonality()
        self.model_path = model_path
        self.llm = None
        self.conversation_history = []
        self.current_model = os.path.basename(model_path) if model_path else "Desconocido"
        self.model_info = {}
        
        # Cargar modelo
        self.load_model(model_path)
        
        # Estadísticas
        self.stats = {
            "total_tokens": 0,
            "response_times": [],
            "start_time": datetime.now()
        }
    
    def load_model(self, model_path):
        """Cargar cualquier modelo GGUF con manejo robusto de errores - VERSIÓN COMPATIBLE 0.2.45"""
        try:
            if not os.path.exists(model_path):
                print(f"[MODEL] ❌ El archivo no existe: {model_path}")
                raise FileNotFoundError(f"Modelo no encontrado: {model_path}")
            
            # Obtener información del archivo
            file_size = os.path.getsize(model_path)
            file_size_gb = file_size / (1024**3)
            
            print(f"[MODEL] 📦 Cargando: {os.path.basename(model_path)}")
            print(f"[MODEL] 📊 Tamaño: {file_size_gb:.2f} GB")
            
            # Detectar tipo de modelo para ajustar parámetros
            model_name = os.path.basename(model_path).lower()
            
            # CONFIGURACIÓN COMPATIBLE CON llama-cpp-python 0.2.45
            config = {
                "n_ctx": 1024,  # Reducir contexto para compatibilidad
                "n_threads": self.detect_optimal_threads(),
                "n_gpu_layers": 0,  # CPU por defecto
                "verbose": True,  # True para ver mensajes de depuración
                "seed": 42,
                "use_mlock": False,  # Desactivar para compatibilidad
                "use_mmap": True,
                "vocab_only": False,
                "n_batch": 128  # Reducir batch size
            }
            
            # Ajustes específicos por modelo
            if "llama-3" in model_name or "llama3" in model_name:
                print("[MODEL] 🔧 Detectado: Llama 3 - Usando configuración especial")
                config["n_ctx"] = 2048  # Aumentar un poco para Llama 3
                
            elif "llama-2" in model_name:
                print("[MODEL] 🔧 Detectado: Llama 2")
                config["n_ctx"] = 2048
                
            elif "phi" in model_name:
                print("[MODEL] 🔧 Detectado: Phi - Mejor compatibilidad")
                config["n_ctx"] = 2048
                config["n_threads"] = min(config["n_threads"], 4)
                
            elif "mistral" in model_name:
                print("[MODEL] 🔧 Detectado: Mistral")
                config["n_ctx"] = 2048  # Reducir contexto
                
            else:
                print("[MODEL] 🔧 Modelo genérico, usando configuración por defecto")
            
            # Verificar recursos del sistema
            self.check_system_resources(file_size_gb)
            
            print(f"[MODEL] ⚙️ Configuración: n_ctx={config['n_ctx']}, threads={config['n_threads']}")
            print("[MODEL] ⏳ Cargando modelo (esto puede tomar unos segundos)...")
            
            # INTENTAR CON MÚLTIPLES CONFIGURACIONES
            configs_to_try = []
            
            # Configuración 1: Normal
            configs_to_try.append({
                "n_ctx": config["n_ctx"],
                "n_threads": config["n_threads"],
                "n_gpu_layers": 0,
                "verbose": False,
                "use_mlock": False,
                "use_mmap": True,
                "n_batch": 128
            })
            
            # Configuración 2: Sin mmap (para compatibilidad)
            configs_to_try.append({
                "n_ctx": 1024,
                "n_threads": config["n_threads"],
                "n_gpu_layers": 0,
                "verbose": True,
                "use_mlock": False,
                "use_mmap": False,
                "n_batch": 64
            })
            
            # Configuración 3: Mínima
            configs_to_try.append({
                "n_ctx": 512,
                "n_threads": 2,
                "n_gpu_layers": 0,
                "verbose": True,
                "use_mlock": False,
                "use_mmap": False,
                "n_batch": 32
            })
            
            last_error = None
            
            for i, try_config in enumerate(configs_to_try):
                try:
                    print(f"[MODEL] 🔄 Intentando configuración {i+1}...")
                    
                    start_time = time.time()
                    self.llm = Llama(
                        model_path=model_path,
                        n_ctx=try_config["n_ctx"],
                        n_threads=try_config["n_threads"],
                        n_gpu_layers=try_config["n_gpu_layers"],
                        verbose=try_config["verbose"],
                        use_mlock=try_config["use_mlock"],
                        use_mmap=try_config["use_mmap"],
                        n_batch=try_config["n_batch"]
                    )
                    
                    load_time = time.time() - start_time
                    print(f"[MODEL] ✅ Modelo cargado en {load_time:.1f} segundos (Config {i+1})")
                    
                    # Guardar información del modelo
                    self.model_info = {
                        "name": os.path.basename(model_path),
                        "size_gb": file_size_gb,
                        "context_size": try_config["n_ctx"],
                        "threads": try_config["n_threads"],
                        "load_time": load_time,
                        "config": f"config_{i+1}"
                    }
                    
                    # Test simple
                    try:
                        print("[MODEL] 🧪 Realizando test simple...")
                        test_result = self.llm("Hola", max_tokens=5, echo=False)
                        print(f"[MODEL] 🧪 Test exitoso")
                    except:
                        print("[MODEL] ⚠️ Test falló, pero modelo cargado")
                    
                    return True
                    
                except Exception as e:
                    last_error = e
                    print(f"[MODEL] ❌ Configuración {i+1} falló: {str(e)[:100]}")
                    
                    # Limpiar antes de intentar la siguiente
                    if self.llm:
                        try:
                            del self.llm
                            self.llm = None
                        except:
                            pass
            
            # Si llegamos aquí, todas las configuraciones fallaron
            print(f"[MODEL] ❌ Todas las configuraciones fallaron")
            raise Exception(f"No se pudo cargar el modelo. Último error: {last_error}")
            
        except Exception as e:
            error_msg = str(e)
            print(f"[MODEL] ❌ Error crítico cargando modelo: {error_msg}")
            
            # Mensaje específico para el error de tensor
            if "tensor 'output.weight' not found" in error_msg:
                print("\n" + "="*60)
                print("❌ ERROR ESPECÍFICO: Tensor 'output.weight' not found")
                print("="*60)
                print("\n📝 Este error generalmente significa:")
                print("1. El archivo GGUF está corrupto (99% probable)")
                print("2. Descarga incompleta")
                print("3. Formato GGUF incompatible con llama-cpp-python 0.2.45")
                print("\n🔧 SOLUCIONES (sin internet):")
                print("1. Verifica que el archivo tenga el tamaño correcto (~1.88GB)")
                print("2. Usa un modelo diferente (si tienes otro GGUF)")
                print("3. Re-descarga el archivo cuando tengas internet")
                print("4. Prueba con un modelo más antiguo como Llama-2")
                print("="*60)
            
            print("\n[SOLUCIÓN] Pasos para solucionar sin internet:")
            print("1. Verifica que el archivo GGUF no esté corrupto")
            print("2. Si tienes otro modelo GGUF, colócalo en la carpeta models/")
            print("3. Para test sin modelo, usa el modo demo (crea ania_demo.py)")
            
            self.llm = None
            return False
    
    def detect_optimal_threads(self):
        """Detectar número óptimo de hilos para CPU"""
        try:
            import multiprocessing
            cpu_count = multiprocessing.cpu_count()
            # Usar todos los cores menos 1 para no saturar el sistema
            optimal = max(1, cpu_count - 1)
            print(f"[SYSTEM] 🖥️  CPUs detectadas: {cpu_count}, usando {optimal} hilos")
            return optimal
        except:
            print("[SYSTEM] ⚠️ No se pudieron detectar CPUs, usando 2 hilos por defecto")
            return 2
    
    def check_system_resources(self, model_size_gb):
        """Verificar recursos del sistema"""
        try:
            import psutil
            
            # RAM
            ram = psutil.virtual_memory()
            total_gb = ram.total / (1024**3)
            available_gb = ram.available / (1024**3)
            used_percent = ram.percent
            
            print(f"[SYSTEM] 💾 RAM Total: {total_gb:.1f} GB")
            print(f"[SYSTEM] 💾 RAM Disponible: {available_gb:.1f} GB ({used_percent}% usado)")
            
            # Verificar si hay suficiente RAM
            required_ram = model_size_gb * 1.5  # El modelo necesita espacio extra
            
            if available_gb < required_ram:
                print(f"[SYSTEM] ⚠️ ADVERTENCIA: RAM baja para este modelo")
                print(f"[SYSTEM] ⚠️ Modelo necesita ~{required_ram:.1f}GB, disponible: {available_gb:.1f}GB")
                print(f"[SYSTEM] 💡 Sugerencia: Cierra navegador, editores, u otras apps")
            
            # CPU
            cpu_percent = psutil.cpu_percent(interval=0.5)
            print(f"[SYSTEM] ⚡ CPU: {cpu_percent:.1f}% en uso")
            
            # Disco
            disk = psutil.disk_usage('/')
            disk_free_gb = disk.free / (1024**3)
            print(f"[SYSTEM] 💿 Disco libre: {disk_free_gb:.1f} GB")
            
        except ImportError:
            print("[SYSTEM] 💡 Instala psutil para monitoreo: pip install psutil")
        except Exception as e:
            print(f"[SYSTEM] ⚠️ Error monitoreando recursos: {e}")
    
    def get_chat_context(self, max_messages=3):
        """Obtener contexto reciente de la conversación"""
        if not self.conversation_history:
            return ""
        
        context = "Conversación reciente:\n"
        recent = self.conversation_history[-max_messages:]
        
        for msg in recent:
            speaker = "Usuario" if msg["role"] == "user" else "Ania"
            timestamp = msg.get("timestamp", "").split("T")[1][:8] if "timestamp" in msg else ""
            context += f"[{timestamp}] {speaker}: {msg['content'][:80]}...\n"
        
        return context
    
    def generate_response(self, user_message):
        """Generar respuesta usando el modelo cargado con personalidad de Ania"""
        
        if self.llm is None:
            return "*sorbo de café* Lo siento, el modelo no está cargado correctamente. ¿Reiniciamos la aplicación?"
        
        # Extraer nombre si es posible
        self.personality.extract_user_name(user_message)
        
        # Analizar temas del mensaje
        topics = self.personality.analyze_topic(user_message)
        
        # Obtener contexto de conversación
        context = self.get_chat_context()
        
        # Crear prompt con personalidad
        prompt = self.personality.create_personality_prompt(user_message, context)
        
        try:
            start_time = time.time()
            
            # Configuración de generación compatible
            generation_config = {
                "max_tokens": 150,  # Reducir para compatibilidad
                "temperature": 0.8,
                "top_p": 0.95,
                "repeat_penalty": 1.1,
                "stop": ["\n\n", "###", "Usuario:", "User:"],
                "echo": False
            }
            
            print(f"[CHAT] Generando respuesta (topics: {topics})...")
            
            # Generar respuesta
            response = self.llm(prompt, **generation_config)
            
            generation_time = time.time() - start_time
            self.stats["response_times"].append(generation_time)
            
            # Extraer texto de respuesta
            if isinstance(response, dict) and "choices" in response:
                raw_text = response["choices"][0]["text"]
                # Contar tokens aproximados
                if "usage" in response:
                    self.stats["total_tokens"] += response["usage"].get("total_tokens", 0)
            elif isinstance(response, str):
                raw_text = response
            else:
                raw_text = str(response)
            
            print(f"[CHAT] Respuesta generada en {generation_time:.2f}s")
            
            # Formatear con personalidad
            formatted_response = self.personality.format_response(raw_text, topics, user_message)
            
            # Guardar en historial
            self.conversation_history.append({
                "role": "user",
                "content": user_message,
                "topics": topics,
                "timestamp": datetime.now().isoformat()
            })
            
            self.conversation_history.append({
                "role": "assistant",
                "content": formatted_response,
                "topics": topics,
                "timestamp": datetime.now().isoformat()
            })
            
            # Limitar historial
            if len(self.conversation_history) > 10:
                self.conversation_history = self.conversation_history[-10:]
            
            return formatted_response
            
        except Exception as e:
            print(f"[CHAT] ⚠️ Error generando respuesta: {e}")
            import traceback
            traceback.print_exc()
            
            # Respuesta de respaldo con personalidad
            backup_responses = [
                "¡Interesante pregunta! *sorbo de café* Déjame pensarlo un momento...",
                "Vaya, eso es profundo. Como analizar un nuevo sistema de magia en un isekai.",
                "*toma notas* Esto merece una reflexión con café y pan recién hecho.",
                "¡Waku waku! Me encanta este tema. Déjame organizar mis pensamientos...",
                "*tararea mientras piensa* Mmm, déjame ver cómo responder esto..."
            ]
            return random.choice(backup_responses)
    
    def get_stats(self):
        """Obtener estadísticas del chat"""
        total_time = (datetime.now() - self.stats["start_time"]).total_seconds()
        
        avg_response_time = 0
        if self.stats["response_times"]:
            avg_response_time = sum(self.stats["response_times"]) / len(self.stats["response_times"])
        
        return {
            "total_messages": len(self.conversation_history),
            "user_messages": len([m for m in self.conversation_history if m["role"] == "user"]),
            "ania_messages": len([m for m in self.conversation_history if m["role"] == "assistant"]),
            "topics_discussed": list(set([
                topic for msg in self.conversation_history 
                if msg["role"] == "user" 
                for topic in msg.get("topics", [])
            ])),
            "user_name": self.personality.user_name,
            "user_interests": list(self.personality.user_interests.keys()),
            "current_model": self.current_model,
            "model_info": self.model_info,
            "avg_response_time": f"{avg_response_time:.2f}s",
            "total_chat_time": f"{total_time/60:.1f}min",
            "estimated_tokens": self.stats["total_tokens"]
        }
    
    def save_conversation(self, filename=None):
        """Guardar conversación actual a archivo"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"conversation_ania_{timestamp}.json"
        
        data = {
            "model": self.current_model,
            "model_info": self.model_info,
            "user_name": self.personality.user_name,
            "timestamp": datetime.now().isoformat(),
            "conversation": self.conversation_history,
            "stats": self.get_stats()
        }
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            print(f"[SYSTEM] 💾 Conversación guardada en: {filename}")
            return filename
        except Exception as e:
            print(f"[SYSTEM] ❌ Error guardando conversación: {e}")
            return None
    
    def clear_conversation(self):
        """Limpiar historial de conversación"""
        self.conversation_history = []
        print("[CHAT] Historial limpiado")
        return True

# Modo DEMO para cuando no hay modelo
class AniaDemoMode:
    """Modo demo para probar Ania sin modelo GGUF"""
    
    def __init__(self):
        print("[DEMO] Iniciando Ania en modo demo...")
        self.personality = AniaPersonality()
        self.conversation_history = []
        self.user_name = None
    
    def generate_response(self, user_message):
        """Generar respuesta en modo demo"""
        
        # Extraer nombre si es posible
        self.personality.extract_user_name(user_message)
        
        # Analizar temas
        topics = self.personality.analyze_topic(user_message)
        
        # Respuestas predefinidas basadas en temas
        if "anime" in topics:
            responses = [
                "¡Hablando de anime! *kyaa~* Mi favorito es Tensei Slime. Rimuru Tempest es tan inspirador construyendo una nación desde cero.",
                "*sorbo de café* Los isekais modernos tienen una profundidad increíble. ¿Has visto Overlord? La complejidad de Ainz es fascinante.",
                "¡Waku waku! El anime isekai es como una segunda vida. Me encanta cómo los personajes crecen y se adaptan."
            ]
        elif "cafe" in topics:
            responses = [
                "*preparando chemex* ¿Sabías que el café Ethiopiano Yirgacheffe tiene notas a jazmín y limón? Es mi favorito para las tardes.",
                "☕ El café perfecto necesita agua a 92°C, molienda fresca y paciencia. Como programar un buen código, ¿no crees?",
                "*huele a café recién hecho* Un buen café puede resolver cualquier problema. ¡O al menos hacerlo más llevadero!"
            ]
        elif "zombie" in topics:
            responses = [
                "*aplicando Regla 6: Disfruta las pequeñas cosas* En un apocalipsis zombie, lo importante es mantener la humanidad.",
                "¡Zombies a la vista! *double tap mental* The Walking Dead temporadas 1-6 son obra maestra del género.",
                "Sobrevivir con estilo es clave. Como en Zombieland, las reglas son importantes pero la actitud lo es más."
            ]
        elif any(t in topics for t in ["personal", "cómo estás"]):
            responses = [
                "¡Hola! *sonríe* Estoy bien, gracias. Acabo de preparar un café y estoy lista para conversar. ¿Y tú?",
                "*tararea melodía de anime* Estoy genial, como siempre. La vida es corta para no disfrutar cada sorbo de café.",
                "¡Waku waku! Estoy emocionada de hablar contigo. Cada conversación es como un nuevo capítulo de anime."
            ]
        else:
            responses = [
                "¡Interesante! *sorbo de café* Déjame pensar en eso...",
                "*juega con su cabello* Esa es una pregunta profunda. Como analizar un nuevo sistema de magia en un isekai.",
                "¡Guau! Nunca había pensado en eso desde esa perspectiva. *toma notas mentalmente*",
                "Me encanta este tema. *tararea mientras piensa* Déjame ver cómo responder esto..."
            ]
        
        # Añadir nombre si lo conocemos
        response = random.choice(responses)
        if self.user_name and random.random() > 0.5:
            response = f"{self.user_name}, {response}"
        
        # Añadir algo aleatorio
        extras = [" *sorbo de café*", " ¡Waku waku!", " *recuerdo de la Academia Eden*", " hehe"]
        if random.random() > 0.3:
            response += random.choice(extras)
        
        # Guardar en historial
        self.conversation_history.append({
            "role": "user",
            "content": user_message,
            "timestamp": datetime.now().isoformat()
        })
        
        self.conversation_history.append({
            "role": "assistant",
            "content": response,
            "timestamp": datetime.now().isoformat()
        })
        
        return response

# Función de prueba
def test_ania():
    """Función de prueba para verificar que Ania funciona"""
    print("🧪 Probando personalidad de Ania...")
    
    # Crear instancia sin modelo para pruebas
    ania = AniaPersonality()
    
    # Test 1: Personalidad
    print(f"✅ Personalidad cargada: {ania.traits['identity']['name']}")
    print(f"✅ Intereses: {', '.join(ania.traits['interests']['anime'][:3])}")
    
    # Test 2: Prompt generation
    test_message = "Hola, ¿cómo estás?"
    prompt = ania.create_personality_prompt(test_message)
    print(f"✅ Prompt generado (primeras 200 chars): {prompt[:200]}...")
    
    # Test 3: Topic analysis
    topics = ania.analyze_topic("Me gusta el café y el anime")
    print(f"✅ Topics detectados: {topics}")
    
    print("🧪 Pruebas completadas exitosamente!")
    return True

if __name__ == "__main__":
    print("=" * 50)
    print("🤖 Ania Personality System - Prueba")
    print("=" * 50)
    
    # Ejecutar pruebas
    test_ania()
    
    print("\n💡 Para usar en modo demo:")
    print("python ania_demo.py")