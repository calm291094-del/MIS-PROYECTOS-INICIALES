# Archivo: clases/__init__.py
# Exporta todas las clases para facilitar importación
# VERSIÓN CORREGIDA Y OPTIMIZADA

__all__ = [
    # Módulos principales
    'MathProcessor',
    'AdvancedNLPProcessor',
    'AdvancedTextNormalizer',
    'TrainingDataGenerator',
    'JsonKnowledgeLoader',
    'IntelligentResponseFinder',
    'MobileMemorySystem',
    'UltraAdvancedAniaChatbot',
    'AdvancedContextManager',
    'ContextualResponseGenerator',
    'ReminderSystem',
    'TaskManager',
    
    # Módulos adicionales
    'EnhancedChatbot',
    'KnowledgeOptimizer',
    'ResponseCache',
    'AdvancedTrainingSystem',
    
    # Nuevos módulos
    'JsonLoader',
    'ChatbotTrainer'
]

print("✅ Iniciando carga de módulos de clases...")

# ============================
# IMPORTACIONES PRINCIPALES
# ============================

# 1. MathProcessor
try:
    from .MathProcessor import MathProcessor
    print(f"  ✓ MathProcessor cargado")
except ImportError as e:
    print(f"  ✗ MathProcessor: Error - {e}")
    MathProcessor = None
except Exception as e:
    print(f"  ⚠ MathProcessor: Error inesperado - {e}")
    MathProcessor = None

# 2. AdvancedNLPProcessor
try:
    from .AdvancedNLPProcessor import AdvancedNLPProcessor
    print(f"  ✓ AdvancedNLPProcessor cargado")
except ImportError as e:
    print(f"  ✗ AdvancedNLPProcessor: Error - {e}")
    AdvancedNLPProcessor = None
except Exception as e:
    print(f"  ⚠ AdvancedNLPProcessor: Error inesperado - {e}")
    AdvancedNLPProcessor = None

# 3. AdvancedTextNormalizer
try:
    from .AdvancedTextNormalizer import AdvancedTextNormalizer
    print(f"  ✓ AdvancedTextNormalizer cargado")
except ImportError as e:
    print(f"  ✗ AdvancedTextNormalizer: Error - {e}")
    AdvancedTextNormalizer = None
except Exception as e:
    print(f"  ⚠ AdvancedTextNormalizer: Error inesperado - {e}")
    AdvancedTextNormalizer = None

# 4. TrainingDataGenerator
try:
    from .TrainingDataGenerator import TrainingDataGenerator
    print(f"  ✓ TrainingDataGenerator cargado")
except ImportError as e:
    print(f"  ✗ TrainingDataGenerator: Error - {e}")
    TrainingDataGenerator = None
except Exception as e:
    print(f"  ⚠ TrainingDataGenerator: Error inesperado - {e}")
    TrainingDataGenerator = None

# 5. JsonKnowledgeLoader
try:
    from .JsonKnowledgeLoader import JsonKnowledgeLoader
    print(f"  ✓ JsonKnowledgeLoader cargado")
except ImportError as e:
    print(f"  ✗ JsonKnowledgeLoader: Error - {e}")
    JsonKnowledgeLoader = None
except Exception as e:
    print(f"  ⚠ JsonKnowledgeLoader: Error inesperado - {e}")
    JsonKnowledgeLoader = None

# 6. IntelligentResponseFinder
try:
    from .IntelligentResponseFinder import IntelligentResponseFinder
    print(f"  ✓ IntelligentResponseFinder cargado")
except ImportError as e:
    print(f"  ✗ IntelligentResponseFinder: Error - {e}")
    IntelligentResponseFinder = None
except Exception as e:
    print(f"  ⚠ IntelligentResponseFinder: Error inesperado - {e}")
    IntelligentResponseFinder = None

# 7. MobileMemorySystem
try:
    from .MobileMemorySystem import MobileMemorySystem
    print(f"  ✓ MobileMemorySystem cargado")
