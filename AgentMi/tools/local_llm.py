# tools/local_llm.py
import os
import sys
import platform
import subprocess
from pathlib import Path
from typing import List, Dict
import multiprocessing
import json

# La importación de llama_cpp debe ocurrir después de la configuración de variables de entorno
# para asegurar que use los paths correctos de las librerías CUDA si es necesario.
# Pero primero definimos la lógica de detección.

# Prevenir problemas de multiprocessing en Windows
if sys.platform == "win32":
    os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

class HardwareDetector:
    """Detecta las capacidades del hardware y recomienda configuraciones óptimas."""

    @staticmethod
    def get_cpu_info():
        """Obtiene información detallada del CPU."""
        cpu_info = {
            "physical_cores": multiprocessing.cpu_count(),
            "total_cores": os.cpu_count(),
            "has_avx2": False,
            "has_avx512": False,
            "system": platform.system(),
            "architecture": platform.machine()
        }

        # Detectar soporte de instrucciones AVX (crucial para rendimiento)
        if cpu_info["system"] == "Windows":
            try:
                # Usar 'wmic' para obtener las instrucciones soportadas.
                result = subprocess.run(['wmic', 'cpu', 'get', 'Name'], capture_output=True, text=True)
                cpu_name = result.stdout.split('\n')[1].strip()
                # Esta es una heurística; la detección exacta en Windows es compleja sin librerías externas.
                # Asumimos que CPUs modernos (Intel Core i5/7 de 4ta gen+, AMD Ryzen) soportan AVX2.
                if any(model in cpu_name for model in ['Ryzen', 'Core-i', 'Xeon']):
                     cpu_info["has_avx2"] = True
                # AVX-512 es más raro en CPUs de escritorio.
                if 'Xeon' in cpu_name or 'Ryzen 9' in cpu_name:
                     cpu_info["has_avx512"] = True
            except Exception:
                # Por defecto, asumimos AVX2 disponible en sistemas modernos.
                cpu_info["has_avx2"] = True
        else:  # Linux / macOS (asumimos detección por 'lscpu' o similar, pero dejamos simplificado)
            # Para Unix, una comprobación simplificada asume AVX2 en arquitecturas modernas.
            if cpu_info["architecture"] in ['x86_64', 'AMD64']:
                cpu_info["has_avx2"] = True
                # Podríamos correr 'sysctl -n machdep.cpu.features' en macOS o leer /proc/cpuinfo en Linux,
                # pero para mantenerlo simple y práctico, esta es una buena base.

        return cpu_info

    @staticmethod
    def get_gpu_info():
        """Detecta GPUs NVIDIA y AMD disponibles."""
        gpus = []

        # Detectar NVIDIA GPUs con nvidia-smi
        try:
            result = subprocess.run(['nvidia-smi', '--query-gpu=name,memory.total', '--format=csv,noheader'],
                                    capture_output=True, text=True)
            if result.returncode == 0:
                for line in result.stdout.strip().split('\n'):
                    if line:
                        parts = line.split(', ')
                        if len(parts) == 2:
                            gpu_name = parts[0]
                            memory_str = parts[1].split(' ')[0]
                            try:
                                memory_mib = int(memory_str)
                                gpus.append({"name": gpu_name, "memory_mib": memory_mib, "backend": "cuda"})
                            except ValueError:
                                pass
        except FileNotFoundError:
            pass

        # Detectar GPUs AMD con rocm-smi
        try:
            result = subprocess.run(['rocm-smi', '--showproductname', '--showmeminfo', 'vram', '--csv'],
                                    capture_output=True, text=True)
            if result.returncode == 0:
                # parseo simplificado de rocm-smi
                for line in result.stdout.strip().split('\n'):
                    if 'vram' in line.lower():
                        # Extracción básica, asumimos 1 GPU por ahora.
                        gpus.append({"name": "AMD GPU", "memory_mib": 8192, "backend": "rocm"}) # valor por defecto
                        break
        except FileNotFoundError:
            pass

        return gpus

    @staticmethod
    def recommend_params():
        """Genera los parámetros recomendados para llama-cpp-python basado en el hardware."""
        cpu_info = HardwareDetector.get_cpu_info()
        gpus = HardwareDetector.get_gpu_info()

        # Configuración por defecto (segura)
        params = {
            "n_threads": max(1, cpu_info["physical_cores"] // 2),  # Usar la mitad de los núcleos para evitar saturación
            "n_threads_batch": max(1, cpu_info["physical_cores"]), # Procesamiento de lotes puede usar más
            "n_gpu_layers": 0,                                     # Por defecto, sin GPU
            "n_batch": 512,                                        # Tamaño de lote por defecto
            "n_ubatch": 512,                                       # Micro-lote por defecto
            "use_mmap": True,
            "use_mlock": False,
            "verbose": False
        }

        # Ajustar según la presencia de GPU
        if gpus:
            # Si hay GPU, intentamos usar todas las capas posibles en GPU.
            # n_gpu_layers = -1 intentará cargar todas las capas en GPU.
            # Si falla por falta de VRAM, se puede reducir.
            params["n_gpu_layers"] = -1
            # n_batch y n_ubatch pueden ser más grandes en GPU para mayor paralelismo.
            params["n_batch"] = 1024
            # El valor óptimo de n_ubatch puede variar, pero 512 es un punto de partida sólido.
            params["n_ubatch"] = 512

        # Ajustar para AVX2 (mejora rendimiento en CPU)
        if cpu_info["has_avx2"]:
            # Si tiene AVX2, podemos aumentar ligeramente n_batch para CPU.
            if not gpus:
                params["n_batch"] = 1024

        # Ajustar parámetros de contexto según la RAM del sistema.
        # En Windows, podemos estimar la RAM con GlobalMemoryStatusEx, pero usaremos un valor por defecto grande.
        # Asumimos una configuración de contexto grande y segura.
        params["n_ctx"] = 4096  # Contexto grande para la mayoría de modelos.

        return params

class LocalLLM:
    """
    Motor local GGUF usando llama-cpp-python con detección automática de hardware.
    """
    def __init__(self, model_path: str):
        self.model_path = Path(model_path)
        self.llm = None
        self.model_loaded = False

        if not self.model_path.exists():
            print(f"?? Archivo no encontrado: {self.model_path}")
            return

        print(f"[INFO] Intentando cargar modelo: {self.model_path.name}")

        # Detectar hardware y recomendar parámetros
        recommended_params = HardwareDetector.recommend_params()

        # Verificar si el usuario ha forzado el uso de GPU con variable de entorno.
        use_gpu_env = os.getenv("USE_GPU", "").lower()
        if use_gpu_env in ("1", "true", "yes"):
            recommended_params["n_gpu_layers"] = -1
            print("   (Forzando uso de GPU por variable de entorno)")

        # Mostrar configuración detectada
        print(f"   Hardware detectado: {recommended_params['n_threads']} threads CPU")
        gpus = HardwareDetector.get_gpu_info()
        if gpus:
            print(f"[OK]   GPU detectada: {gpus[0]['name']} ({gpus[0]['memory_mib']} MB) - Se usarán {recommended_params['n_gpu_layers']} capas en GPU")
        else:
            print(f"[ERROR]   No se detectó GPU compatible. Usando solo CPU.")

        print(f"   n_batch: {recommended_params['n_batch']}, n_ubatch: {recommended_params['n_ubatch']}")
        print(f"   n_ctx: {recommended_params['n_ctx']}")

        try:
            # Importamos llama_cpp solo aquí para asegurar que esté disponible
            from llama_cpp import Llama

            self.llm = Llama(
                model_path=str(self.model_path),
                n_ctx=recommended_params["n_ctx"],
                n_batch=recommended_params["n_batch"],
                n_ubatch=recommended_params["n_ubatch"],
                n_threads=recommended_params["n_threads"],
                n_threads_batch=recommended_params["n_threads_batch"],
                n_gpu_layers=recommended_params["n_gpu_layers"],
                use_mmap=recommended_params["use_mmap"],
                use_mlock=recommended_params["use_mlock"],
                verbose=recommended_params["verbose"]
            )
            self.model_loaded = True
            print(f"[OK] Modelo cargado correctamente.")
        except Exception as e:
            print(f"[ERROR] FALLO CRITICO al cargar el modelo: {e}")
            # Intento de fallback con parámetros seguros si falla la carga optimizada.
            print("   Intentando carga de emergencia con parámetros seguros (solo CPU, n_batch=256)...")
            try:
                from llama_cpp import Llama
                self.llm = Llama(
                    model_path=str(self.model_path),
                    n_ctx=1024,
                    n_batch=256,
                    n_ubatch=256,
                    n_threads=2,
                    n_threads_batch=2,
                    n_gpu_layers=0,
                    use_mmap=True,
                    use_mlock=False,
                    verbose=False
                )
                self.model_loaded = True
                print("   Carga de emergencia exitosa, pero el rendimiento será limitado.")
            except Exception as e2:
                print(f"   También falló la carga de emergencia: {e2}")
                print(" El sistema seguirá funcionando pero las respuestas de IA estarán deshabilitadas.")

    def format_prompt(self, messages: List[Dict[str, str]]) -> str:
        """Formato estándar para modelos Mistral/OpenHermes"""
        prompt = ""
        for msg in messages:
            role = msg.get("role", "user")
            content = msg.get("content", "")
            if role == "user":
                prompt += f"[INST] {content} [/INST]\n"
            elif role == "assistant":
                prompt += f"{content}\n"
        return prompt.strip()

    def generate(self, prompt: str, max_tokens: int = 1024, temperature: float = 0.7) -> str:
        messages = [{"role": "user", "content": prompt}]
        return self.chat(messages, max_tokens, temperature)

    def chat(self, messages: List[Dict[str, str]], max_tokens: int = 1024, temperature: float = 0.7) -> str:
        if not self.model_loaded or self.llm is None:
            return "?? Lo siento, el modelo de IA no pudo cargarse en este ordenador. No puedo procesar esta solicitud."

        formatted = self.format_prompt(messages)
        try:
            response = self.llm(
                formatted,
                max_tokens=max_tokens,
                temperature=temperature,
                top_p=0.95,
                repeat_penalty=1.1,
                stop=["</s>", "[INST]", "[/INST]"],
                echo=False
            )
            return response["choices"][0]["text"].strip()
        except Exception as e:
            return f"?? Error generando respuesta: {str(e)}"

_llm_instance = None

def get_gemma_llm() -> LocalLLM:
    global _llm_instance
    if _llm_instance is None:
        model_file = "models/llm/qwen2.5-1.5b-instruct-q4_k_m.gguf"
        _llm_instance = LocalLLM(model_file)
    return _llm_instance