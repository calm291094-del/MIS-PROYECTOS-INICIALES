#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DocumentTrainer - Extrae patrones y respuestas de documentos
Soporta: PDF, DOC, DOCX, XLS, XLSX
"""

import os
import re
import json
from pathlib import Path
from datetime import datetime

class DocumentTrainer:
    """Procesa documentos para extraer datos de entrenamiento"""
    
    def __init__(self):
        self.training_data = []
        self.supported_extensions = ['.pdf', '.doc', '.docx', '.xls', '.xlsx']
        
    def process_document(self, file_path):
        """Procesar un documento y extraer datos"""
        result = {
            'success': False,
            'file': file_path,
            'patterns_extracted': 0,
            'error': None
        }
        
        try:
            ext = Path(file_path).suffix.lower()
            
            if ext == '.pdf':
                content = self._extract_pdf(file_path)
            elif ext in ['.doc', '.docx']:
                content = self._extract_doc(file_path)
            elif ext in ['.xls', '.xlsx']:
                content = self._extract_excel(file_path)
            else:
                result['error'] = f"Extensión no soportada: {ext}"
                return result
            
            # Extraer patrones del contenido
            patterns = self._extract_patterns_from_content(content, file_path)
            self.training_data.extend(patterns)
            
            result['success'] = True
            result['patterns_extracted'] = len(patterns)
            
        except Exception as e:
            result['error'] = str(e)
        
        return result
    
    def _extract_pdf(self, file_path):
        """Extraer texto de PDF"""
        try:
            import PyPDF2
            
            text = ""
            with open(file_path, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                for page in reader.pages:
                    text += page.extract_text() + "\n"
            
            return text
            
        except ImportError:
            # Fallback sin PyPDF2
            return self._extract_text_fallback(file_path)
        except Exception as e:
            raise Exception(f"Error leyendo PDF: {e}")
    
    def _extract_doc(self, file_path):
        """Extraer texto de DOC/DOCX"""
        try:
            if file_path.endswith('.docx'):
                from docx import Document
                doc = Document(file_path)
                return "\n".join([para.text for para in doc.paragraphs])
            else:
                # .doc antiguo - intentar como texto
                return self._extract_text_fallback(file_path)
                
        except ImportError:
            return self._extract_text_fallback(file_path)
        except Exception as e:
            raise Exception(f"Error leyendo DOC: {e}")
    
    def _extract_excel(self, file_path):
        """Extraer texto de Excel"""
        try:
            import openpyxl
            
            text = ""
            wb = openpyxl.load_workbook(file_path, data_only=True)
            
            for sheet in wb.worksheets:
                for row in sheet.iter_rows(values_only=True):
                    text += " | ".join([str(cell) if cell else "" for cell in row]) + "\n"
            
            return text
            
        except ImportError:
            return self._extract_text_fallback(file_path)
        except Exception as e:
            raise Exception(f"Error leyendo Excel: {e}")
    
    def _extract_text_fallback(self, file_path):
        """Fallback: leer como texto plano"""
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                return f.read()
        except:
            return ""
    
    def _extract_patterns_from_content(self, content, file_path):
        """Extraer patrones de pregunta-respuesta del contenido"""
        patterns = []
        
        # Patrones comunes de Q&A
        qa_patterns = [
            r'(?:pregunta|q:|question):\s*(.+?)(?:respuesta|a:|answer):\s*(.+?)(?=\n\n|$)',
            r'(\?.+?)(\n.+?)(?=\n\n|\Z)',
            r'^(.+?\?)\s*\n\s*(.+)$',
        ]
        
        # Dividir contenido en secciones
        sections = re.split(r'\n\n+', content)
        
        for i, section in enumerate(sections):
            lines = section.strip().split('\n')
            
            if len(lines) >= 2:
                # Asumir primera línea como patrón, resto como respuesta
                pattern_text = lines[0].strip()
                response_text = '\n'.join(lines[1:]).strip()
                
                if len(pattern_text) > 5 and len(response_text) > 10:
                    # Generar variaciones del patrón
                    variations = self._generate_pattern_variations(pattern_text)
                    
                    patterns.append({
                        'tag': f'doc_{Path(file_path).stem}_{i}',
                        'patterns': variations,
                        'responses': [response_text],
                        'source': file_path,
                        'created': datetime.now().isoformat()
                    })
        
        return patterns
    
    def _generate_pattern_variations(self, base_pattern):
        """Generar variaciones de un patrón base"""
        variations = [base_pattern.lower().strip()]
        
        # Variaciones comunes
        if '?' in base_pattern:
            variations.append(base_pattern.replace('?', '').strip().lower())
            variations.append(base_pattern.replace('¿', '').replace('?', '').strip().lower())
        
        # Variaciones de saludo
        if any(word in base_pattern.lower() for word in ['hola', 'buenos', 'buenas']):
            variations.extend(['hola', 'holis', 'hi', 'hey', 'buenas'])
        
        # Variaciones de agradecimiento
        if any(word in base_pattern.lower() for word in ['gracias', 'thank']):
            variations.extend(['gracias', 'grax', 'thx', 'ty', 'muchas gracias'])
        
        return list(set(variations))
    
    def get_training_data(self):
        """Obtener todos los datos de entrenamiento extraídos"""
        return {
            'total_documents': len(set(p['source'] for p in self.training_data)),
            'total_patterns': len(self.training_data),
            'patterns': self.training_data,
            'exported_at': datetime.now().isoformat()
        }
    
    def export_to_json(self, output_path):
        """Exportar datos extraídos a JSON"""
        data = self.get_training_data()
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        return output_path
    
    def merge_with_chat_system(self, chat_system):
        """Fusionar datos extraídos con ChatSystem"""
        merged_count = 0
        
        for pattern_data in self.training_data:
            try:
                chat_system.add_custom_response(
                    pattern_data['tag'],
                    pattern_data['patterns'],
                    pattern_data['responses']
                )
                merged_count += 1
            except:
                pass
        
        return merged_count