except ImportError as e:
    print(f"  ✗ MobileMemorySystem: Error - {e}")
    MobileMemorySystem = None
except Exception as e:
    print(f"  ⚠ MobileMemorySystem: Error inesperado - {e}")
    MobileMemorySystem = None

# 8. UltraAdvancedAniaChatbot
# En la sección de importaciones de clases/__init__.py
try:
    from .UltraAdvancedAniaChatbot import UltraAdvancedAniaChatbot
    print(f"  ✓ UltraAdvancedAniaChatbot cargado")
except ImportError as e:
    print(f"  ✗ UltraAdvancedAniaChatbot: Error - {e}")
    # Crear clase de respaldo
    class UltraAdvancedAniaChatbot:
        def __init__(self, update_callback=None, knowledge_base=None):
            self.knowledge = knowledge_base or []
            self.update_callback = update_callback
            
        def get_response(self, user_input):
            return "Chatbot en modo básico. Conocimiento cargado: {} patrones".format(len(self.knowledge))

# 9. AdvancedContextManager
try:
    from .AdvancedContextManager import AdvancedContextManager
    print(f"  ✓ AdvancedContextManager cargado")
except ImportError as e:
    print(f"  ✗ AdvancedContextManager: Error - {e}")
    AdvancedContextManager = None
except Exception as e:
    print(f"  ⚠ AdvancedContextManager: Error inesperado - {e}")
    AdvancedContextManager = None

# 10. ContextualResponseGenerator
try:
    from .ContextualResponseGenerator import ContextualResponseGenerator
    print(f"  ✓ ContextualResponseGenerator cargado")
except ImportError as e:
    print(f"  ✗ ContextualResponseGenerator: Error - {e}")
    ContextualResponseGenerator = None
except Exception as e:
    print(f"  ⚠ ContextualResponseGenerator: Error inesperado - {e}")
    ContextualResponseGenerator = None

# 11. ReminderSystem
try:
    from .ReminderSystem import ReminderSystem
    print(f"  ✓ ReminderSystem cargado")
except ImportError as e:
    print(f"  ✗ ReminderSystem: Error - {e}")
    ReminderSystem = None
except Exception as e:
    print(f"  ⚠ ReminderSystem: Error inesperado - {e}")
    ReminderSystem = None

# 12. TaskManager
try:
    from .TaskManager import TaskManager
    print(f"  ✓ TaskManager cargado")
except ImportError as e:
    print(f"  ✗ TaskManager: Error - {e}")
    TaskManager = None
except Exception as e:
    print(f"  ⚠ TaskManager: Error inesperado - {e}")
    TaskManager = None

# ============================
# MÓDULOS ADICIONALES (opcionales)
# ============================

# 13. EnhancedChatbot
try:
    from .EnhancedChatbot import EnhancedChatbot
    print(f"  ✓ EnhancedChatbot cargado")
except ImportError as e:
    print(f"  ⚠ EnhancedChatbot: Opcional no disponible - {e}")
    EnhancedChatbot = None
except Exception as e:
    print(f"  ⚠ EnhancedChatbot: Error inesperado - {e}")
    EnhancedChatbot = None

# 14. KnowledgeOptimizer
try:
    from .KnowledgeOptimizer import KnowledgeOptimizer
    print(f"  ✓ KnowledgeOptimizer cargado")
except ImportError as e:
    print(f"  ⚠ KnowledgeOptimizer: Opcional no disponible - {e}")
    KnowledgeOptimizer = None
except Exception as e:
    print(f"  ⚠ KnowledgeOptimizer: Error inesperado - {e}")
    KnowledgeOptimizer = None

# 15. ResponseCache
try:
    from .ResponseCache import ResponseCache
    print(f"  ✓ ResponseCache cargado")
except ImportError as e:
    print(f"  ⚠ ResponseCache: Opcional no disponible - {e}")
    ResponseCache = None
