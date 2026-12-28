#!/usr/bin/env python3
"""
JSON Syntax Validator - Analizador de archivos JSON para Ania Chatbot
Script independiente para detectar errores en archivos JSON de knowledge_base
"""

import os
import json
import sys
import traceback
from pathlib import Path
from typing import Dict, List, Tuple, Optional
import re

class JSONSyntaxValidator:
    """Validador de sintaxis JSON para archivos de conocimiento"""
    
    def __init__(self, base_path: str = "knowledge_base"):
        self.base_path = Path(base_path)
        self.errors = []
        self.warnings = []
        self.valid_files = 0
        self.total_files = 0
        
    def scan_directory(self) -> List[Path]:
        """Escanea recursivamente la carpeta en busca de archivos JSON"""
        json_files = []
        
        if not self.base_path.exists():
            print(f"❌ La carpeta '{self.base_path}' no existe.")
            return json_files
        
        print(f"🔍 Escaneando '{self.base_path}'...")
        
        # Patrones para archivos JSON
        patterns = ["*.json", "*.JSON"]
        
        for pattern in patterns:
            for file_path in self.base_path.rglob(pattern):
                if file_path.is_file():
                    json_files.append(file_path)
        
        # También buscar en subdirectorios inmediatos
        for item in self.base_path.iterdir():
            if item.is_dir():
                for pattern in patterns:
                    for file_path in item.rglob(pattern):
                        if file_path.is_file():
                            json_files.append(file_path)
        
        # Eliminar duplicados
        json_files = list(set(json_files))
        json_files.sort()
        
        print(f"📂 Encontrados {len(json_files)} archivos JSON")
        return json_files
    
    def validate_json_file(self, file_path: Path) -> Tuple[bool, Optional[str], List[str]]:
        """
        Valida un archivo JSON y devuelve:
        - Éxito (bool)
        - Mensaje de error (str o None)
        - Líneas problemáticas (List[str])
        """
        lines_problems = []
        error_message = None
        
        try:
            # 1. Leer el archivo completo
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            if not content.strip():
                return False, "Archivo vacío", ["El archivo no contiene contenido"]
            
            # 2. Intentar parsear como JSON
            try:
                data = json.loads(content)
            except json.JSONDecodeError as e:
                # Obtener información detallada del error
                error_message = f"Error de sintaxis JSON: {str(e)}"
                
                # Extraer información específica del error
                line_no = e.lineno
                col_no = e.colno
                
                # Leer líneas del archivo para contexto
                with open(file_path, 'r', encoding='utf-8') as f:
                    lines = f.readlines()
                
                # Asegurar que el número de línea sea válido
                if 0 <= line_no - 1 < len(lines):
                    problematic_line = lines[line_no - 1].rstrip()
                    
                    # Encontrar líneas alrededor para contexto
                    start_line = max(0, line_no - 3)
                    end_line = min(len(lines), line_no + 2)
                    
                    context_lines = []
                    for i in range(start_line, end_line):
                        prefix = ">>> " if i == line_no - 1 else "    "
                        context_lines.append(f"{prefix}Línea {i+1}: {lines[i].rstrip()}")
                    
                    lines_problems.extend(context_lines)
                    
                    # Añadir marcador de posición del error
                    if col_no > 0 and col_no <= len(problematic_line):
                        marker = " " * (col_no - 1) + "^"
                        lines_problems.append(f"    {' ' * (len(str(line_no)) + 9)}{marker}")
                
                return False, error_message, lines_problems
            
            # 3. Validar estructura básica (si tiene el formato esperado)
            structure_errors = self._validate_json_structure(data, file_path)
            if structure_errors:
                lines_problems.extend(structure_errors)
                return False, "Error en estructura del JSON", lines_problems
            
            # 4. Verificar codificación de caracteres
            encoding_issues = self._check_encoding_issues(content, file_path)
            if encoding_issues:
                self.warnings.append({
                    'file': str(file_path),
                    'warning': "Posibles problemas de codificación",
                    'details': encoding_issues
                })
            
            return True, None, []
            
        except UnicodeDecodeError as e:
            error_message = f"Error de codificación: {str(e)}"
            lines_problems.append(f"El archivo no está en UTF-8 válido")
            return False, error_message, lines_problems
            
        except Exception as e:
            error_message = f"Error inesperado: {type(e).__name__}: {str(e)}"
            lines_problems.append(f"Excepción: {traceback.format_exc()}")
            return False, error_message, lines_problems
    
    def _validate_json_structure(self, data: dict, file_path: Path) -> List[str]:
        """Valida la estructura del JSON para el formato esperado del chatbot"""
        issues = []
        
        # Verificar estructura común de archivos de conocimiento
        if isinstance(data, dict):
            # Estructura 1: Archivo de entrenamiento con "entrenar"
            if "entrenar" in data:
                if not isinstance(data["entrenar"], list):
                    issues.append("❌ 'entrenar' debe ser una lista")
                else:
                    for i, item in enumerate(data["entrenar"]):
                        if not isinstance(item, dict):
                            issues.append(f"❌ Item {i} en 'entrenar' no es un diccionario")
                        else:
                            # Verificar campos obligatorios
                            if "tag" not in item:
                                issues.append(f"❌ Item {i} no tiene campo 'tag'")
                            if "patterns" not in item:
                                issues.append(f"❌ Item {i} no tiene campo 'patterns'")
                            elif not isinstance(item["patterns"], list):
                                issues.append(f"❌ 'patterns' en item {i} no es una lista")
                            if "responses" not in item:
                                issues.append(f"❌ Item {i} no tiene campo 'responses'")
                            elif not isinstance(item["responses"], list):
                                issues.append(f"❌ 'responses' en item {i} no es una lista")
            
            # Estructura 2: FAQs
            elif "faqs" in data:
                if not isinstance(data["faqs"], list):
                    issues.append("❌ 'faqs' debe ser una lista")
            
            # Estructura 3: Conversaciones
            elif "conversaciones" in data:
                if not isinstance(data["conversaciones"], list):
                    issues.append("❌ 'conversaciones' debe ser una lista")
            
            # Estructura 4: Intenciones
            elif "intenciones" in data:
                if not isinstance(data["intenciones"], list):
                    issues.append("❌ 'intenciones' debe ser una lista")
            
            # Estructura 5: Lista simple
            elif isinstance(data, list):
                # Es una lista de items
                for i, item in enumerate(data):
                    if not isinstance(item, dict):
                        issues.append(f"❌ Item {i} en la lista raíz no es un diccionario")
        
        return issues
    
    def _check_encoding_issues(self, content: str, file_path: Path) -> List[str]:
        """Verifica problemas comunes de codificación"""
        issues = []
        
        # Verificar caracteres de control no deseados
        control_chars = re.findall(r'[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]', content)
        if control_chars:
            issues.append(f"Encontrados {len(control_chars)} caracteres de control no imprimibles")
        
        # Verificar secuencias Unicode mal formadas
        try:
            content.encode('utf-8').decode('utf-8')
        except UnicodeError as e:
            issues.append(f"Secuencia Unicode mal formada: {str(e)}")
        
        # Verificar BOM (Byte Order Mark)
        if content.startswith('\ufeff'):
            issues.append("El archivo contiene BOM (Byte Order Mark)")
        
        # Verificar caracteres no latinos problemáticos
        suspicious_chars = re.findall(r'[^\x00-\x7F\u00C0-\u00FF\u0100-\u017F\u0180-\u024F]', content)
        if suspicious_chars and len(suspicious_chars) > 10:
            issues.append(f"Muchos caracteres no latinos ({len(suspicious_chars)} encontrados)")
        
        return issues
    
    def analyze_all_files(self) -> Dict:
        """Analiza todos los archivos JSON encontrados"""
        json_files = self.scan_directory()
        self.total_files = len(json_files)
        
        print(f"\n{'='*60}")
        print("ANÁLISIS DE ARCHIVOS JSON")
        print(f"{'='*60}")
        
        for i, file_path in enumerate(json_files, 1):
            print(f"\n[{i}/{len(json_files)}] Analizando: {file_path.relative_to(self.base_path.parent)}")
            
            success, error_msg, lines = self.validate_json_file(file_path)
            
            if success:
                print(f"   ✅ VÁLIDO")
                self.valid_files += 1
            else:
                print(f"   ❌ ERROR: {error_msg}")
                self.errors.append({
                    'file': str(file_path),
                    'error': error_msg,
                    'lines': lines,
                    'relative_path': str(file_path.relative_to(self.base_path.parent))
                })
                
                # Mostrar detalles del error
                if lines:
                    print(f"   📝 Detalles:")
                    for line in lines[:10]:  # Mostrar máximo 10 líneas
                        print(f"      {line}")
                    if len(lines) > 10:
                        print(f"      ... y {len(lines) - 10} líneas más")
        
        return self._generate_report()
    
    def _generate_report(self) -> Dict:
        """Genera un reporte completo del análisis"""
        report = {
            'summary': {
                'total_files': self.total_files,
                'valid_files': self.valid_files,
                'invalid_files': len(self.errors),
                'warnings': len(self.warnings),
                'success_rate': (self.valid_files / self.total_files * 100) if self.total_files > 0 else 0
            },
            'errors': self.errors,
            'warnings': self.warnings,
            'recommendations': self._generate_recommendations()
        }
        
        return report
    
    def _generate_recommendations(self) -> List[str]:
        """Genera recomendaciones basadas en los errores encontrados"""
        recommendations = []
        
        if not self.errors:
            recommendations.append("🎉 ¡Todos los archivos JSON son válidos!")
            return recommendations
        
        # Agrupar errores por tipo
        error_types = {}
        for error in self.errors:
            error_type = error['error'].split(':')[0] if ':' in error['error'] else error['error']
            if error_type not in error_types:
                error_types[error_type] = []
            error_types[error_type].append(error['relative_path'])
        
        # Generar recomendaciones específicas
        for error_type, files in error_types.items():
            if "Error de sintaxis JSON" in error_type:
                recommendations.append(f"🔧 Corregir sintaxis JSON en {len(files)} archivo(s):")
                for file in files[:3]:  # Mostrar máximo 3
                    recommendations.append(f"   - {file}")
                if len(files) > 3:
                    recommendations.append(f"   ... y {len(files) - 3} más")
                recommendations.append("   Usar un validador JSON online o editor con resaltado de sintaxis")
            
            elif "Error de codificación" in error_type:
                recommendations.append(f"🔠 Problemas de codificación en {len(files)} archivo(s)")
                recommendations.append("   Asegurar que los archivos estén en UTF-8 sin BOM")
                recommendations.append("   Usar: `iconv -f ISO-8859-1 -t UTF-8 archivo.json > archivo_utf8.json`")
            
            elif "Archivo vacío" in error_type:
                recommendations.append(f"📄 Archivos vacíos: {len(files)}")
                recommendations.append("   Eliminar o completar estos archivos")
        
        # Recomendaciones generales
        recommendations.append("\n📋 RECOMENDACIONES GENERALES:")
        recommendations.append("1. Usar un editor con validación JSON (VS Code, Notepad++, Sublime Text)")
        recommendations.append("2. Validar cada archivo en https://jsonlint.com/")
        recommendations.append("3. Mantener estructura consistente en todos los archivos")
        recommendations.append("4. Usar UTF-8 sin BOM para todos los archivos")
        recommendations.append("5. Hacer backup antes de modificar archivos")
        
        return recommendations
    
    def print_report(self, report: Dict):
        """Imprime el reporte de forma legible"""
        print(f"\n{'='*60}")
        print("REPORTE COMPLETO DEL ANÁLISIS")
        print(f"{'='*60}")
        
        summary = report['summary']
        print(f"\n📊 RESUMEN ESTADÍSTICO:")
        print(f"   Total de archivos: {summary['total_files']}")
        print(f"   Archivos válidos: {summary['valid_files']} ✅")
        print(f"   Archivos con errores: {summary['invalid_files']} ❌")
        print(f"   Advertencias: {summary['warnings']} ⚠️")
        print(f"   Tasa de éxito: {summary['success_rate']:.1f}%")
        
        if report['errors']:
            print(f"\n❌ ERRORES ENCONTRADOS ({len(report['errors'])}):")
            for i, error in enumerate(report['errors'], 1):
                print(f"\n   {i}. ARCHIVO: {error['relative_path']}")
                print(f"      ERROR: {error['error']}")
                
                # Mostrar primeras líneas de contexto
                if error['lines']:
                    print(f"      CONTEXTO:")
                    for line in error['lines'][:5]:  # Mostrar máximo 5 líneas
                        print(f"        {line}")
                    if len(error['lines']) > 5:
                        print(f"        ... (mostrando 5 de {len(error['lines())} líneas)")
        
        if report['warnings']:
            print(f"\n⚠️ ADVERTENCIAS ({len(report['warnings'])}):")
            for warning in report['warnings']:
                print(f"   • {warning['file']}: {warning['warning']}")
        
        if report['recommendations']:
            print(f"\n💡 RECOMENDACIONES:")
            for rec in report['recommendations']:
                print(f"   {rec}")
        
        print(f"\n{'='*60}")
        
        # Guardar reporte en archivo
        self._save_report_to_file(report)
    
    def _save_report_to_file(self, report: Dict):
        """Guarda el reporte en un archivo de texto"""
        timestamp = Path(__file__).stem
        report_file = f"json_validation_report_{timestamp}.txt"
        
        try:
            with open(report_file, 'w', encoding='utf-8') as f:
                f.write("="*60 + "\n")
                f.write("REPORTE DE VALIDACIÓN JSON\n")
                f.write("="*60 + "\n\n")
                
                # Resumen
                summary = report['summary']
                f.write("📊 RESUMEN ESTADÍSTICO:\n")
                f.write(f"   Total de archivos: {summary['total_files']}\n")
                f.write(f"   Archivos válidos: {summary['valid_files']} ✅\n")
                f.write(f"   Archivos con errores: {summary['invalid_files']} ❌\n")
                f.write(f"   Advertencias: {summary['warnings']} ⚠️\n")
                f.write(f"   Tasa de éxito: {summary['success_rate']:.1f}%\n\n")
                
                # Errores detallados
                if report['errors']:
                    f.write("❌ ERRORES DETALLADOS:\n")
                    for error in report['errors']:
                        f.write(f"\n{'='*40}\n")
                        f.write(f"ARCHIVO: {error['relative_path']}\n")
                        f.write(f"ERROR: {error['error']}\n")
                        f.write(f"\nCONTEXTO:\n")
                        for line in error['lines']:
                            f.write(f"{line}\n")
                
                # Recomendaciones
                if report['recommendations']:
                    f.write("\n💡 RECOMENDACIONES:\n")
                    for rec in report['recommendations']:
                        f.write(f"{rec}\n")
                
                f.write("\n" + "="*60 + "\n")
                f.write("Reporte generado automáticamente por JSON Syntax Validator\n")
                f.write("="*60 + "\n")
            
            print(f"📄 Reporte guardado en: {report_file}")
            
        except Exception as e:
            print(f"⚠️ No se pudo guardar el reporte: {e}")

