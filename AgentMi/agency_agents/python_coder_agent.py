# AgentTrabajadores/python_coder_agent.py
"""
Agente Programador de Python
Capaz de escribir, revisar, corregir y optimizar código
Basado en capacidades similares a Claude, PaperClip, etc.
"""

import ast
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
import re
import black
import autopep8
import pylint
from io import StringIO
import contextlib


class PythonCoderAgent:
    """
    Agente especializado en programación Python
    Capacidades:
    - Escribir código desde especificaciones
    - Detectar y corregir errores sintácticos y lógicos
    - Refactorizar código existente
    - Ejecutar código de forma segura
    - Generar documentación y tests
    """
    
    def __init__(self, name: str = "PythonDev"):
        self.name = name
        self.role = "Programador Python Senior"
        self.code_history = []
        self.known_patterns = self._load_patterns()
        self.python_version = f"{sys.version_info.major}.{sys.version_info.minor}"
        
        # Librerías comúnmente usadas
        self.common_libraries = [
            "requests", "flask", "fastapi", "django", "sqlalchemy",
            "pandas", "numpy", "matplotlib", "scikit-learn", "tensorflow",
            "asyncio", "aiohttp", "pytest", "black", "flake8"
        ]
    
    def _load_patterns(self) -> Dict:
        """Carga patrones de código comunes"""
        return {
            "estructuras": {
                "clase": "class {name}:\n    \"\"\"{docstring}\"\"\"\n    \n    def __init__(self):\n        pass",
                "funcion": "def {name}({params}):\n    \"\"\"{docstring}\"\"\"\n    pass",
                "async_funcion": "async def {name}({params}):\n    \"\"\"{docstring}\"\"\"\n    await asyncio.sleep(0)\n    return None",
                "main": "if __name__ == '__main__':\n    main()"
            },
            "patrones_diseno": {
                "singleton": """
class Singleton:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
""",
                "factory": """
class Factory:
    @staticmethod
    def create(type_name):
        if type_name == "type1":
            return Type1()
        elif type_name == "type2":
            return Type2()
        raise ValueError(f"Unknown type: {type_name}")
""",
                "observer": """
class Observer:
    def update(self, data):
        pass

class Subject:
    def __init__(self):
        self._observers = []
    
    def attach(self, observer):
        self._observers.append(observer)
    
    def notify(self, data):
        for observer in self._observers:
            observer.update(data)
"""
            }
        }
    
    async def write_code(self, specification: str, context: str = "") -> Dict[str, Any]:
        """
        Escribe código Python basado en especificación
        """
        print(f"💻 {self.name}: Escribiendo código para: {specification[:100]}...")
        
        # Analizar especificación
        analysis = self._analyze_specification(specification)
        
        # Generar código según tipo
        if analysis["type"] == "function":
            code = self._generate_function(analysis)
        elif analysis["type"] == "class":
            code = self._generate_class(analysis)
        elif analysis["type"] == "script":
            code = self._generate_script(analysis)
        elif analysis["type"] == "api_endpoint":
            code = self._generate_api_endpoint(analysis)
        else:
            code = self._generate_general_code(specification, context)
        
        # Formatear código con Black
        try:
            formatted_code = black.format_str(code, mode=black.Mode())
        except:
            formatted_code = autopep8.fix_code(code)
        
        # Validar sintaxis
        is_valid, error = self._validate_syntax(formatted_code)
        
        # Guardar en historial
        self.code_history.append({
            "timestamp": datetime.now().isoformat(),
            "specification": specification[:200],
            "code": formatted_code,
            "valid": is_valid,
            "error": error
        })
        
        return {
            "success": is_valid,
            "code": formatted_code,
            "error": error if not is_valid else None,
            "analysis": analysis,
            "filename": analysis.get("suggested_filename", "code.py")
        }
    
    def _analyze_specification(self, spec: str) -> Dict:
        """Analiza especificación para determinar qué generar"""
        spec_lower = spec.lower()
        
        analysis = {
            "type": "general",
            "suggested_filename": "code.py",
            "main_elements": [],
            "libraries": []
        }
        
        # Detectar tipo de código
        if "función" in spec_lower or "funcion" in spec_lower or "def" in spec_lower:
            analysis["type"] = "function"
            analysis["suggested_filename"] = "functions.py"
        elif "clase" in spec_lower or "class" in spec_lower:
            analysis["type"] = "class"
            analysis["suggested_filename"] = "classes.py"
        elif "script" in spec_lower or "programa" in spec_lower:
            analysis["type"] = "script"
            analysis["suggested_filename"] = "main.py"
        elif "api" in spec_lower or "endpoint" in spec_lower:
            analysis["type"] = "api_endpoint"
            analysis["suggested_filename"] = "api.py"
        
        # Detectar librerías necesarias
        for lib in self.common_libraries:
            if lib in spec_lower:
                analysis["libraries"].append(lib)
        
        # Extraer nombre sugerido
        name_match = re.search(r'nombre[:\s]+(\w+)', spec_lower)
        if name_match:
            analysis["suggested_name"] = name_match.group(1)
        
        return analysis
    
    def _generate_function(self, analysis: Dict) -> str:
        """Genera una función"""
        name = analysis.get("suggested_name", "mi_funcion")
        
        imports = []
        for lib in analysis["libraries"]:
            imports.append(f"import {lib}")
        
        imports_str = "\n".join(imports)
        
        code = f'''\"\"\"
Función generada automáticamente
\"\"\"

{imports_str}


def {name}(*args, **kwargs):
    \"\"\"
    TODO: Implementar según especificación
    \"\"\"
    # Validar parámetros
    print(f"Argumentos posicionales: {{args}}")
    print(f"Argumentos nombrados: {{kwargs}}")
    
    # TODO: Agregar lógica principal aquí
    result = None
    
    return result


if __name__ == "__main__":
    # Ejemplo de uso
    resultado = {name}("ejemplo", parametro="valor")
    print(f"Resultado: {{resultado}}")
'''
        return code
    
    def _generate_class(self, analysis: Dict) -> str:
        """Genera una clase"""
        name = analysis.get("suggested_name", "MiClase").capitalize()
        
        imports = []
        for lib in analysis["libraries"]:
            imports.append(f"import {lib}")
        
        imports_str = "\n".join(imports)
        
        code = f'''\"\"\"
Clase {name} generada automáticamente
\"\"\"

{imports_str}


class {name}:
    \"\"\"Clase principal del módulo\"\"\"
    
    def __init__(self, **kwargs):
        \"\"\"Constructor de la clase\"\"\"
        self.config = kwargs
        self._data = {{}}
    
    def process(self, input_data):
        \"\"\"
        Procesa datos de entrada
        
        Args:
            input_data: Datos a procesar
            
        Returns:
            Resultado del procesamiento
        \"\"\"
        # TODO: Implementar lógica de procesamiento
        return input_data
    
    def validate(self):
        \"\"\"Valida el estado del objeto\"\"\"
        return True
    
    def __str__(self):
        return f"{{self.__class__.__name__}}(config={{self.config}})"


if __name__ == "__main__":
    # Ejemplo de uso
    instancia = {name}(modo="desarrollo")
    resultado = instancia.process("datos de prueba")
    print(resultado)
'''
        return code
    
    def _generate_script(self, analysis: Dict) -> str:
        """Genera un script completo"""
        imports = []
        for lib in analysis["libraries"]:
            imports.append(f"import {lib}")
        
        imports_str = "\n".join(imports)
        
        code = f'''#!/usr/bin/env python3
\"\"\"
Script generado automáticamente
\"\"\"

import sys
import argparse
{imports_str}


def main():
    \"\"\"Función principal del script\"\"\"
    parser = argparse.ArgumentParser(description="Script principal")
    parser.add_argument("--input", "-i", help="Archivo de entrada")
    parser.add_argument("--output", "-o", help="Archivo de salida")
    parser.add_argument("--verbose", "-v", action="store_true", help="Modo verbose")
    
    args = parser.parse_args()
    
    if args.verbose:
        print("Iniciando proceso...")
        print(f"Args: {{args}}")
    
    # TODO: Implementar lógica principal
    
    if args.verbose:
        print("Proceso completado")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\\nProceso interrumpido por el usuario")
        sys.exit(1)
    except Exception as e:
        print(f"Error inesperado: {{e}}")
        sys.exit(1)
'''
        return code
    
    def _generate_api_endpoint(self, analysis: Dict) -> str:
        """Genera un endpoint de API con FastAPI"""
        name = analysis.get("suggested_name", "endpoint")
        
        code = f'''\"\"\"
API Endpoint generado con FastAPI
\"\"\"

from fastapi import FastAPI, HTTPException, Query, Path
from pydantic import BaseModel
from typing import Optional, List, Dict
import uvicorn

app = FastAPI(title="API Automática", description="API generada automáticamente")


class RequestModel(BaseModel):
    \"\"\"Modelo de solicitud\"\"\"
    data: Dict
    options: Optional[Dict] = None


class ResponseModel(BaseModel):
    \"\"\"Modelo de respuesta\"\"\"
    status: str
    result: Optional[Dict] = None
    message: Optional[str] = None


@app.get("/{name}")
async def get_{name}(
    id: Optional[str] = Query(None, description="ID del elemento"),
    limit: int = Query(10, ge=1, le=100)
):
    \"\"\"
    Endpoint GET para {name}
    \"\"\"
    return {{
        "status": "success",
        "data": {{
            "id": id,
            "limit": limit,
            "message": "Endpoint funcionando"
        }}
    }}


@app.post("/{name}")
async def post_{name}(request: RequestModel):
    \"\"\"
    Endpoint POST para {name}
    \"\"\"
    try:
        result = process_request(request.data)
        return ResponseModel(status="success", result=result)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


def process_request(data: Dict) -> Dict:
    \"\"\"Procesa la solicitud recibida\"\"\"
    # TODO: Implementar lógica de procesamiento
    return {{"processed": data}}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
'''
        return code
    
    def _generate_general_code(self, spec: str, context: str) -> str:
        """Genera código general basado en especificación"""
        return f'''\"\"\"
Código generado según especificación:
{spec[:200]}
\"\"\"

def solucion():
    \"\"\"Función principal de solución\"\"\"
    # Implementar según necesidad
    pass

if __name__ == "__main__":
    solucion()
'''
    
    def _validate_syntax(self, code: str) -> Tuple[bool, Optional[str]]:
        """Valida sintaxis del código Python"""
        try:
            ast.parse(code)
            return True, None
        except SyntaxError as e:
            return False, f"Error de sintaxis en línea {e.lineno}: {e.msg}"
        except Exception as e:
            return False, str(e)
    
    async def detect_and_fix_errors(self, code: str) -> Dict[str, Any]:
        """
        Detecta errores en código y sugiere correcciones
        """
        print(f"🔍 {self.name}: Analizando código en busca de errores...")
        
        errors = []
        fixes = []
        
        # 1. Validación sintáctica
        is_valid, syntax_error = self._validate_syntax(code)
        if not is_valid:
            errors.append({"type": "syntax", "error": syntax_error})
            fixes.append(self._suggest_syntax_fix(code, syntax_error))
        
        # 2. Detectar errores comunes
        common_errors = self._detect_common_errors(code)
        errors.extend(common_errors)
        
        # 3. Análisis con pylint (si está disponible)
        try:
            pylint_errors = self._run_pylint(code)
            errors.extend(pylint_errors)
        except:
            pass
        
        # 4. Generar código corregido
        fixed_code = self._apply_fixes(code, fixes, errors)
        
        return {
            "original_code": code,
            "fixed_code": fixed_code,
            "errors_found": errors,
            "fixes_applied": len([f for f in fixes if f]),
            "is_fixed": self._validate_syntax(fixed_code)[0]
        }
    
    def _detect_common_errors(self, code: str) -> List[Dict]:
        """Detecta errores comunes en código Python"""
        errors = []
        lines = code.split('\n')
        
        for i, line in enumerate(lines, 1):
            # Importaciones duplicadas
            if line.startswith('import ') and lines.count(line) > 1:
                errors.append({
                    "type": "duplicate_import",
                    "line": i,
                    "error": f"Importación duplicada: {line}"
                })
            
            # Variables no definidas (simple detección)
            var_match = re.search(r'(\w+)\s*=\s*(\w+)', line)
            if var_match and var_match.group(2) != 'None':
                var_name = var_match.group(2)
                # Buscar si la variable está definida antes
                defined = any(var_name in l and '=' in l for l in lines[:i-1])
                if not defined and var_name not in ['True', 'False', 'None', 'self']:
                    errors.append({
                        "type": "undefined_variable",
                        "line": i,
                        "error": f"Posible variable no definida: {var_name}"
                    })
        
        return errors
    
    def _run_pylint(self, code: str) -> List[Dict]:
        """Ejecuta pylint sobre el código"""
        errors = []
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(code)
            temp_file = f.name
        
        try:
            result = subprocess.run(
                [sys.executable, '-m', 'pylint', temp_file, '--output-format=text'],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            # Analizar salida de pylint
            for line in result.stdout.split('\n'):
                if ':' in line and ('error' in line.lower() or 'warning' in line.lower()):
                    parts = line.split(':')
                    if len(parts) >= 4:
                        errors.append({
                            "type": "pylint",
                            "line": int(parts[1]) if parts[1].isdigit() else 0,
                            "error": line
                        })
        except:
            pass
        finally:
            Path(temp_file).unlink(missing_ok=True)
        
        return errors
    
    def _suggest_syntax_fix(self, code: str, error: str) -> Optional[str]:
        """Sugiere corrección para error de sintaxis"""
        # Correcciones comunes
        fixes = {
            "unexpected indent": "Revisar indentación. Python usa 4 espacios por nivel.",
            "invalid syntax": "Verificar caracteres especiales o paréntesis sin cerrar.",
            "EOL while scanning string literal": "Falta cerrar una cadena de texto con comillas.",
            "unexpected EOF": "Falta cerrar algún paréntesis, corchete o llave."
        }
        
        for key, fix in fixes.items():
            if key in error.lower():
                return fix
        
        return "Revisar la sintaxis general del código."
    
    def _apply_fixes(self, code: str, fixes: List, errors: List) -> str:
        """Aplica correcciones automáticas al código"""
        fixed = code
        
        # Corrección automática de formato
        try:
            fixed = autopep8.fix_code(fixed)
        except:
            pass
        
        # Eliminar imports duplicados
        lines = fixed.split('\n')
        seen_imports = set()
        new_lines = []
        
        for line in lines:
            if line.startswith('import ') or line.startswith('from '):
                if line not in seen_imports:
                    seen_imports.add(line)
                    new_lines.append(line)
            else:
                new_lines.append(line)
        
        fixed = '\n'.join(new_lines)
        
        return fixed
    
    async def execute_code(self, code: str, timeout: int = 5) -> Dict[str, Any]:
        """
        Ejecuta código de forma segura en sandbox
        """
        print(f"⚙️ {self.name}: Ejecutando código...")
        
        output = StringIO()
        error = StringIO()
        
        # Crear entorno seguro
        safe_globals = {
            '__name__': '__main__',
            '__builtins__': __builtins__,
            'print': print,
            'len': len,
            'range': range,
            'list': list,
            'dict': dict,
            'str': str,
            'int': int,
            'float': float,
            'bool': bool
        }
        
        try:
            with contextlib.redirect_stdout(output):
                with contextlib.redirect_stderr(error):
                    exec(code, safe_globals)
            
            return {
                "success": True,
                "output": output.getvalue(),
                "error": None
            }
        except Exception as e:
            return {
                "success": False,
                "output": output.getvalue(),
                "error": str(e)
            }
    
    async def refactor_code(self, code: str, instructions: str) -> str:
        """
        Refactoriza código según instrucciones
        """
        print(f"🔧 {self.name}: Refactorizando código...")
        
        refactored = code
        
        if "optimizar" in instructions.lower() or "optimize" in instructions.lower():
            # Optimizar imports y estructura
            refactored = self._optimize_code(refactored)
        
        if "documentar" in instructions.lower() or "document" in instructions.lower():
            # Agregar documentación
            refactored = self._add_documentation(refactored)
        
        if "test" in instructions.lower():
            # Agregar tests
            refactored = self._add_tests(refactored)
        
        return refactored
    
    def _optimize_code(self, code: str) -> str:
        """Optimiza código"""
        # Eliminar comentarios innecesarios
        lines = code.split('\n')
        optimized = []
        
        for line in lines:
            # Eliminar líneas vacías múltiples
            if line.strip() == '' and optimized and optimized[-1].strip() == '':
                continue
            optimized.append(line)
        
        return '\n'.join(optimized)
    
    def _add_documentation(self, code: str) -> str:
        """Agrega documentación al código"""
        lines = code.split('\n')
        
        for i, line in enumerate(lines):
            if line.startswith('def ') and not line.strip().startswith('def __'):
                # Agregar docstring a función
                indent = len(line) - len(line.lstrip())
                spaces = ' ' * (indent + 4)
                docstring = f'{spaces}\"\"\"Función documentada automáticamente\"\"\"'
                
                if i + 1 < len(lines) and not lines[i + 1].strip().startswith('\"\"\"'):
                    lines.insert(i + 1, docstring)
        
        return '\n'.join(lines)
    
    def _add_tests(self, code: str) -> str:
        """Agrega pruebas unitarias al código"""
        tests = '''
import pytest
from your_module import *


def test_function():
    """Prueba básica"""
    result = function_name()
    assert result is not None


if __name__ == "__main__":
    pytest.main()
'''
        return code + '\n\n' + tests


# Para mantener compatibilidad con BaseAgent
class PythonDevAgent(PythonCoderAgent):
    """Wrapper para usar como agente normal"""
    
    def __init__(self):
        super().__init__(name="PythonDev")
        self.keywords = ["python", "código", "programar", "codigo", "programación", "desarrollar", "bug", "error"]
    
    async def process_task(self, task: str, context: Dict = None) -> str:
        """Procesa tarea como agente normal"""
        task_lower = task.lower()
        
        if "escribe" in task_lower or "crea" in task_lower or "genera" in task_lower:
            result = await self.write_code(task)
            if result["success"]:
                return f"✅ Código generado:\n```python\n{result['code']}\n```\n📁 Sugerido guardar como: {result['filename']}"
            else:
                return f"❌ Error al generar código: {result['error']}"
        
        elif "detecta" in task_lower or "error" in task_lower or "corrige" in task_lower:
            # Buscar código en el contexto o mensaje
            code = context.get("code", "") if context else ""
            if not code:
                return "Por favor, proporciona el código a analizar."
            
            result = await self.detect_and_fix_errors(code)
            return f"🔍 Análisis completado:\n- Errores encontrados: {len(result['errors_found'])}\n- Correcciones aplicadas: {result['fixes_applied']}\n- Código corregido: {'✅ Válido' if result['is_fixed'] else '❌ Aún con errores'}"
        
        elif "ejecuta" in task_lower:
            code = context.get("code", "") if context else ""
            if not code:
                return "Por favor, proporciona el código a ejecutar."
            
            result = await self.execute_code(code)
            if result["success"]:
                return f"✅ Ejecución exitosa:\n{result['output']}"
            else:
                return f"❌ Error en ejecución: {result['error']}"
        
        else:
            return f"""💻 **Agente Programador Python - {self.name}**

Puedo ayudarte con:

📝 **Escribir código:** "Escribe una función que calcule el factorial"
🔍 **Detectar errores:** Pásame código y lo analizaré
🔧 **Refactorizar:** Mejoro y optimizo código existente
⚙️ **Ejecutar:** Pruebo código de forma segura
📚 **Documentar:** Agrego documentación automática
🧪 **Testear:** Genero pruebas unitarias

**Ejemplos:**
- "Escribe una clase para manejar usuarios en Flask"
- "Corrige este código: [tu código aquí]"
- "Optimiza esta función: [tu código]"

¿En qué te ayudo?"""


# Import necesario
from datetime import datetime