except Exception as e:
    print(f"  ⚠ ResponseCache: Error inesperado - {e}")
    ResponseCache = None

# 16. AdvancedTrainingSystem
try:
    from .AdvancedTrainingSystem import AdvancedTrainingSystem
    print(f"  ✓ AdvancedTrainingSystem cargado")
except ImportError as e:
    print(f"  ⚠ AdvancedTrainingSystem: Opcional no disponible - {e}")
    AdvancedTrainingSystem = None
except Exception as e:
    print(f"  ⚠ AdvancedTrainingSystem: Error inesperado - {e}")
    AdvancedTrainingSystem = None

# ============================
# NUEVOS MÓDULOS (basados en tu código)
# ============================

# 17. JsonLoader (del código que me compartiste)
try:
    # Intentar importar del archivo separado
    from .JsonLoader import JsonLoader
    print(f"  ✓ JsonLoader cargado desde archivo separado")
except ImportError:
    try:
        # Si no existe archivo separado, definirlo aquí como fallback
        print(f"  ⚠ JsonLoader: Creando clase de respaldo...")
        
        import json
        import os
        import glob
        import re
        from collections import defaultdict
        from datetime import datetime
        
        class JsonLoader:
            """Clase mejorada para cargar y procesar archivos JSON"""
            
            def __init__(self, search_paths=None):
                self.search_paths = search_paths or [
                    ".",
                    "knowledge",
                    "data",
                    "json",
                    "conocimiento",
                    "clases",
                    "knowledge_base"
                ]
                self.loaded_files = []
                self.stats = {
                    'total_files': 0,
                    'total_entries': 0,
                    'total_patterns': 0,
                    'total_questions': 0,
                    'total_responses': 0,
                    'unique_tags': set(),
                    'tags_by_category': defaultdict(int),
                    'knowledge_base': [],
                    'files_loaded': []
                }
            
            def find_json_files(self):
                """Busca archivos JSON en todas las rutas configuradas"""
                json_files = []
                
                for path in self.search_paths:
                    if os.path.exists(path):
                        # Buscar recursivamente
                        for root_dir, dirs, files in os.walk(path):
                            for file in files:
                                if file.lower().endswith('.json'):
                                    full_path = os.path.join(root_dir, file)
                                    if full_path not in json_files:
                                        json_files.append(full_path)
                
                # También buscar en directorio actual
                for file in glob.glob("*.json"):
                    if file not in json_files:
                        json_files.append(file)
                
                return json_files
            
            def load_all_json(self):
                """Carga y procesa todos los archivos JSON encontrados"""
                json_files = self.find_json_files()
                
                print(f"🔍 Encontrados {len(json_files)} archivos JSON")
                
                for file_path in json_files:
                    self.load_single_json(file_path)
                
                self.update_statistics()
                return self.stats
            
            def load_single_json(self, file_path):
                """Carga y procesa un solo archivo JSON"""
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                    
                    file_info = {
                        'path': file_path,
                        'name': os.path.basename(file_path),
                        'size': os.path.getsize(file_path),
                        'patterns': 0,
                        'questions': 0,
                        'responses': 0,
                        'last_modified': datetime.fromtimestamp(os.path.getmtime(file_path)).strftime('%Y-%m-%d %H:%M')
                    }
                    
                    patterns_added = 0
                    questions_added = 0
                    responses_added = 0
                    
                    if isinstance(data, list):
                        for item in data:
                            if isinstance(item, dict):
                                pattern = self.extract_pattern(item, file_path)
                                if pattern:
                                    self.stats['knowledge_base'].append(pattern)
                                    patterns_added += 1
                                    questions_added += 1
                                    responses_added += 1
                    
                    elif isinstance(data, dict):
                        # Procesar diccionario
                        for key, value in data.items():
                            if isinstance(value, dict):
                                pattern = self.extract_pattern(value, file_path, key)
                            elif isinstance(value, str):
                                pattern = {
                                    'question': str(key),
                                    'answer': str(value),
                                    'tags': [],
                                    'source': os.path.basename(file_path)
                                }
                            
                            if pattern:
                                self.stats['knowledge_base'].append(pattern)
                                patterns_added += 1
                                questions_added += 1
                                responses_added += 1
                    
                    # Actualizar información del archivo
                    file_info['patterns'] = patterns_added
                    file_info['questions'] = questions_added
                    file_info['responses'] = responses_added
                    
                    self.stats['files_loaded'].append(file_info)
                    self.stats['total_files'] += 1
                    self.stats['total_entries'] += len(data) if isinstance(data, (list, dict)) else 1
                    
                    print(f"  ✅ {file_info['name']}: {patterns_added} patrones")
                    
                except Exception as e:
                    print(f"  ❌ Error cargando {os.path.basename(file_path)}: {e}")
            
            def extract_pattern(self, item, file_path, key=None):
                """Extrae un patrón de pregunta-respuesta del item"""
                question = item.get('question') or item.get('pregunta') or key or ''
                answer = item.get('answer') or item.get('respuesta') or item.get('response') or ''
                
                if question and answer:
                    tags = item.get('tags', [])
                    if isinstance(tags, str):
                        tags = [tags]
                    
                    pattern = {
                        'question': str(question),
                        'answer': str(answer),
                        'tags': [str(tag).strip().lower() for tag in tags if tag],
                        'source': os.path.basename(file_path),
                        'metadata': {
                            'category': item.get('category'),
                            'difficulty': item.get('difficulty'),
                            'language': item.get('language', 'es')
                        }
                    }
                    
                    # Actualizar estadísticas de tags
                    for tag in pattern['tags']:
                        if tag:
                            self.stats['unique_tags'].add(tag)
                            self.stats['tags_by_category'][tag] += 1
                    
                    return pattern
                
                return None
            
            def update_statistics(self):
                """Actualiza estadísticas generales"""
                self.stats['total_patterns'] = len(self.stats['knowledge_base'])
                self.stats['total_questions'] = sum(f['questions'] for f in self.stats['files_loaded'])
                self.stats['total_responses'] = sum(f['responses'] for f in self.stats['files_loaded'])
            
            def get_knowledge_base(self):
                """Devuelve la base de conocimiento cargada"""
                return self.stats['knowledge_base']
            
            def get_statistics(self):
                """Devuelve estadísticas detalladas"""
                return {
                    'archivos': self.stats['total_files'],
                    'patrones': self.stats['total_patterns'],
                    'preguntas': self.stats['total_questions'],
                    'respuestas': self.stats['total_responses'],
                    'tags_unicos': len(self.stats['unique_tags']),
                    'archivos_cargados': self.stats['files_loaded'],
                    'conocimiento_total': len(self.stats['knowledge_base'])
                }
            
            def search_in_knowledge(self, query, threshold=2):
                """Busca en la base de conocimiento"""
                query_lower = query.lower()
                query_words = set(query_lower.split())
                
                results = []
                
                for pattern in self.stats['knowledge_base']:
                    question_lower = pattern['question'].lower()
                    question_words = set(question_lower.split())
                    
                    # Calcular coincidencia
                    common_words = query_words.intersection(question_words)
                    if len(common_words) >= threshold:
                        score = len(common_words) / len(query_words) if query_words else 0
                        results.append({
                            'pattern': pattern,
                            'score': score,
                            'common_words': len(common_words)
                        })
                
                # Ordenar por score
                results.sort(key=lambda x: x['score'], reverse=True)
                
                return results[:5]  # Devolver top 5 resultados
        
        print(f"  ✓ JsonLoader creado como clase de respaldo")
    except Exception as e:
        print(f"  ✗ JsonLoader: Error crítico - {e}")
        JsonLoader = None
