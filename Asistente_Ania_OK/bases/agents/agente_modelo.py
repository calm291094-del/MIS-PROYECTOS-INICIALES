"""
agente_modelo.py - Agente especializado en modelos GGUF
VERSIÓN CORREGIDA - Siempre devuelve estructura esperada
"""

import os
import random
import logging
from pathlib import Path
from datetime import datetime

# Intentar importar llama-cpp-python
try:
    from llama_cpp import Llama
    LLAMA_DISPONIBLE = True
except ImportError:
    LLAMA_DISPONIBLE = False


class AgenteModelo:
    """
    Agente especializado en modelos GGUF
    """
    
    def __init__(self, carpeta_modelo="modelo"):
        """
        Inicializar el agente modelo
        
        Args:
            carpeta_modelo: Carpeta donde buscar archivos .gguf
        """
        self.carpeta_modelo = Path(carpeta_modelo)
        self.nombre = "Model Agent"
        self.descripcion = "Especialista en generación de texto con modelos GGUF"
        self.capabilities = ["generación creativa", "respuestas elaboradas", "conversación natural"]
        
        # Logger
        self.logger = logging.getLogger("AgenteModelo")
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
            self.logger.setLevel(logging.INFO)
        
        # Estado del modelo
        self.modelo_actual = None
        self.ruta_modelo = None
        self.modelo_cargado = False
        self.modo_demo = not LLAMA_DISPONIBLE
        
        # Buscar modelos disponibles
        self.modelos_disponibles = self._buscar_modelos()
        
        # Configuración
        self.config = {
            "temperatura": 0.7,
            "max_tokens": 100,
            "top_p": 0.95
        }
        
        # Estadísticas
        self.estadisticas = {
            "mensajes_procesados": 0,
            "errores": 0,
            "modo_demo": self.modo_demo
        }
        
        # Si hay modelos y está disponible, cargar el primero
        if self.modelos_disponibles and LLAMA_DISPONIBLE and not self.modo_demo:
            self._cargar_mejor_modelo()
        
        self.logger.info(f"✅ AgenteModelo inicializado")
        self.logger.info(f"   - Modo demo: {self.modo_demo}")
        self.logger.info(f"   - Modelos disponibles: {len(self.modelos_disponibles)}")
    
    def _buscar_modelos(self):
        """Buscar archivos .gguf en la carpeta modelo"""
        modelos = []
        try:
            self.carpeta_modelo.mkdir(exist_ok=True)
            for archivo in self.carpeta_modelo.glob("*.gguf"):
                modelos.append(str(archivo))
                self.logger.info(f"📦 Modelo encontrado: {archivo.name}")
        except Exception as e:
            self.logger.error(f"Error buscando modelos: {e}")
        return modelos
    
    def _cargar_mejor_modelo(self):
        """Cargar el primer modelo disponible"""
        if not self.modelos_disponibles:
            return False
        
        try:
            ruta = self.modelos_disponibles[0]
            self.logger.info(f"⏳ Cargando modelo: {Path(ruta).name}")
            
            self.modelo_actual = Llama(
                model_path=ruta,
                n_ctx=512,  # Contexto reducido para compatibilidad
                n_threads=4,
                verbose=False
            )
            
            self.ruta_modelo = Path(ruta)
            self.modelo_cargado = True
            self.modo_demo = False
            self.logger.info(f"✅ Modelo cargado correctamente")
            return True
            
        except Exception as e:
            self.logger.error(f"❌ Error cargando modelo: {e}")
            self.modo_demo = True
            return False
    
    def procesar_mensaje(self, mensaje, contexto=None):
        """
        Procesar un mensaje - VERSIÓN CORREGIDA
        SIEMPRE devuelve un diccionario con 'response'
        
        Args:
            mensaje: Texto del usuario
            contexto: Contexto adicional
            
        Returns:
            dict: Siempre contiene 'response'
        """
        self.estadisticas["mensajes_procesados"] += 1
        
        try:
            # Si estamos en modo demo o no hay modelo
            if self.modo_demo or not self.modelo_cargado:
                return self._modo_demo(mensaje)
            
            # Intentar generar con el modelo
            try:
                prompt = self._construir_prompt(mensaje, contexto)
                
                resultado = self.modelo_actual(
                    prompt,
                    max_tokens=self.config["max_tokens"],
                    temperature=self.config["temperatura"],
                    top_p=self.config["top_p"],
                    echo=False
                )
                
                if isinstance(resultado, dict) and "choices" in resultado:
                    respuesta = resultado["choices"][0]["text"].strip()
                else:
                    respuesta = str(resultado).strip()
                
                # Limpiar respuesta
                respuesta = self._limpiar_respuesta(respuesta)
                
                if respuesta:
                    return {
                        "response": respuesta,
                        "confianza": 0.8,
                        "modo": "modelo_real",
                        "tipo": "modelo"
                    }
                else:
                    return self._modo_demo(mensaje)
                    
            except Exception as e:
                self.logger.error(f"Error generando respuesta: {e}")
                self.estadisticas["errores"] += 1
                return self._modo_demo(mensaje)
                
        except Exception as e:
            self.logger.error(f"Error crítico: {e}")
            self.estadisticas["errores"] += 1
            
            # Respuesta de emergencia
            return {
                "response": "Lo siento, tuve un problema. Usando respuestas básicas.",
                "confianza": 0.2,
                "modo": "error",
                "tipo": "modelo_error"
            }
    
    def _modo_demo(self, mensaje):
        """
        Modo demo cuando no hay modelo - VERSIÓN CORREGIDA
        Siempre devuelve estructura correcta
        """
        # Detectar tipo de mensaje para dar respuestas más apropiadas
        mensaje_lower = mensaje.lower()
        
        if "hola" in mensaje_lower or "buenas" in mensaje_lower:
            respuesta = "¡Hola! (Modo demo - No hay modelo GGUF cargado)"
        elif "café" in mensaje_lower or "cafe" in mensaje_lower:
            respuesta = "El café es vida! (Modo demo - Sin modelo)"
        elif "anime" in mensaje_lower:
            respuesta = "¡Me encanta el anime! (Modo demo)"
        elif "gracias" in mensaje_lower:
            respuesta = "¡De nada! (Modo demo)"
        elif "adiós" in mensaje_lower or "chao" in mensaje_lower:
            respuesta = "¡Hasta luego! (Modo demo)"
        else:
            respuestas_demo = [
                f"Interesante: '{mensaje[:30]}...' (Modo demo - Instala llama-cpp-python para usar el modelo completo)",
                "Eso suena bien. (Modo demo - Para usar el modelo GGUF, coloca un archivo .gguf en la carpeta modelo/)",
                "¡Qué interesante! (Modo demostración - El agente modelo está listo pero sin modelo)",
                "Entiendo. (Modo demo - Puedes descargar TinyLlama para probar el modelo real)"
            ]
            respuesta = random.choice(respuestas_demo)
        
        return {
            "response": respuesta,
            "confianza": 0.3,  # Confianza baja en modo demo
            "modo": "demo",
            "tipo": "modelo_demo"
        }
    
    def _construir_prompt(self, mensaje, contexto):
        """Construir prompt para el modelo"""
        prompt = "Eres Ania, una asistente amigable.\n"
        prompt += f"Usuario: {mensaje}\n"
        prompt += "Ania:"
        return prompt
    
    def _limpiar_respuesta(self, respuesta):
        """Limpiar respuesta generada"""
        respuesta = respuesta.replace("Ania:", "").strip()
        respuesta = respuesta.replace("Usuario:", "").strip()
        if len(respuesta) > 300:
            respuesta = respuesta[:300] + "..."
        return respuesta
    
    def get_estadisticas(self):
        """Obtener estadísticas del agente"""
        return {
            "nombre": self.nombre,
            "descripcion": self.descripcion,
            "modelos_disponibles": len(self.modelos_disponibles),
            "modelo_cargado": self.modelo_cargado,
            "modo_demo": self.modo_demo,
            "mensajes_procesados": self.estadisticas["mensajes_procesados"],
            "errores": self.estadisticas["errores"]
        }
    
    def get_confianza(self):
        """Calcular confianza del agente"""
        if self.modo_demo or not self.modelo_cargado:
            return 0.3  # Confianza baja en modo demo
        if self.estadisticas["errores"] > self.estadisticas["mensajes_procesados"] * 0.3:
            return 0.4  # Muchos errores
        return 0.8  # Confianza alta cuando funciona