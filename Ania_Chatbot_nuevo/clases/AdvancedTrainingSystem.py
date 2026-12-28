# clases/AdvancedTrainingSystem.py
import json
import os
import glob
import datetime
from collections import defaultdict

class AdvancedTrainingSystem:
    """Sistema de entrenamiento avanzado para carga masiva de conocimiento"""
    
    def __init__(self, config=None):
        self.config = config or {}
        self.knowledge_base = []
        self.patterns_by_category = defaultdict(list)
        self.patterns_by_tag = defaultdict(list)
        self.patterns_by_source = defaultdict(list)
        self.statistics = {
            'total_patterns': 0,
            'total_files': 0,
            'unique_tags': set(),
            'categories': set(),
            'sources': set(),
            'load_errors': 0,
            'start_time': None,
            'end_time': None
        }
        
    def load_from_directory(self, directory_path, recursive=True):
        """Carga todos los JSON de un directorio"""
        self.statistics['start_time'] = datetime.datetime.now()
        
        if not os.path.exists(directory_path):
            print(f"❌ Directorio no existe: {directory_path}")
            return 0
        
        print(f"📁 Cargando desde: {directory_path}")
        
        json_files = []
        if recursive:
            # Buscar recursivamente
            for root, dirs, files in os.walk(directory_path):
                for file in files:
                    if file.lower().endswith('.json'):
                        json_files.append(os.path.join(root, file))
        else:
            # Solo directorio actual
            for file in os.listdir(directory_path):
                if file.lower().endswith('.json'):
                    json_files.append(os.path.join(directory_path, file))
        
        total_patterns = 0
        for file_path in json_files:
            patterns = self.load_single_file(file_path)
            total_patterns += patterns
        
        self.statistics['end_time'] = datetime.datetime.now()
        self.calculate_statistics()
        
        return total_patterns
    
    def load_single_file(self, file_path):
        """Carga un archivo JSON individual"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            patterns = self.extract_patterns(data, file_path)
            self.add_patterns(patterns, file_path)
            
            return len(patterns)
            
        except json.JSONDecodeError:
            print(f"  ✗ {os.path.basename(file_path)}: JSON inválido")
            self.statistics['load_errors'] += 1
            return 0
        except Exception as e:
            print(f"  ✗ {os.path.basename(file_path)}: Error - {str(e)[:50]}")
            self.statistics['load_errors'] += 1
            return 0
    
    def extract_patterns(self, data, source_file):
        """Extrae patrones inteligentemente"""
        patterns = []
        
        if isinstance(data, list):
            # Lista de Q/A
            for item in data:
                pattern = self.create_pattern(item, source_file)
                if pattern:
                    patterns.append(pattern)
        
        elif isinstance(data, dict):
            # Diccionario estructurado
            if 'questions' in data or 'preguntas' in data:
                # Formato estructurado
                questions = data.get('questions') or data.get('preguntas') or []
                answers = data.get('answers') or data.get('respuestas') or []
                
                for i, question in enumerate(questions):
                    answer = answers[i] if i < len(answers) else ''
                    pattern = {
                        'question': str(question),
                        'answer': str(answer),
                        'tags': data.get('tags', []),
                        'category': data.get('category', 'general'),
                        'source': os.path.basename(source_file)
                    }
                    patterns.append(pattern)
            
            else:
                # Diccionario simple (key: pregunta, value: respuesta)
                for key, value in data.items():
                    pattern = {
                        'question': str(key),
                        'answer': str(value) if isinstance(value, str) else json.dumps(value),
                        'tags': [],
                        'category': 'general',
                        'source': os.path.basename(source_file)
                    }
                    patterns.append(pattern)
        
        return patterns
    
    def create_pattern(self, data, source_file):
        """Crea patrón desde cualquier estructura"""
        if isinstance(data, dict):
            # Ya es un diccionario estructurado
            pattern = {
                'question': data.get('question') or data.get('pregunta') or '',
                'answer': data.get('answer') or data.get('respuesta') or data.get('response') or '',
                'tags': data.get('tags', []),
                'category': data.get('category', 'general'),
                'source': os.path.basename(source_file),
                'metadata': {
                    'confidence': data.get('confidence', 1.0),
                    'created': data.get('created', datetime.datetime.now().isoformat()),
                    'language': data.get('language', 'es')
                }
            }
            return pattern if pattern['question'] or pattern['answer'] else None
        
        elif isinstance(data, str):
            # Texto simple
            return {
                'question': data,
                'answer': '',
                'tags': ['texto_simple'],
                'category': 'general',
                'source': os.path.basename(source_file)
            }
        
        return None
    
    def add_patterns(self, patterns, source_file):
        """Añade patrones a la base de conocimiento"""
        for pattern in patterns:
            self.knowledge_base.append(pattern)
            
            # Categorizar
            category = pattern.get('category', 'general')
            self.patterns_by_category[category].append(pattern)
            
            # Por tags
            for tag in pattern.get('tags', []):
                self.patterns_by_tag[tag].append(pattern)
                self.statistics['unique_tags'].add(tag)
            
            # Por fuente
            self.patterns_by_source[os.path.basename(source_file)].append(pattern)
            
            self.statistics['categories'].add(category)
            self.statistics['sources'].add(os.path.basename(source_file))
        
        self.statistics['total_patterns'] += len(patterns)
        self.statistics['total_files'] += 1
    
    def calculate_statistics(self):
        """Calcula estadísticas detalladas"""
        elapsed = (self.statistics['end_time'] - self.statistics['start_time']).total_seconds()
        self.statistics['load_time_seconds'] = elapsed
        self.statistics['patterns_per_second'] = self.statistics['total_patterns'] / elapsed if elapsed > 0 else 0
        self.statistics['patterns_per_file'] = self.statistics['total_patterns'] / self.statistics['total_files'] if self.statistics['total_files'] > 0 else 0
        
        # Estadísticas de tags
        tag_counts = {}
        for patterns in self.patterns_by_tag.values():
            for pattern in patterns:
                for tag in pattern.get('tags', []):
                    tag_counts[tag] = tag_counts.get(tag, 0) + 1
        
        self.statistics['tag_counts'] = tag_counts
        self.statistics['total_tags'] = len(self.statistics['unique_tags'])
    
    def get_training_data(self, max_patterns=None):
        """Obtiene datos de entrenamiento"""
        if max_patterns:
            return self.knowledge_base[:max_patterns]
        return self.knowledge_base
    
    def get_patterns_by_category(self, category):
        """Obtiene patrones por categoría"""
        return self.patterns_by_category.get(category, [])
    
    def get_patterns_by_tag(self, tag):
        """Obtiene patrones por tag"""
        return self.patterns_by_tag.get(tag, [])
    
    def search_patterns(self, query, max_results=10):
        """Busca patrones por similitud"""
        query_lower = query.lower()
        results = []
        
        for pattern in self.knowledge_base:
            score = 0
            
            # Buscar en pregunta
            question = pattern.get('question', '').lower()
            if query_lower in question:
                score += 10
            
            # Buscar en respuesta
            answer = pattern.get('answer', '').lower()
            if query_lower in answer:
                score += 5
            
            # Buscar en tags
            for tag in pattern.get('tags', []):
                if query_lower in tag.lower():
                    score += 3
            
            if score > 0:
                results.append((score, pattern))
        
        # Ordenar por score
        results.sort(key=lambda x: x[0], reverse=True)
        return [pattern for score, pattern in results[:max_results]]
    
    def export_statistics(self, filepath):
        """Exporta estadísticas a JSON"""
        stats = {
            'statistics': self.statistics,
            'categories': list(self.statistics['categories']),
            'sources': list(self.statistics['sources']),
            'top_tags': sorted(self.statistics['tag_counts'].items(), key=lambda x: x[1], reverse=True)[:20]
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(stats, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Estadísticas exportadas a: {filepath}")
    
    def __str__(self):
        """Representación en texto"""
        return (
            f"AdvancedTrainingSystem:\n"
            f"• Patrones: {self.statistics['total_patterns']:,}\n"
            f"• Archivos: {self.statistics['total_files']}\n"
            f"• Tags únicos: {self.statistics['total_tags']}\n"
            f"• Categorías: {len(self.statistics['categories'])}\n"
            f"• Tiempo carga: {self.statistics.get('load_time_seconds', 0):.2f}s\n"
            f"• Patrones/seg: {self.statistics.get('patterns_per_second', 0):.1f}"
        )