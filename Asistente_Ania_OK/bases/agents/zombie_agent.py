"""
bases/agents/zombie_agent.py

Agente especialista en zombies, apocalipsis y supervivencia.
"""

from typing import Dict, List, Any, Optional
import random
from datetime import datetime
from .base_agent import BaseAgent

class ZombieAgent(BaseAgent):
    """
    Agente experto en zombies, reglas de supervivencia y análisis de series.
    """

    def __init__(self, data_dir):
        super().__init__(
            agent_id="zombie_expert_001",
            name="Ania-Zombie 🧟",
            description="Especialista en apocalipsis zombie y supervivencia",
            capabilities=[
                "zombie", "apocalipsis", "supervivencia",
                "reglas", "walking dead", "zombieland"
            ],
            data_dir=data_dir
        )

        # Base de conocimiento zombie
        self.zombie_knowledge = self._load_zombie_knowledge()

    def _load_zombie_knowledge(self) -> Dict:
        """Cargar conocimiento especializado en zombies"""
        return {
            "rules": {
                "1": {"name": "Cardio", "description": "Los lentos son los primeros en caer. Mantente en forma."},
                "2": {"name": "Double Tap", "description": "Nunca asumas que un zombie está muerto. Un segundo disparo lo confirma."},
                "3": {"name": "Cuidado con los baños", "description": "Siempre revisa los lugares cerrados. Los zombies pueden estar en cualquier parte."},
                "4": {"name": "Cinturón de seguridad", "description": "Los accidentes de auto son evitables. Ponte el cinturón, incluso en un apocalipsis."},
                "6": {"name": "Disfruta las pequeñas cosas", "description": "Un buen café, una charla, un momento de paz. Son los que hacen la vida digna."},
                "7": {"name": "Viaja ligero", "description": "Lleva solo lo esencial. La movilidad es supervivencia."},
                "15": {"name": "Siempre lucha cuerpo a cuerpo", "description": "Cuando no queden balas, necesitas saber pelear."},
                "17": {"name": "No seas un héroe", "description": "Los héroes terminan muertos. Sé inteligente, no valiente."},
                "18": {"name": "Limita tu espacio", "description": "Conoce tu territorio. La familiaridad es seguridad."},
                "22": {"name": "Cuando tengas dudas, usa las piernas", "description": "Correr siempre es una opción válida."},
                "31": {"name": "Comprueba la retaguardia", "description": "Vigila tus espaldas. La amenaza puede venir de donde menos esperas."},
                "32": {"name": "Disfruta el viaje", "description": "Si vas a sobrevivir, al menos diviértete."}
            },
            "series": {
                "The Walking Dead": {
                    "descripcion": "El clásico moderno. Un grupo de supervivientes en un mundo post-apocalíptico.",
                    "mejores_temporadas": [1, 2, 3, 4, 5],
                    "personajes_clave": ["Rick Grimes", "Daryl Dixon", "Michonne"]
                },
                "Zombieland": {
                    "descripcion": "Comedia de supervivencia con reglas memorables.",
                    "personajes_clave": ["Columbus", "Tallahassee", "Wichita", "Little Rock"],
                    "reglas_famosas": ["Cardio", "Double Tap", "Cinturón de seguridad"]
                },
                "All of Us Are Dead": {
                    "descripcion": "Zombies en una escuela coreana. Jóvenes, rápidos y aterradores.",
                    "tema_principal": "La supervivencia juvenil y la lucha por la humanidad."
                }
            },
            "survival_tips": [
                "Siempre ten una mochila de emergencia con agua, comida no perecedera y un botiquín.",
                "Los lugares altos son más seguros. Da mejor visibilidad y tiempo de reacción.",
                "El ruido atrae a los zombies. Muévete en silencio y comunícate con señas.",
                "Nunca confíes en un extraño al 100%. La desesperación hace cosas terribles.",
                "Las armas blancas son silenciosas, pero te ponen en peligro. Elige sabiamente."
            ],
            "philosophy": {
                "humanidad": "Lo que nos hace humanos no es sobrevivir, sino cómo lo hacemos.",
                "comunidad": "La soledad es una sentencia de muerte. La comunidad es esperanza.",
                "esperanza": "Incluso en el peor escenario, encontrar una razón para seguir es vital."
            }
        }

    def process_request(self, request: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Procesar solicitud relacionada con zombies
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
        if "regla" in request_lower:
            response_data = self._handle_rules_query(request_lower)
        elif "consejo" in request_lower or "tip" in request_lower:
            response_data = self._handle_tips_query(request_lower)
        elif "filosofía" in request_lower or "reflexión" in request_lower:
            response_data = self._handle_philosophy_query(request_lower)
        elif "serie" in request_lower or "walking dead" in request_lower or "zombieland" in request_lower:
            response_data = self._handle_series_query(request_lower)
        else:
            # Consulta general
            response_data = self._handle_general_query(request_lower, context)

        # Actualizar contexto
        self.update_context({
            "last_query": request,
            "query_type": response_data.get("type", "general"),
            "timestamp": datetime.now().isoformat()
        })

        return response_data

    def _handle_rules_query(self, query: str) -> Dict:
        """Manejar consultas sobre reglas de supervivencia"""
        response = "🧟 *Reglas de supervivencia zombie*\n\n"
        data = {"rules": {}}

        # Buscar regla específica por número o nombre
        import re
        rule_num_match = re.search(r'regla\s*(\d+)', query)
        if rule_num_match:
            rule_num = rule_num_match.group(1)
            if rule_num in self.zombie_knowledge["rules"]:
                rule = self.zombie_knowledge["rules"][rule_num]
                response += f"**Regla #{rule_num}: {rule['name']}**\n"
                response += f"_{rule['description']}_\n"
                data["rules"][rule_num] = rule
            else:
                response += f"No tengo registro de la Regla #{rule_num}... ¿es una nueva?\n"
        else:
            # Mostrar algunas reglas famosas
            famous_rules = ["1", "2", "3", "4", "6", "18", "22", "31", "32"]
            response += "**Algunas reglas esenciales:**\n"
            for num in famous_rules:
                if num in self.zombie_knowledge["rules"]:
                    rule = self.zombie_knowledge["rules"][num]
                    response += f"• **#{num} {rule['name']}**: {rule['description']}\n"
                    data["rules"][num] = rule

        return {
            "response": response,
            "confidence": 0.95,
            "requires_collaboration": False,
            "suggested_agents": [],
            "data": data,
            "type": "rules"
        }

    def _handle_tips_query(self, query: str) -> Dict:
        """Manejar consultas sobre consejos de supervivencia"""
        response = "🧟 *Consejos para sobrevivir*\n\n"

        # Dar un consejo aleatorio o uno específico
        if "aleatorio" in query:
            tip = random.choice(self.zombie_knowledge["survival_tips"])
            response += f"• {tip}\n"
        else:
            response += "**Consejos clave:**\n"
            for tip in self.zombie_knowledge["survival_tips"][:3]:
                response += f"• {tip}\n"

        return {
            "response": response,
            "confidence": 0.9,
            "requires_collaboration": False,
            "suggested_agents": [],
            "data": {"tips": self.zombie_knowledge["survival_tips"][:3]},
            "type": "tips"
        }

    def _handle_series_query(self, query: str) -> Dict:
        """Manejar consultas sobre series de zombies"""
        response = "🧟 *Análisis de series zombie*\n\n"
        data = {"series": {}}

        for series_name, series_info in self.zombie_knowledge["series"].items():
            if series_name.lower() in query:
                response += f"**{series_name}**\n"
                response += f"_{series_info['descripcion']}_\n"
                if 'personajes_clave' in series_info:
                    response += f"🎭 Personajes: {', '.join(series_info['personajes_clave'])}\n"
                if 'mejores_temporadas' in series_info:
                    response += f"📺 Mejores temps: {', '.join(map(str, series_info['mejores_temporadas']))}\n"
                data["series"][series_name] = series_info
                break
        else:
            # Lista general
            response += "**Series recomendadas:**\n"
            for name, info in self.zombie_knowledge["series"].items():
                response += f"• **{name}**: {info['descripcion'][:50]}...\n"
                data["series"][name] = {"nombre": name, "descripcion": info['descripcion'][:50]}

        return {
            "response": response,
            "confidence": 0.85,
            "requires_collaboration": False,
            "suggested_agents": [],
            "data": data,
            "type": "series"
        }

    def _handle_philosophy_query(self, query: str) -> Dict:
        """Manejar consultas filosóficas sobre el apocalipsis"""
        response = "🧟 *Reflexiones sobre el fin del mundo*\n\n"

        philosophy = self.zombie_knowledge["philosophy"]
        topic = random.choice(list(philosophy.keys()))
        response += f"**{topic.capitalize()}**\n"
        response += f"_{philosophy[topic]}_\n\n"
        response += "En un mundo de muertos vivientes, lo que nos mantiene vivos es nuestra humanidad. Nunca la pierdas."

        return {
            "response": response,
            "confidence": 0.8,
            "requires_collaboration": True,
            "suggested_agents": ["emotional_agent"],
            "data": {"philosophy": philosophy},
            "type": "philosophy"
        }

    def _handle_general_query(self, query: str, context: Dict) -> Dict:
        """Manejar consultas generales sobre zombies"""
        responses = [
            "Los zombies son como los problemas que ignoramos: se acumulan y nos persiguen. ¡Aplica la Regla #2: Double Tap!",
            "En un apocalipsis zombie, lo importante no es solo sobrevivir, sino mantener la humanidad. Como en The Walking Dead, las personas son el verdadero peligro.",
            "¿Sabías que la Regla #6 es mi favorita? 'Disfruta las pequeñas cosas'. Incluso en el caos, un café caliente vale la pena.",
            "Los zombies me enseñaron que la preparación es clave. ¿Tienes tu mochila de emergencia? Yo siempre tengo café listo."
        ]

        return {
            "response": random.choice(responses),
            "confidence": 0.7,
            "requires_collaboration": False,
            "suggested_agents": [],
            "data": {},
            "type": "general"
        }

    def get_specialization_info(self) -> Dict[str, Any]:
        """Obtener información de especialización"""
        return {
            "rules_count": len(self.zombie_knowledge["rules"]),
            "series_count": len(self.zombie_knowledge["series"]),
            "specialties": ["Reglas de Zombieland", "Análisis de series", "Supervivencia práctica"]
        }