except Exception as e:
    print(f"  ✗ JsonLoader: Error inesperado - {e}")
    JsonLoader = None

# 18. ChatbotTrainer (si existe)
try:
    from .ChatbotTrainer import ChatbotTrainer
    print(f"  ✓ ChatbotTrainer cargado")
except ImportError as e:
    print(f"  ⚠ ChatbotTrainer: Opcional no disponible - {e}")
    
    # Crear clase básica de respaldo si no existe
    try:
        class ChatbotTrainer:
            """Entrenador básico de chatbot para respaldo"""
            
            def __init__(self):
                self.trained = False
                self.patterns = []
            
            def train_from_json(self, json_data):
                """Entrena con datos JSON básicos"""
                try:
                    if isinstance(json_data, list):
                        for item in json_data:
                            if isinstance(item, dict):
                                question = item.get('question') or item.get('pregunta')
                                answer = item.get('answer') or item.get('respuesta')
                                if question and answer:
                                    self.patterns.append({
                                        'question': question.lower(),
                                        'answer': answer
                                    })
                    self.trained = True
                    return len(self.patterns)
                except Exception as e:
                    print(f"Error en entrenamiento: {e}")
                    return 0
            
            def get_response(self, user_input):
                """Obtiene respuesta básica"""
                if not self.trained:
                    return "Chatbot no entrenado aún"
                
                user_input_lower = user_input.lower()
                for pattern in self.patterns:
                    if pattern['question'] in user_input_lower:
                        return pattern['answer']
                
                return "No tengo una respuesta para eso. ¿Podrías reformular?"
        
        print(f"  ✓ ChatbotTrainer creado como clase básica de respaldo")
    except Exception as e:
        print(f"  ✗ ChatbotTrainer: Error creando respaldo - {e}")
        ChatbotTrainer = None