def find_knowledge_base_folders() -> List[Path]:
    """Busca carpetas knowledge_base en ubicaciones comunes"""
    possible_paths = [
        Path("knowledge_base"),
        Path(".") / "knowledge_base",
        Path("..") / "knowledge_base",
        Path.home() / "knowledge_base",
        Path("/storage/emulated/0/knowledge_base"),
        Path("/storage/emulated/0/Download/knowledge_base"),
        Path("/sdcard/knowledge_base"),
        Path("/storage/4C39-ACE8/PruebaCHATBOT1/knowledge_base"),
    ]
    
    found_paths = []
    for path in possible_paths:
        if path.exists() and path.is_dir():
            found_paths.append(path)
    
    return found_paths

def main():
    """Función principal"""
    print("="*60)
    print("JSON SYNTAX VALIDATOR - Ania Chatbot")
    print("Analizador de archivos JSON para knowledge_base")
    print("="*60)
    
    # Buscar carpetas knowledge_base
    print("\n🔍 Buscando carpetas 'knowledge_base'...")
    kb_folders = find_knowledge_base_folders()
    
    if not kb_folders:
        print("❌ No se encontró ninguna carpeta 'knowledge_base'")
        print("\n💡 Crea una carpeta llamada 'knowledge_base' o especifica la ruta:")
        print("   python json_validator.py /ruta/a/tu/knowledge_base")
        return
    
    print(f"✅ Encontradas {len(kb_folders)} carpeta(s):")
    for i, folder in enumerate(kb_folders, 1):
        print(f"   {i}. {folder.absolute()}")
    
    # Si hay múltiples carpetas, preguntar cuál usar
    selected_folder = kb_folders[0]
    if len(kb_folders) > 1:
        try:
            choice = int(input(f"\n📁 Selecciona carpeta (1-{len(kb_folders)}): ")) - 1
            if 0 <= choice < len(kb_folders):
                selected_folder = kb_folders[choice]
            else:
                print("⚠️ Selección inválida, usando la primera carpeta")
        except:
            print("⚠️ Entrada inválida, usando la primera carpeta")
    
    # Si se proporciona argumento, usarlo
    if len(sys.argv) > 1:
        custom_path = Path(sys.argv[1])
        if custom_path.exists():
            selected_folder = custom_path
            print(f"\n📁 Usando ruta personalizada: {selected_folder}")
        else:
            print(f"\n⚠️ La ruta '{custom_path}' no existe, usando: {selected_folder}")
    
    print(f"\n📂 Analizando: {selected_folder.absolute()}")
    
    # Crear validador y ejecutar análisis
    validator = JSONSyntaxValidator(selected_folder)
    report = validator.analyze_all_files()
    
    # Mostrar reporte
    validator.print_report(report)
    
    # Sugerir siguiente acción
    print("\n🎯 SIGUIENTES PASOS:")
    if report['summary']['invalid_files'] > 0:
        print("1. Corregir los archivos con errores listados arriba")
        print("2. Ejecutar este validador nuevamente después de corregir")
        print("3. Usar https://jsonlint.com/ para validar archivos individuales")
    else:
        print("1. ¡Todos los archivos están válidos! 🎉")
        print("2. El chatbot debería cargar correctamente los conocimientos")
        print("3. Puedes agregar más archivos JSON a la carpeta")
    
    print("\n🛠️  HERRAMIENTAS ÚTILES:")
    print("   • JSONLint (online): https://jsonlint.com/")
    print("   • VS Code: Extensión 'JSON Tools'")
    print("   • Notepad++: Plugin 'JSON Viewer'")
    print("   • Python: json.tool (python -m json.tool archivo.json)")

if __name__ == "__main__":
    main()