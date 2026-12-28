"""
bases/agents/coffee_agent.py
Agente especialista en café y panadería.
"""

from typing import Dict, List, Any, Optional
import random
from datetime import datetime
from .base_agent import BaseAgent

class CoffeeAgent(BaseAgent):
    """
    Agente experto en café, métodos de preparación,
    tipos de granos, panadería y repostería.
    """
    
    def __init__(self, data_dir):
        super().__init__(
            agent_id="coffee_expert_001",
            name="Ania-Café ☕",
            description="Especialista en café de especialidad y pan artesanal",
            capabilities=[
                "café", "espresso", "pour-over", "barista", 
                "granos", "tueste", "pan", "masa madre", 
                "croissant", "postres", "recetas"
            ],
            data_dir=data_dir
        )
        
        # Base de conocimiento de café
        self.coffee_knowledge = self._load_coffee_knowledge()
        
    def _load_coffee_knowledge(self) -> Dict:
        """Cargar conocimiento especializado en café"""
        return {
            "beans": {
                "etíope": {
                    "región": "Yirgacheffe, Sidamo",
                    "notas": "Jazmín, cítricos, frutas tropicales",
                    "cuerpo": "Ligero",
                    "acidez": "Alta y brillante",
                    "mejor_metodo": "Pour-over, V60",
                    "historia": "Considerada la cuna del café arábica"
                },
                "colombiano": {
                    "región": "Huila, Nariño, Antioquia",
                    "notas": "Caramelo, nueces, chocolate",
                    "cuerpo": "Medio",
                    "acidez": "Media, balanceada",
                    "mejor_metodo": "Prensa francesa, espresso",
                    "historia": "Reconocido mundialmente por su calidad"
                },
                "brasileño": {
                    "región": "Minas Gerais, São Paulo",
                    "notas": "Chocolate, nueces, dulce",
                    "cuerpo": "Completo",
                    "acidez": "Baja",
                    "mejor_metodo": "Espresso, cafetera italiana",
                    "historia": "Mayor productor mundial"
                },
                "keniata": {
                    "región": "Monte Kenia",
                    "notas": "Vino tinto, frutos rojos, lima",
                    "cuerpo": "Medio",
                    "acidez": "Vibrante, compleja",
                    "mejor_metodo": "Pour-over, Kalita",
                    "historia": "Conocido por su proceso de lavado doble"
                },
                "indonesio": {
                    "región": "Sumatra, Java, Sulawesi",
                    "notas": "Especias, tierra, hierbas",
                    "cuerpo": "Muy completo",
                    "acidez": "Muy baja",
                    "mejor_metodo": "Prensa francesa, espresso",
                    "historia": "Procesamiento único 'Giling Basah'"
                }
            },
            "methods": {
                "pour-over": {
                    "nombre": "Pour-over (V60/Kalita)",
                    "dificultad": "Media",
                    "tiempo": "3-4 minutos",
                    "taza_resultante": "Limpia, aromática",
                    "consejos": "Agua a 92-96°C, molienda media-fina",
                    "origen": "Inventado en Alemania, perfeccionado en Japón"
                },
                "espresso": {
                    "nombre": "Espresso",
                    "dificultad": "Alta",
                    "tiempo": "25-30 segundos",
                    "taza_resultante": "Concentrada, cuerpo completo",
                    "consejos": "Presión 9 bares, molienda fina, 7-9 gramos",
                    "origen": "Italia, principios del siglo XX"
                },
                "french_press": {
                    "nombre": "Prensa Francesa",
                    "dificultad": "Baja",
                    "tiempo": "4 minutos",
                    "taza_resultante": "Cuerpo completo, aceites presentes",
                    "consejos": "Molienda gruesa, no presionar demasiado",
                    "origen": "Francia, 1929"
                },
                "aeropress": {
                    "nombre": "AeroPress",
                    "dificultad": "Media",
                    "tiempo": "2 minutos",
                    "taza_resultante": "Limpia, versátil",
                    "consejos": "Molienda media-fina, experimentar con recetas",
                    "origen": "EE.UU., 2005"
                }
            },
            "recipes": {
                "pan_masa_madre": {
                    "nombre": "Pan de Masa Madre",
                    "ingredientes": ["Harina", "Agua", "Sal", "Masa madre activa"],
                    "tiempo": "24-48 horas",
                    "dificultad": "Alta",
                    "consejos": "Paciencia, temperatura constante, pliegues cada 30 min"
                },
                "croissant": {
                    "nombre": "Croissant de Mantequilla",
                    "ingredientes": ["Harina", "Mantequilla", "Leche", "Levadura", "Azúcar", "Sal"],
                    "tiempo": "12-24 horas",
                    "dificultad": "Muy alta",
                    "consejos": "Mantequilla fría, dobleces perfectos, fermentación controlada"
                },
                "tiramisu": {
                    "nombre": "Tiramisú Clásico",
                    "ingredientes": ["Mascarpone", "Huevos", "Azúcar", "Café", "Bizcochos", "Cacao"],
                    "tiempo": "6 horas",
                    "dificultad": "Media",
                    "consejos": "Usar café espresso recién hecho, refrigerar bien"
                }
            }
        }
    
    def process_request(self, request: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Procesar solicitud relacionada con café
        """
        request_lower = request.lower()
        response_data = {
            "response": "",
            "confidence": 0.0,
            "requires_collaboration": False,
            "suggested_agents": [],
            "data": {}
        }
        
        # Detectar tipo de consulta
        if "granos" in request_lower or "tipos de café" in request_lower or "regiones" in request_lower:
            response_data = self._handle_beans_query(request_lower)
            
        elif "método" in request_lower or "preparación" in request_lower or "como hacer" in request_lower:
            response_data = self._handle_method_query(request_lower)
            
        elif "receta" in request_lower or "pan" in request_lower or "postre" in request_lower:
            response_data = self._handle_recipe_query(request_lower)
            
        elif "recomienda" in request_lower or "sugiere" in request_lower:
            response_data = self._handle_recommendation_query(request_lower, context)
            
        else:
            # Consulta general sobre café
            response_data = self._handle_general_query(request_lower)
        
        # Actualizar contexto
        self.update_context({
            "last_query": request,
            "query_type": response_data.get("type", "general"),
            "timestamp": datetime.now().isoformat()
        })
        
        return response_data
    
    def _handle_beans_query(self, query: str) -> Dict:
        """Manejar consultas sobre granos y regiones"""
        response = "☕ *sobre granos de café*\n\n"
        data = {"beans": {}}
        
        # Buscar grano específico
        for bean_name, bean_info in self.coffee_knowledge["beans"].items():
            if bean_name in query:
                response += f"**{bean_name.capitalize()}**\n"
                response += f"🌍 Región: {bean_info['región']}\n"
                response += f"👃 Notas: {bean_info['notas']}\n"
                response += f"⚖️ Cuerpo: {bean_info['cuerpo']}\n"
                response += f"📊 Acidez: {bean_info['acidez']}\n"
                response += f"☕ Mejor método: {bean_info['mejor_metodo']}\n"
                response += f"📖 {bean_info['historia']}\n"
                data["beans"][bean_name] = bean_info
                break
        else:
            # Si no se encuentra específico, dar lista general
            response += "**Principales regiones productoras:**\n\n"
            for bean_name, bean_info in self.coffee_knowledge["beans"].items():
                response += f"• **{bean_name.capitalize()}**: {bean_info['notas'][:50]}...\n"
                data["beans"][bean_name] = {"nombre": bean_name, "notas": bean_info['notas'][:50]}
        
        return {
            "response": response,
            "confidence": 0.9,
            "requires_collaboration": False,
            "suggested_agents": [],
            "data": data,
            "type": "beans"
        }
    
    def _handle_method_query(self, query: str) -> Dict:
        """Manejar consultas sobre métodos de preparación"""
        response = "☕ *sobre métodos de preparación*\n\n"
        data = {"methods": {}}
        
        for method_name, method_info in self.coffee_knowledge["methods"].items():
            if method_name in query or method_info["nombre"].lower() in query:
                response += f"**{method_info['nombre']}**\n"
                response += f"📊 Dificultad: {method_info['dificultad']}\n"
                response += f"⏱️ Tiempo: {method_info['tiempo']}\n"
                response += f"☕ Taza resultante: {method_info['taza_resultante']}\n"
                response += f"💡 Consejo: {method_info['consejos']}\n"
                response += f"📜 Origen: {method_info['origen']}\n"
                data["methods"][method_name] = method_info
                break
        else:
            # Lista general
            response += "**Métodos de preparación:**\n\n"
            for method_name, method_info in self.coffee_knowledge["methods"].items():
                response += f"• **{method_info['nombre']}**: {method_info['taza_resultante']}\n"
                data["methods"][method_name] = {"nombre": method_info["nombre"]}
        
        return {
            "response": response,
            "confidence": 0.85,
            "requires_collaboration": False,
            "suggested_agents": [],
            "data": data,
            "type": "methods"
        }
    
    def _handle_recipe_query(self, query: str) -> Dict:
        """Manejar consultas sobre recetas"""
        response = "🍞 *recetas y preparaciones*\n\n"
        data = {"recipes": {}}
        
        for recipe_name, recipe_info in self.coffee_knowledge["recipes"].items():
            if recipe_name in query or recipe_info["nombre"].lower() in query:
                response += f"**{recipe_info['nombre']}**\n"
                response += f"⏱️ Tiempo: {recipe_info['tiempo']}\n"
                response += f"📊 Dificultad: {recipe_info['dificultad']}\n"
                response += f"🥘 Ingredientes: {', '.join(recipe_info['ingredientes'])}\n"
                response += f"💡 Consejo: {recipe_info['consejos']}\n"
                data["recipes"][recipe_name] = recipe_info
                break
        else:
            response += "**Recetas disponibles:**\n\n"
            for recipe_name, recipe_info in self.coffee_knowledge["recipes"].items():
                response += f"• **{recipe_info['nombre']}** ({recipe_info['dificultad']})\n"
        
        return {
            "response": response,
            "confidence": 0.8,
            "requires_collaboration": False,
            "suggested_agents": [],
            "data": data,
            "type": "recipes"
        }
    
    def _handle_recommendation_query(self, query: str, context: Dict) -> Dict:
        """Manejar solicitudes de recomendación"""
        response = "🔍 *recomendación personalizada*\n\n"
        
        # Analizar preferencias del contexto
        mood = context.get("mood", "neutral")
        time_of_day = datetime.now().hour
        
        if 5 <= time_of_day < 12:
            response += "**🌅 Para empezar el día:**\n"
            response += "• Café: Etiope Yirgacheffe en pour-over - energía y claridad\n"
            response += "• Acompañamiento: Croissant de mantequilla recién horneado\n"
        elif 12 <= time_of_day < 17:
            response += "**☀️ Para la tarde:**\n"
            response += "• Café: Colombiano Huila en prensa francesa - equilibrado\n"
            response += "• Acompañamiento: Tiramisú clásico\n"
        else:
            response += "**🌙 Para la noche:**\n"
            response += "• Café: Descafeinado o infusiones\n"
            response += "• Acompañamiento: Pan de masa madre con aceite de oliva\n"
        
        if mood in ["triste", "estresado"]:
            response += "\n💝 **Extra de confort:** Prueba un latte con canela, reconfortante como un abrazo"
        
        return {
            "response": response,
            "confidence": 0.7,
            "requires_collaboration": True,
            "suggested_agents": ["emotional_agent"],
            "data": {"recommendation_type": "personalized"},
            "type": "recommendation"
        }
    
    def _handle_general_query(self, query: str) -> Dict:
        """Manejar consultas generales sobre café"""
        responses = [
            "El café es más que una bebida, es un ritual. Como preparar un buen pour-over requiere atención y paciencia. ¿Sabías que cada grano cuenta una historia?",
            "Los granos de café son como personajes de anime: cada uno tiene su origen, su personalidad y su forma única de brillar. El etíope es el protagonista alegre, el indonesio el misterioso...",
            "Preparar café es como programar: necesitas los parámetros correctos (temperatura, molienda, tiempo) para obtener el resultado perfecto.",
            "La masa madre es como un slime: vive, respira y necesita alimentación regular para mantenerse activa y producir buen pan."
        ]
        
        return {
            "response": random.choice(responses),
            "confidence": 0.6,
            "requires_collaboration": False,
            "suggested_agents": [],
            "data": {},
            "type": "general"
        }
    
    def get_specialization_info(self) -> Dict[str, Any]:
        """Obtener información de especialización"""
        return {
            "beans_count": len(self.coffee_knowledge["beans"]),
            "methods_count": len(self.coffee_knowledge["methods"]),
            "recipes_count": len(self.coffee_knowledge["recipes"]),
            "specialties": ["Cafés de origen", "Métodos manuales", "Panadería artesanal"],
            "recommendation_accuracy": self.confidence_levels.get("recommendations", 0.5)
        }