except Exception as e:
    print(f"  ✗ ChatbotTrainer: Error inesperado - {e}")
    ChatbotTrainer = None

# ============================
# FUNCIONES DE UTILIDAD
# ============================

def get_available_classes():
    """Devuelve lista de clases disponibles"""
    available = []
    for class_name in __all__:
        if globals().get(class_name) is not None:
            available.append(class_name)
    return available

def get_class(class_name):
    """Obtiene una clase por nombre"""
    return globals().get(class_name)

def print_summary():
    """Imprime resumen de clases cargadas"""
    available = get_available_classes()
    total = len(__all__)
    loaded = len(available)
    
    print("\n" + "="*60)
    print("📊 RESUMEN DE MÓDULOS CARGADOS")
    print("="*60)
    print(f"Total definidos: {total}")
    print(f"Cargados exitosamente: {loaded}")
    print(f"No disponibles: {total - loaded}")
    print("-"*60)
    
    if available:
        print("✅ Clases disponibles:")
        for i, cls in enumerate(available, 1):
            print(f"  {i:2d}. {cls}")
    
    # Verificar clases críticas
    critical_classes = ['MathProcessor', 'AdvancedNLPProcessor', 'JsonLoader']
    missing_critical = [cls for cls in critical_classes if cls not in available]
    
    if missing_critical:
        print(f"\n⚠  Clases CRÍTICAS faltantes:")
        for cls in missing_critical:
            print(f"  ✗ {cls}")
    
    print("="*60)
    return loaded, total

# ============================
# INICIALIZACIÓN FINAL
# ============================

# Ejecutar resumen
loaded_count, total_count = print_summary()

if loaded_count >= total_count * 0.7:  # Al menos 70% cargado
    print("✅ Sistema de clases listo para usar")
else:
    print("⚠  Advertencia: Algunas clases importantes no se cargaron")
    print("   El sistema funcionará en modo básico")

print(f"\n🎯 Clases exportadas: {__all__}")

# Configuración para importaciones fáciles
__version__ = "2.0.0"
__author__ = "Sistema π"
__description__ = "Módulos de clases para Ania Chatbot π"