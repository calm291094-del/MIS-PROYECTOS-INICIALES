"""
bases/mission_system.py
Sistema de misiones para Ania - VERSIÓN CORREGIDA
"""
import json
import random
import threading
import time
import logging
from datetime import datetime, timedelta
from pathlib import Path


class MissionSystem:
    """
    Sistema de misiones, logros y estados de ánimo
    """

    def __init__(self, data_dir="data"):
        """
        Inicializar sistema de misiones

        Args:
            data_dir: Directorio para datos persistentes
        """
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)

        # Archivos
        self.missions_file = self.data_dir / "missions.json"
        self.mood_file = self.data_dir / "mood_history.json"

        # LOGGER
        self.logger = logging.getLogger("MissionSystem")
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
            self.logger.setLevel(logging.INFO)

        # Referencias
        self.level_system = None

        # Cargar datos
        self.missions = self._load_missions()
        self.mood_history = self._load_mood_history()

        # Estado actual
        self.current_mood = "feliz"

        self.logger.info(f"✅ MissionSystem inicializado")

        self.last_reset_date = datetime.now().date()
        self.check_daily_reset()


    def _load_missions(self):
        """Cargar misiones"""
        default_missions = {
            "missions": {
                "daily": [
                    {
                        "id": "daily_chat",
                        "name": "💬 Conversación Diaria",
                        "description": "Chatea con Ania al menos 3 veces",
                        "reward": {"xp": 25, "coins": 10},
                        "objective": {"type": "chat", "count": 3},
                        "progress": 0,
                        "completed": False
                    },
                    {
                        "id": "daily_coffee",
                        "name": "☕ Ritual Matutino",
                        "description": "Habla de café con Ania",
                        "reward": {"xp": 15, "coins": 5},
                        "objective": {"type": "topic", "topic": "cafe", "count": 1},
                        "progress": 0,
                        "completed": False
                    },
                    {
                        "id": "daily_water",
                        "name": "💧 Hidratación",
                        "description": "Recuerda beber agua",
                        "reward": {"xp": 10, "coins": 3},
                        "objective": {"type": "reminder", "count": 1},
                        "progress": 0,
                        "completed": False
                    }
                ],
                "weekly": [
                    {
                        "id": "weekly_talk",
                        "name": "🎌 Semana Anime",
                        "description": "Habla de anime 5 veces en la semana",
                        "reward": {"xp": 100, "coins": 50},
                        "objective": {"type": "topic", "topic": "anime", "count": 5},
                        "progress": 0,
                        "completed": False
                    }
                ],
                "achievements": [
                    {
                        "id": "achieve_level_5",
                        "name": "🏆 Nivel 5",
                        "description": "Alcanza el nivel 5",
                        "reward": {"xp": 200, "coins": 100},
                        "objective": {"type": "level", "level": 5},
                        "completed": False
                    },
                    {
                        "id": "achieve_streak_7",
                        "name": "🔥 Racha de 7 días",
                        "description": "Usa Ania 7 días seguidos",
                        "reward": {"xp": 300, "coins": 150},
                        "objective": {"type": "streak", "days": 7},
                        "completed": False
                    }
                ]
            },
            "completed": [],
            "stats": {
                "total_completed": 0,
                "daily_streak": 0,
                "active_missions": 0,
                "daily_missions": 0,
                "weekly_missions": 0,
                "achievements": 0
            }
        }

        if self.missions_file.exists():
            try:
                with open(self.missions_file, 'r', encoding='utf-8') as f:
                    loaded = json.load(f)
                    # Asegurar estructura
                    for key in default_missions:
                        if key not in loaded:
                            loaded[key] = default_missions[key]
                    return loaded
            except Exception as e:
                self.logger.error(f"Error cargando misiones: {e}")
                return default_missions

        # Guardar misiones por defecto
        try:
            with open(self.missions_file, 'w', encoding='utf-8') as f:
                json.dump(default_missions, f, indent=2, ensure_ascii=False)
        except Exception as e:
            self.logger.error(f"Error guardando misiones: {e}")

        return default_missions

    def _load_mood_history(self):
        """Cargar historial de estados de ánimo"""
        default_history = {
            "current_mood": "feliz",
            "history": [],
            "changes": 0
        }

        if self.mood_file.exists():
            try:
                with open(self.mood_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                self.logger.error(f"Error cargando historial de ánimo: {e}")
                return default_history

        return default_history

    def save_missions(self):
        """Guardar misiones"""
        try:
            with open(self.missions_file, 'w', encoding='utf-8') as f:
                json.dump(self.missions, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            self.logger.error(f"Error guardando misiones: {e}")
            return False

    def save_mood_history(self):
        """Guardar historial de ánimo"""
        try:
            with open(self.mood_file, 'w', encoding='utf-8') as f:
                json.dump(self.mood_history, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            self.logger.error(f"Error guardando historial de ánimo: {e}")
            return False

    # ==================== MISIONES ====================

    def check_mission_completion(self, mission_type, target=None, value=1):
        """
        Verificar progreso de misiones

        Args:
            mission_type: Tipo de misión (chat, topic, reminder, level, streak)
            target: Objetivo específico
            value: Valor a incrementar

        Returns:
            list: Misiones completadas
        """
        self.check_daily_reset()
        completed = []

        for category, missions in self.missions.get("missions", {}).items():
            for mission in missions:
                # Verificar si ya está completada
                if mission.get("completed") or mission["id"] in self.missions.get("completed", []):
                    continue

                # Verificar objetivo
                objective = mission.get("objective", {})

                if objective.get("type") == mission_type:
                    if self._check_mission_objective(mission, objective, target, value):
                        self._complete_mission(mission)
                        completed.append(mission)

        return completed

    def _check_mission_objective(self, mission, objective, target, value):
        """Verificar si se cumple el objetivo"""
        try:
            obj_type = objective.get("type")

            # Misión de chat
            if obj_type == "chat":
                mission["progress"] = mission.get("progress", 0) + value
                return mission["progress"] >= objective.get("count", 1)

            # Misión de tema
            elif obj_type == "topic":
                if target == objective.get("topic"):
                    mission["progress"] = mission.get("progress", 0) + value
                return mission["progress"] >= objective.get("count", 1)

            # Misión de recordatorio
            elif obj_type == "reminder":
                mission["progress"] = mission.get("progress", 0) + value
                return mission["progress"] >= objective.get("count", 1)

            # Misión de nivel
            elif obj_type == "level":
                try:
                    current_level = int(target) if target else 0
                    required_level = int(objective.get("level", 0))
                    if current_level >= required_level:
                        return True
                except:
                    pass
                return False

            # Misión de racha
            elif obj_type == "streak":
                try:
                    current_streak = int(target) if target else 0
                    required_days = int(objective.get("days", 0))
                    if current_streak >= required_days:
                        return True
                except:
                    pass
                return False

            return False

        except Exception as e:
            self.logger.error(f"Error verificando misión: {e}")
            return False

    def _complete_mission(self, mission):
        """Completar una misión"""
        mission["completed"] = True
        mission["completed_date"] = datetime.now().isoformat()

        if "completed" not in self.missions:
            self.missions["completed"] = []
        self.missions["completed"].append(mission["id"])

        if "stats" not in self.missions:
            self.missions["stats"] = {"total_completed": 0}
        self.missions["stats"]["total_completed"] = self.missions["stats"].get("total_completed", 0) + 1

        self.logger.info(f"🎯 Misión completada: {mission['name']}")

        # Ganar XP si hay level_system
        if self.level_system:
            try:
                reward = mission.get("reward", {})
                xp = reward.get("xp", 0)
                if xp > 0:
                    self.level_system.add_experience(xp, "mission", f"Misión: {mission['name']}")
            except Exception as e:
                self.logger.error(f"Error dando XP: {e}")

        self.save_missions()

    def _get_active_missions(self):
        """Obtener misiones activas"""
        active = []
        for category, missions in self.missions.get("missions", {}).items():
            for mission in missions:
                if not mission.get("completed") and mission["id"] not in self.missions.get("completed", []):
                    # Calcular progreso
                    progress = mission.get("progress", 0)
                    total = mission.get("objective", {}).get("count", 1)
                    if mission.get("objective", {}).get("type") in ["level", "streak"]:
                        percentage = 100 if mission.get("completed") else 0
                    else:
                        percentage = (progress / total * 100) if total > 0 else 0

                    active.append({
                        **mission,
                        "category": category,
                        "progress": progress,
                        "total": total,
                        "percentage": round(percentage, 1)
                    })
        return active

    def get_daily_missions(self):
        """Obtener misiones diarias activas"""
        return [
            m for m in self._get_active_missions()
            if m.get("category") == "daily"
        ]

    def get_weekly_missions(self):
        """Obtener misiones semanales activas"""
        return [
            m for m in self._get_active_missions()
            if m.get("category") == "weekly"
        ]

    def get_achievements(self):
        """Obtener logros"""
        return [
            m for m in self._get_active_missions()
            if m.get("category") == "achievements"
        ]

    def get_active_missions(self):
        """Obtener todas las misiones activas"""
        return self._get_active_missions()

    # ==================== ESTADOS DE ÁNIMO ====================

    def update_mood(self):
        """Actualizar estado de ánimo basado en factores"""
        hour = datetime.now().hour

        # Mañana: feliz/energética
        if 5 <= hour < 12:
            moods = ["feliz", "energica"]
        # Tarde: pensativa/tranquila
        elif 12 <= hour < 18:
            moods = ["pensativa", "tranquila"]
        # Noche: nostálgica/dormilona
        else:
            moods = ["nostalgica", "dormilona"]

        new_mood = random.choice(moods)

        if new_mood != self.current_mood:
            # Registrar cambio
            if "history" not in self.mood_history:
                self.mood_history["history"] = []
            self.mood_history["history"].append({
                "timestamp": datetime.now().isoformat(),
                "from": self.current_mood,
                "to": new_mood
            })
            self.mood_history["changes"] = self.mood_history.get("changes", 0) + 1
            self.current_mood = new_mood
            self.save_mood_history()

        return self.current_mood

    def get_mood_display_info(self):
        """Obtener información para mostrar - VERSIÓN CORREGIDA"""
        mood_info = {
            "feliz": {
                "emoji": "😊", 
                "color": "#FFD700",
                "description": "Hoy me siento especialmente alegre y positiva. ¡Como un café recién hecho por la mañana!",
                "effects": {"message_frequency": 1.0, "video_probability": 0.3}
            },
            "pensativa": {
                "emoji": "🤔", 
                "color": "#6C5B7B",
                "description": "Estoy reflexionando sobre la vida, el universo y el café. Momentos de introspección.",
                "effects": {"message_frequency": 0.8, "video_probability": 0.2}
            },
            "energica": {
                "emoji": "⚡", 
                "color": "#FF4500",
                "description": "¡Llena de energía! Perfecta para ser productiva y creativa.",
                "effects": {"message_frequency": 1.3, "video_probability": 0.5}
            },
            "dormilona": {
                "emoji": "😴", 
                "color": "#87CEEB",
                "description": "Zzz... el café aún no hace efecto. Modo descanso activado.",
                "effects": {"message_frequency": 0.6, "video_probability": 0.1}
            },
            "emocionada": {
                "emoji": "🎉", 
                "color": "#FF1493",
                "description": "¡Estoy tan emocionada! Como cuando sale un nuevo capítulo de mi anime favorito.",
                "effects": {"message_frequency": 1.4, "video_probability": 0.6}
            },
            "tranquila": {
                "emoji": "😌", 
                "color": "#98FB98",
                "description": "Todo está en calma. Momento perfecto para una conversación relajada.",
                "effects": {"message_frequency": 0.9, "video_probability": 0.2}
            },
            "nostalgica": {
                "emoji": "🥹", 
                "color": "#D2B48C",
                "description": "Recordando viejos tiempos... como el primer café de la mañana en la Academia Eden.",
                "effects": {"message_frequency": 0.7, "video_probability": 0.2}
            }
        }

        info = mood_info.get(self.current_mood, {
            "emoji": "😊", 
            "color": "#FFD700",
            "description": "Estado de ánimo normal.",
            "effects": {"message_frequency": 1.0, "video_probability": 0.3}
        })

        return {
            "state": self.current_mood,
            "display_name": self.current_mood.capitalize(),
            "emoji": info["emoji"],
            "color": info["color"],
            "description": info["description"],
            "effects": info["effects"]
        }

    def get_mood_effects(self):
        """
        Obtener efectos del estado de ánimo actual - NUEVO MÉTODO
        
        Returns:
            dict: Efectos del estado de ánimo
        """
        info = self.get_mood_display_info()
        return info.get("effects", {"message_frequency": 1.0, "video_probability": 0.3})

    def get_mood_message(self, msg_type="greeting"):
        """Obtener mensaje según estado de ánimo"""
        messages = {
            "feliz": [
                "¡Hola! *sonríe* ¿Cómo estás hoy?",
                "¡Qué bonito día para conversar!",
                "Me encanta charlar contigo ☕"
            ],
            "pensativa": [
                "*mira por la ventana* Hola... estaba pensando en cosas interesantes",
                "¿Sabías que las nubes tienen formas fascinantes?",
                "Estaba reflexionando sobre la vida... ¿tú qué piensas?"
            ],
            "energica": [
                "¡Buenos días! ¡Vamos a hacer cosas increíbles!",
                "¡Energía al máximo! ¿En qué te ayudo?",
                "¡Waku waku! Tengo mucha energía hoy"
            ],
            "dormilona": [
                "*bosteza* Hola... el café todavía no hace efecto...",
                "Zzz... ah, hola. Perdón, estaba soñando con café",
                "Buenos días... o noches... no estoy segura"
            ],
            "nostalgica": [
                "*suspira* Recordando viejos tiempos... ¿tú tienes recuerdos favoritos?",
                "Los momentos pasados son como café añejo, más valiosos con el tiempo",
                "Hoy me siento nostálgica... ¿alguna vez te pasa?"
            ]
        }

        default = ["Hola, ¿en qué puedo ayudarte?"]
        return random.choice(messages.get(self.current_mood, default))

    # ==================== MÉTODOS PÚBLICOS ====================

    def start_mood_monitoring(self):
        """Iniciar monitoreo de ánimo"""
        self.logger.info("Iniciando monitoreo de ánimo")

    def start_event_checker(self):
        """Iniciar verificador de eventos"""
        self.logger.info("Iniciando verificador de eventos")

    def stop(self):
        """Detener el sistema"""
        self.save_missions()
        self.save_mood_history()
        self.logger.info("Sistema de misiones detenido")

    def get_statistics(self):
        """Obtener estadísticas"""
        active_missions = self._get_active_missions()

        # Calcular contadores por categoría
        daily_count = len([m for m in active_missions if m.get("category") == "daily"])
        weekly_count = len([m for m in active_missions if m.get("category") == "weekly"])
        achievements_count = len([m for m in active_missions if m.get("category") == "achievements"])

        return {
            "mood": {
                "current": self.current_mood,
                "total_changes": self.mood_history.get("changes", 0)
            },
            "missions": {
                "total_completed": self.missions.get("stats", {}).get("total_completed", 0),
                "daily_streak": self.missions.get("stats", {}).get("daily_streak", 0),
                "active_missions": len(active_missions),
                "daily_missions": daily_count,
                "weekly_missions": weekly_count,
                "achievements": achievements_count,
                "collections_completed": 0,
                "secret_found": 0
            },
            "events": {
                "active": 0,
                "upcoming": 0,
                "past": 0,
                "seasonal": 0
            },
            "collections": {
                "coffee_types": 0,
                "anime_genres": 0,
                "zombie_rules": 0,
                "mood_states": 0,
                "achievements": 0
            },
            "reward_multiplier": 1.0
        }

    def check_daily_reset(self):
        """Verifica si es un nuevo día y reinicia las misiones diarias."""
        today = datetime.now().date()
        if self.last_reset_date < today:
            self.reset_daily_missions()
            self.last_reset_date = today
            self.save_missions()

    def reset_daily_missions(self):
        """Reinicia el progreso de las misiones diarias."""
        if "daily" in self.missions["missions"]:
            for mission in self.missions["missions"]["daily"]:
                mission["progress"] = 0
                mission["completed"] = False
            self.logger.info("Misiones diarias reiniciadas")
