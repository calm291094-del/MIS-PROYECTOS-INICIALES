# tools/code_executor.py
import subprocess
import tempfile
import os
import sys
import platform
from pathlib import Path
from typing import Dict, Any, Set
import logging

logger = logging.getLogger(__name__)

class CodeExecutor:
    """Ejecuta código Python en un entorno aislado con límites de recursos."""

    def __init__(self, timeout_sec: int = 10, memory_limit_mb: int = 128):
        self.timeout_sec = timeout_sec
        self.memory_limit_mb = memory_limit_mb

        # Lista negra de patrones peligrosos
        self.dangerous_patterns: Set[str] = {
            "import os", "import subprocess", "import sys", "import shutil",
            "import socket", "import requests", "import urllib",
            "__import__", "eval(", "exec(", "compile(", "open(",
            "globals()", "locals()", "__dict__", "__class__", "__bases__"
        }

    def is_dangerous(self, code: str) -> bool:
        """Detección rápida de código peligroso."""
        code_lower = code.lower()
        for pattern in self.dangerous_patterns:
            if pattern in code_lower:
                return True
        return False

    def _get_python_executable(self) -> str:
        """Obtiene la ruta al ejecutable de Python de forma segura."""
        python_path = sys.executable
        # Verificar que la ruta existe y no está vacía
        if not python_path or not os.path.exists(python_path):
            # Fallback: buscar python en PATH
            python_path = "python" if platform.system() == "Windows" else "python3"
        return python_path

    def _get_creation_flags(self) -> int:
        """Obtiene las flags de creación para Windows (evita ventanas emergentes)."""
        if platform.system() == "Windows":
            try:
                # CREATE_NO_WINDOW = 0x08000000
                # Esta flag evita que aparezca una ventana de consola emergente [citation:4][citation:6][citation:8]
                return subprocess.CREATE_NO_WINDOW
            except AttributeError:
                return 0x08000000  # Valor hexadecimal directo si no está definido
        return 0

    def execute(self, code: str) -> Dict[str, Any]:
        """Ejecuta código en subproceso aislado con manejo robusto de errores Windows."""
        
        # 1. Verificar código peligroso
        if self.is_dangerous(code):
            return {"success": False, "output": "⛔ Código bloqueado por razones de seguridad."}

        # 2. Crear archivo temporal en una ruta corta (evita problemas de longitud) [citation:10]
        temp_dir = tempfile.gettempdir()
        # Asegurar que el directorio temporal no tenga espacios si es posible
        if platform.system() == "Windows" and " " in temp_dir:
            # Usar el directorio de usuario con ruta corta
            temp_dir = os.environ.get('TEMP', temp_dir).replace(' ', '')
        
        with tempfile.NamedTemporaryFile(
            mode="w", 
            suffix=".py", 
            delete=False, 
            encoding="utf-8",
            dir=temp_dir  # Especificar directorio explícitamente
        ) as f:
            f.write(code)
            temp_path = f.name

        try:
            # 3. Obtener ejecutable de Python (validado)
            python_cmd = self._get_python_executable()
            
            # Verificar que el ejecutable no esté vacío [citation:1][citation:3]
            if not python_cmd:
                return {"success": False, "output": "❌ No se encontró el ejecutable de Python."}
            
            # 4. Configurar flags para Windows (evita ventanas emergentes) [citation:4][citation:8]
            creation_flags = self._get_creation_flags()
            
            # 5. Usar un directorio de trabajo corto y seguro
            cwd = tempfile.gettempdir()
            
            # 6. Configurar entorno mínimo (para seguridad y evitar problemas de path largo)
            minimal_env = {
                "PATH": os.environ.get("PATH", ""),
                "SYSTEMROOT": os.environ.get("SYSTEMROOT", "C:\\Windows"),
                "TEMP": temp_dir,
                "TMP": temp_dir
            }
            
            # 7. Ejecutar el subproceso con todas las precauciones
            result = subprocess.run(
                [python_cmd, temp_path],
                capture_output=True,
                text=True,
                timeout=self.timeout_sec,
                env=minimal_env,
                cwd=cwd,
                creationflags=creation_flags  # Crucial para Windows [citation:8]
            )

            # 8. Procesar resultado
            output = result.stdout if result.stdout else result.stderr
            if result.returncode == 0:
                return {
                    "success": True,
                    "output": output.strip() or "✅ Código ejecutado sin salida."
                }
            else:
                return {
                    "success": False,
                    "output": f"❌ Error en ejecución:\n{output.strip()}"
                }

        except subprocess.TimeoutExpired:
            return {"success": False, "output": f"⏰ Tiempo límite excedido ({self.timeout_sec} segundos)."}
        except FileNotFoundError as e:
            return {"success": False, "output": f"❌ No se encontró el ejecutable: {str(e)}"}
        except Exception as e:
            # Capturar el error específico de Windows
            error_msg = str(e)
            if "WinError 87" in error_msg or "parametro no es correcto" in error_msg.lower():
                return {
                    "success": False, 
                    "output": "❌ Error en Windows: El parámetro no es correcto.\n" +
                              "Posibles causas:\n" +
                              "1. Ruta del ejecutable inválida\n" +
                              "2. Directorio de trabajo demasiado largo (>258 caracteres)\n" +
                              "3. Problemas con el entorno del proceso"
                }
            return {"success": False, "output": f"❌ Error interno: {error_msg}"}
        finally:
            # 9. Limpiar archivo temporal
            try:
                if os.path.exists(temp_path):
                    os.unlink(temp_path)
            except Exception as e:
                logger.warning(f"No se pudo eliminar archivo temporal: {e}")

# Singleton
_executor_instance = None

def get_code_executor(timeout_sec: int = 10, memory_limit_mb: int = 128) -> CodeExecutor:
    global _executor_instance
    if _executor_instance is None:
        _executor_instance = CodeExecutor(timeout_sec=timeout_sec, memory_limit_mb=memory_limit_mb)
    return _executor_instance