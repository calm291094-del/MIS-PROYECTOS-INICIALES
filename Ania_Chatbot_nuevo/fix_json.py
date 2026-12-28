#!/usr/bin/env python3
# fix_json.py - Script para arreglar JSON corrupto
import os
import json
import sys

def fix_json_file(file_path):
    """Arreglar archivo JSON corrupto"""
    try:
        print(f"🔧 Intentando arreglar: {file_path}")
        
        # Leer contenido del archivo
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Buscar y arreglar problemas comunes
        # 1. Comas faltantes antes de llaves de cierre
        lines = content.split('\n')
        fixed_lines = []
        
        for i, line in enumerate(lines):
            line_num = i + 1
            stripped = line.strip()
            
            # Arreglar comas faltantes antes de } (excepto si es el último elemento)
            if stripped.endswith('"') and i + 1 < len(lines):
                next_line = lines[i + 1].strip()
                if next_line.startswith('}'):
                    # Añadir coma al final de la línea actual
                    if not line.endswith(','):
                        line = line.rstrip() + ','
            
            fixed_lines.append(line)
        
        # Unir líneas arregladas
        fixed_content = '\n'.join(fixed_lines)
        
        # Intentar cargar para verificar
        try:
            json.loads(fixed_content)
            print(f"✅ JSON válido después de arreglos")
            
            # Crear copia de seguridad
            backup_path = file_path + '.backup'
            if not os.path.exists(backup_path):
                with open(backup_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                print(f"📦 Copia de seguridad creada: {backup_path}")
            
            # Escribir archivo arreglado
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(fixed_content)
            
            print(f"✅ Archivo arreglado: {file_path}")
            return True
            
        except json.JSONDecodeError as e:
            print(f"❌ No se pudo arreglar automáticamente: {e}")
            
            # Método alternativo: cargar línea por línea
            print("🔄 Intentando método alternativo...")
            return fix_json_alternative(file_path, content)
            
    except Exception as e:
        print(f"❌ Error procesando archivo: {e}")
        return False

def fix_json_alternative(file_path, original_content):
    """Método alternativo para arreglar JSON"""
    try:
        # Intentar encontrar el JSON real eliminando basura
        # Buscar el primer { y el último }
        start = original_content.find('{')
        end = original_content.rfind('}')
        
        if start != -1 and end != -1 and end > start:
            json_content = original_content[start:end+1]
            
            # Intentar validar
            data = json.loads(json_content)
            print(f"✅ JSON extraído correctamente")
            
            # Guardar arreglado
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            print(f"✅ Archivo arreglado (extracción)")
            return True
        
        print(f"❌ No se pudo encontrar JSON válido")
        return False
        
    except Exception as e:
        print(f"❌ Error en método alternativo: {e}")
        return False

def main():
    """Función principal"""
    if len(sys.argv) > 1:
        files = sys.argv[1:]
    else:
        # Buscar archivos JSON en knowledge_base
        kb_dir = os.path.join(os.path.dirname(__file__), 'knowledge_base')
        if os.path.exists(kb_dir):
            files = [os.path.join(kb_dir, f) for f in os.listdir(kb_dir) 
                    if f.endswith('.json')]
        else:
            print("❌ No se encontró la carpeta knowledge_base")
            return
    
    print(f"🔍 Encontrados {len(files)} archivos JSON")
    
    for file_path in files:
        print(f"\n{'='*50}")
        print(f"Procesando: {os.path.basename(file_path)}")
        
        # Verificar si el archivo es válido
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                json.load(f)
            print(f"✅ JSON válido, saltando...")
        except json.JSONDecodeError as e:
            print(f"⚠️ JSON corrupto: {e}")
            fix_json_file(file_path)
    
    print(f"\n{'='*50}")
    print("🎉 Proceso completado")

if __name__ == "__main__":
    main()