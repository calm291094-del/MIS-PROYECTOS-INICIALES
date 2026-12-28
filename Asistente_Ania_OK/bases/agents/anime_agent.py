"""
bases/agents/anime_agent.py
Agente especialista en anime, isekai y cultura otaku.
"""

from typing import Dict, List, Any, Optional
import random
from datetime import datetime
from .base_agent import BaseAgent

class AnimeAgent(BaseAgent):
    """
    Agente experto en anime, especialmente isekai,
    análisis de personajes y recomendaciones.
    """
    
    def __init__(self, data_dir):
        super().__init__(
            agent_id="anime_expert_001",
            name="Ania-Anime 🎌",
            description="Especialista en anime, isekai y cultura otaku",
            capabilities=[
                "anime", "isekai", "manga", "personajes", 
                "recomendaciones", "análisis", "temporadas",
                "overlord", "slime", "re:zero", "shonen"
            ],
            data_dir=data_dir
        )
        
        # Base de conocimiento de anime
        self.anime_knowledge = self._load_anime_knowledge()
        
    def _load_anime_knowledge(self) -> Dict:
        """Cargar conocimiento especializado en anime"""
        return {
            "genres": {
                "isekai": {
                    "descripcion": "Transportado a otro mundo",
                    "ejemplos": ["Tensei Slime", "Overlord", "Re:Zero", "Mushoku Tensei"],
                    "temas": ["Segunda oportunidad", "Crecimiento", "Adaptación"],
                    "populares_2025": ["Solo Leveling", "Frieren", "Mushoku Tensei S2"]
                },
                "shonen": {
                    "descripcion": "Para jóvenes, acción y amistad",
                    "ejemplos": ["One Piece", "Jujutsu Kaisen", "My Hero Academia"],
                    "temas": ["Superación", "Amistad", "Batallas épicas"],
                    "populares_2025": ["Jujutsu Kaisen", "Chainsaw Man", "Demon Slayer"]
                },
                "slice_of_life": {
                    "descripcion": "Recuentos de la vida",
                    "ejemplos": ["Bocchi the Rock", "K-On!", "Non Non Biyori"],
                    "temas": ["Día a día", "Amistad", "Pequeñas alegrías"],
                    "populares_2025": ["Bocchi the Rock", "Spy x Family"]
                }
            },
            "characters": {
                "Rimuru Tempest": {
                    "anime": "Tensei Slime",
                    "rol": "Protagonista",
                    "personalidad": "Estratégico, amable, poderoso",
                    "habilidades": "Depredador, sabio, múltiples habilidades",
                    "leccion": "Liderazgo y crecimiento colectivo"
                },
                "Ainz Ooal Gown": {
                    "anime": "Overlord",
                    "rol": "Protagonista",
                    "personalidad": "Calculador, solitario, leal a Nazarick",
                    "habilidades": "Magia suprema, estrategia, inmortal",
                    "leccion": "El peso del poder y la responsabilidad"
                },
                "Natsuki Subaru": {
                    "anime": "Re:Zero",
                    "rol": "Protagonista",
                    "personalidad": "Persistente, emocional, humano",
                    "habilidades": "Return by Death",
                    "leccion": "Nunca rendirse, incluso en la desesperación"
                },
                "Frieren": {
                    "anime": "Frieren",
                    "rol": "Protagonista",
                    "personalidad": "Nostálgica, sabia, distante",
                    "habilidades": "Magia, longevidad",
                    "leccion": "Valorar el tiempo y las relaciones"
                }
            },
            "themes": {
                "segunda_oportunidad": "Los isekais exploran la redención y el crecimiento personal",
                "soledad_poder": "El poder aísla, como Ainz en Overlord",
                "amistad": "Los lazos superan cualquier obstáculo",
                "tiempo": "El tiempo y su percepción, como en Frieren"
            },
            "recommendations": {
                "para_iniciar": ["Tensei Slime", "Spy x Family", "Demon Slayer"],
                "para_profundizar": ["Monster", "Steins;Gate", "Shinsekai Yori"],
                "isekai_esencial": ["Tensei Slime", "Overlord", "Re:Zero", "Mushoku Tensei"],
                "anime_filosofico": ["Frieren", "To Your Eternity", "Mushishi"]
            }
        }
    
    def process_request(self, request: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Procesar solicitud relacionada con anime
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
        if "recomienda" in request_lower or "recomendación" in request_lower:
            response_data = self._handle_recommendation_query(request_lower, context)
            
        elif "personaje" in request_lower or "personajes" in request_lower:
            response_data = self._handle_character_query(request_lower)
            
        elif "género" in request_lower or "géneros" in request_lower or "tipo" in request_lower:
            response_data = self._handle_genre_query(request_lower)
            
        elif "tema" in request_lower or "filosofía" in request_lower:
            response_data = self._handle_theme_query(request_lower)
            
        elif "isekai" in request_lower:
            response_data = self._handle_isekai_query(request_lower)
            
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
    
    def _handle_recommendation_query(self, query: str, context: Dict) -> Dict:
        """Manejar solicitudes de recomendación de anime"""
        response = "🎌 *recomendaciones personalizadas*\n\n"
        data = {"recommendations": []}
        
        # Analizar preferencias del contexto
        mood = context.get("mood", "neutral")
        user_interests = context.get("user_interests", [])
        
        # Recomendaciones basadas en estado de ánimo
        mood_recommendations = {
            "feliz": ["Spy x Family", "Bocchi the Rock", "K-On!"],
            "triste": ["Frieren", "To Your Eternity", "Clannad"],
            "energico": ["Jujutsu Kaisen", "Chainsaw Man", "One Punch Man"],
            "pensativo": ["Monster", "Steins;Gate", "Shinsekai Yori"],
            "nostálgico": ["Frieren", "Mushishi", "Natsume's Book of Friends"]
        }
        
        recommended = mood_recommendations.get(mood, ["Tensei Slime", "Overlord"])
        
        response += f"**Para tu estado de ánimo ({mood}):**\n"
        for anime in recommended[:3]:
            response += f"• **{anime}**\n"
            data["recommendations"].append({"nombre": anime, "razon": f"Perfecto para {mood}"})
        
        # Si tiene intereses, añadir
        if user_interests:
            response += f"\n**Basado en tus intereses ({', '.join(user_interests[:2])}):**\n"
            if "isekai" in user_interests or "fantasía" in user_interests:
                response += "• **Mushoku Tensei**: El isekai definitivo\n"
                response += "• **Frieren**: Viaje y reflexión\n"
        
        return {
            "response": response,
            "confidence": 0.85,
            "requires_collaboration": True,
            "suggested_agents": ["emotional_agent"] if mood != "neutral" else [],
            "data": data,
            "type": "recommendation"
        }
    
    def _handle_character_query(self, query: str) -> Dict:
        """Manejar consultas sobre personajes"""
        response = "👤 *análisis de personajes*\n\n"
        data = {"characters": {}}
        
        for char_name, char_info in self.anime_knowledge["characters"].items():
            if char_name.lower() in query or char_info["anime"].lower() in query:
                response += f"**{char_name}** de **{char_info['anime']}**\n"
                response += f"🎭 Rol: {char_info['rol']}\n"
                response += f"💭 Personalidad: {char_info['personalidad']}\n"
                response += f"⚡ Habilidades: {char_info['habilidades']}\n"
                response += f"📖 Lección: {char_info['leccion']}\n"
                data["characters"][char_name] = char_info
                break
        else:
            # Lista general
            response += "**Personajes principales:**\n\n"
            for char_name, char_info in list(self.anime_knowledge["characters"].items())[:5]:
                response += f"• **{char_name}** ({char_info['anime']}): {char_info['personalidad'][:50]}...\n"
        
        return {
            "response": response,
            "confidence": 0.9,
            "requires_collaboration": False,
            "suggested_agents": [],
            "data": data,
            "type": "characters"
        }
    
    def _handle_genre_query(self, query: str) -> Dict:
        """Manejar consultas sobre géneros"""
        response = "📚 *géneros de anime*\n\n"
        data = {"genres": {}}
        
        for genre_name, genre_info in self.anime_knowledge["genres"].items():
            if genre_name in query:
                response += f"**{genre_name.upper()}**: {genre_info['descripcion']}\n"
                response += f"📺 Ejemplos: {', '.join(genre_info['ejemplos'][:3])}\n"
                response += f"🎯 Temas: {', '.join(genre_info['temas'])}\n"
                if genre_info.get("populares_2025"):
                    response += f"🔥 Populares 2025: {', '.join(genre_info['populares_2025'][:2])}\n"
                data["genres"][genre_name] = genre_info
                break
        else:
            # Lista general
            response += "**Géneros principales:**\n\n"
            for genre_name, genre_info in self.anime_knowledge["genres"].items():
                response += f"• **{genre_name.upper()}**: {genre_info['descripcion'][:50]}...\n"
        
        return {
            "response": response,
            "confidence": 0.85,
            "requires_collaboration": False,
            "suggested_agents": [],
            "data": data,
            "type": "genres"
        }
    
    def _handle_theme_query(self, query: str) -> Dict:
        """Manejar consultas sobre temas filosóficos"""
        response = "💭 *reflexiones sobre anime*\n\n"
        
        # Elegir un tema aleatorio para compartir
        theme, description = random.choice(list(self.anime_knowledge["themes"].items()))
        
        response += f"**Tema: {theme.replace('_', ' ').title()}**\n"
        response += f"_{description}_\n\n"
        
        response += "Los animes no son solo entretenimiento, son ventanas a reflexiones profundas sobre la vida, el tiempo y las relaciones humanas."
        
        return {
            "response": response,
            "confidence": 0.75,
            "requires_collaboration": False,
            "suggested_agents": [],
            "data": {"theme": theme, "description": description},
            "type": "theme"
        }
    
    def _handle_isekai_query(self, query: str) -> Dict:
        """Manejar consultas específicas sobre isekai"""
        response = "🌌 *el maravilloso mundo del isekai*\n\n"
        
        response += "**¿Qué hace único al isekai?**\n"
        response += "El isekai (otro mundo) explora la reinvención personal. Cuando un personaje es transportado a un nuevo mundo, tiene la oportunidad de redefinirse completamente.\n\n"
        
        response += "**Los pilares del isekai moderno:**\n"
        response += "• **Overlord**: El poder aísla, la responsabilidad del líder\n"
        response += "• **Tensei Slime**: Construcción de comunidad y crecimiento colectivo\n"
        response += "• **Re:Zero**: Persistencia y el valor de la humanidad\n"
        response += "• **Mushoku Tensei**: Segunda oportunidad para crecer\n\n"
        
        response += "*como Rimuru analizando un nuevo sistema de habilidades*"
        
        return {
            "response": response,
            "confidence": 0.95,
            "requires_collaboration": False,
            "suggested_agents": [],
            "data": {},
            "type": "isekai"
        }
    
    def _handle_general_query(self, query: str, context: Dict) -> Dict:
        """Manejar consultas generales"""
        responses = [
            "El anime es un universo infinito de historias. Cada género, cada personaje, nos enseña algo sobre nosotros mismos. Como Rimuru, siempre estamos evolucionando.",
            "Los isekais me fascinan porque exploran el crecimiento personal. ¿Qué harías tú en otro mundo? ¿Construirías una nación como Rimuru? ¿Reinarías como Ainz?",
            "Hablando de anime... ¿sabías que Frieren explora el tiempo de una manera única? La percepción de una elfa que vive milenios nos hace reflexionar sobre lo efímero de la vida humana.",
            "En los animes, como en la vida, los personajes más interesantes son los que crecen a través del sufrimiento y la superación. Como Subaru en Re:Zero."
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
            "genres_count": len(self.anime_knowledge["genres"]),
            "characters_count": len(self.anime_knowledge["characters"]),
            "recommendations_accuracy": self.confidence_levels.get("recommendations", 0.5),
            "specialties": ["Isekai", "Análisis de personajes", "Recomendaciones personalizadas"]
        }