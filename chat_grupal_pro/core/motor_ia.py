# core/motor_ia.py
from llama_cpp import Llama
import os
from typing import List, Dict, Optional
from datetime import datetime

class MotorIA:
    def __init__(self, modelo_path: str = "modelos/qwen2.5-1.5b-instruct-q4_k_m.gguf"):
        self.modelo_path = modelo_path
        self.modelo = None
        self.modelo_cargado = False
        self._cargar_modelo()
    
    def _cargar_modelo(self):
        """Cargar modelo GGUF desde archivo local"""
        
        # Verificar si el archivo existe
        if not os.path.exists(self.modelo_path):
            print(f"❌ Modelo no encontrado: {self.modelo_path}")
            print(f"\n💡 DESCARGA UN MODELO GGUF:")
            print(f"   1. Ve a: https://huggingface.co/bartowski/Llama-3.2-3B-Instruct-GGUF")
            print(f"   2. Descarga: llama-3.2-3b.Q4_K_M.gguf (2GB)")
            print(f"   3. Guárdalo en: {self.modelo_path}")
            print(f"\n💡 O usa Phi-3 (más ligero):")
            print(f"   https://huggingface.co/bartowski/Phi-3-mini-4k-instruct-GGUF")
            return
        
        try:
            print(f"⏳ Cargando modelo: {self.modelo_path}...")
            print(f"   (Esto puede tomar 1-2 minutos la primera vez)")
            
            self.modelo = Llama(
                model_path=self.modelo_path,
                n_ctx=2048,           # Context window
                n_batch=256,          # Batch size
                n_threads=2,          # Hilos de CPU (ajusta según tu CPU)
                n_gpu_layers=0,       # 0 = solo CPU, >0 = usar GPU si tienes
                verbose=False,
                use_mlock=False,       # Bloquear en RAM para más velocidad
                cpu_mask=0b11
            )
            
            self.modelo_cargado = True
            print(f"✅ Modelo cargado exitosamente!")
            
        except Exception as e:
            print(f"❌ Error cargando modelo: {e}")
            print(f"\n💡 Posibles soluciones:")
            print(f"   1. Verifica que el archivo .gguf no esté corrupto")
            print(f"   2. Reduce n_threads si tienes poca RAM")
            print(f"   3. Usa un modelo más pequeño (1B o 3B)")
    
    def generar_respuesta(self, 
                         prompt_sistema: str, 
                         historial: List[Dict], 
                         mensaje_usuario: str,
                         contexto_grupo: Optional[List[Dict]] = None,
                         temperatura: float = 0.7,
                         max_tokens: int = 500) -> str:
        """Generar respuesta usando modelo GGUF local"""
        
        if not self.modelo_cargado:
            return "⚠️ Modelo no cargado. Verifica que el archivo .gguf exista en 'modelos/'"
        
        # Construir prompt estilo chat
        prompt = self._construir_prompt_chat(
            prompt_sistema,
            historial,
            mensaje_usuario,
            contexto_grupo
        )
        
        try:
            output = self.modelo(
                prompt,
                max_tokens=max_tokens,
                temperature=temperatura,
                top_p=0.9,
                repeat_penalty=1.1,
                stop=["</s>", "Usuario:", "Asistente:"],
                echo=False
            )
            
            respuesta = output["choices"][0]["text"].strip()
            
            # Limpieza básica
            if not respuesta:
                respuesta = "No pude generar una respuesta. Intenta de nuevo."
            
            return respuesta
        
        except Exception as e:
            return f"⚠️ Error de IA: {str(e)}"
    
    def _construir_prompt_chat(self, 
                               sistema: str, 
                               historial: List[Dict], 
                               mensaje: str,
                               contexto: Optional[List[Dict]] = None) -> str:
        """Construir prompt formato chat para el modelo"""
        
        prompt = f"""<|system|>
{sistema}</s>

"""
        # Agregar contexto de grupo si existe
        if contexto and len(contexto) > 0:
            contexto_texto = "\n".join([
                f"{ctx['personaje']}: {ctx['contenido']}"
                for ctx in contexto[-5:]
            ])
            prompt += f"""<|contexto_grupo|>
{contexto_texto}</s>

"""
        
        # Agregar historial (últimos 6 mensajes = 3 intercambios)
        for msg in historial[-6:]:
            rol = "Usuario" if msg["role"] == "user" else "Asistente"
            contenido = msg["content"]
            prompt += f"<|{rol}|>\n{contenido}</s>\n"
        
        # Mensaje actual
        prompt += f"""<|Usuario|>
{mensaje}</s>

<|Asistente|>
"""
        
        return prompt
    
    def verificar_conexion(self) -> bool:
        """Verificar si el modelo está cargado"""
        return self.modelo_cargado
    
    def verificar_modelo_existe(self) -> bool:
        """Verificar si el archivo del modelo existe"""
        return os.path.exists(self.modelo_path)
    
    def info_modelo(self) -> Dict:
        """Obtener información del modelo"""
        if not self.modelo_cargado:
            return {"estado": "No cargado", "path": self.modelo_path}
        
        return {
            "estado": "Cargado",
            "path": self.modelo_path,
            "tamaño": f"{os.path.getsize(self.modelo_path) / (1024**3):.2f} GB"
        }