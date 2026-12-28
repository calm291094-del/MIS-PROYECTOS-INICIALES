"""
bases/level_system.py

Sistema de niveles y evolución para Ania - VERSIÓN CORREGIDA
"""

import json
import logging
from datetime import datetime, timedelta
from pathlib import Path


class LevelSystem:
    """
    Sistema de niveles con experiencia, especializaciones y logros
    """

    def __init__(self, data_dir="data"):
        """
        Inicializar sistema de niveles

        Args:
            data_dir: Directorio para datos persistentes
        """
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)

        # Archivos
        self.profile_file = self.data_dir / "ania_evolution.json"
        self.milestones_file = self.data_dir / "evolution_milestones.json"

        # LOGGER
        self.logger = logging.getLogger("LevelSystem")
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
            self.logger.setLevel(logging.INFO)

        # Cargar datos
        self.profile = self._load_profile()
        self.milestones = self._load_milestones()

        # Referencias a otros sistemas
        self.diary_system = None
        self.mission_system = None

        self.logger.info(f"✅ LevelSystem inicializado - Nivel {self._get_level()}")

    def _get_level(self):
        """Obtener nivel actual como entero"""
        try:
            return int(self.profile.get("level", 1))
        except (ValueError, TypeError):
            return 1

    def _load_profile(self):
        """Cargar perfil de evolución"""
        default_profile = {
            "level": 1,
            "experience": 0,
            "total_experience": 0,
            "title": "Ania Principiante",
            "specializations": {
                "cafe": 0,
                "anime": 0,
                "zombie": 0,
                "astronomy": 0,
                "technology": 0,
                "baking": 0
            },
            "unlocked_abilities": ["dialogos_basicos", "recordatorios_simples"],
            "current_outfit": "default",
            "unlocked_outfits": ["default"],
            "level_up_history": [],
            "daily_goals_completed": 0,
            "streak_days": 0,
            "last_active": datetime.now().isoformat(),
            "creation_date": datetime.now().isoformat()
        }

        if self.profile_file.exists():
            try:
                with open(self.profile_file, 'r', encoding='utf-8') as f:
                    loaded = json.load(f)

                    # CONVERTIR TIPOS (esto es crucial)
                    if "level" in loaded:
                        try:
                            loaded["level"] = int(loaded["level"])
                        except (ValueError, TypeError):
                            loaded["level"] = 1

                    if "experience" in loaded:
                        try:
                            loaded["experience"] = int(loaded["experience"])
                        except (ValueError, TypeError):
                            loaded["experience"] = 0

                    if "total_experience" in loaded:
                        try:
                            loaded["total_experience"] = int(loaded["total_experience"])
                        except (ValueError, TypeError):
                            loaded["total_experience"] = 0

                    if "streak_days" in loaded:
                        try:
                            loaded["streak_days"] = int(loaded["streak_days"])
                        except (ValueError, TypeError):
                            loaded["streak_days"] = 0

                    # Asegurar estructura
                    for key in default_profile:
                        if key not in loaded:
                            loaded[key] = default_profile[key]

                    return loaded

            except Exception as e:
                self.logger.error(f"Error cargando perfil: {e}")
                return default_profile

        # Guardar perfil por defecto
        try:
            with open(self.profile_file, 'w', encoding='utf-8') as f:
                json.dump(default_profile, f, indent=2, ensure_ascii=False)
        except Exception as e:
            self.logger.error(f"Error guardando perfil por defecto: {e}")

        return default_profile

    def _load_milestones(self):
        """Cargar hitos de evolución"""
        default_milestones = {
            "levels": {
                1: {"title": "Ania Principiante", "xp_required": 0},
                2: {"title": "Ania Aprendiz", "xp_required": 100},
                3: {"title": "Ania Entusiasta", "xp_required": 250},
                5: {"title": "Ania Cafetera Novata", "xp_required": 500},
                10: {"title": "Ania Experta en Café", "xp_required": 1500},
                15: {"title": "Ania Otaku", "xp_required": 3000},
                20: {"title": "Ania Zombie Survivalist", "xp_required": 5000},
                25: {"title": "Ania Maestra del Isekai", "xp_required": 7500},
                30: {"title": "Ania Astrónoma", "xp_required": 10000},
                35: {"title": "Ania Tecnológica", "xp_required": 12500},
                40: {"title": "Ania Panadera Maestra", "xp_required": 15000},
                45: {"title": "Ania Filosófica", "xp_required": 17500},
                50: {"title": "Ania Leyenda Zombie", "xp_required": 20000}
            },
            "abilities": {
                5: ["analisis_cafe_basico", "referencias_isekai_simples"],
                10: ["reconocimiento_cafe", "analisis_personajes"],
                15: ["estrategias_zombie", "rituales_anime"],
                20: ["conocimiento_astronomico", "analisis_profundos"],
                25: ["filosofia_vida", "creacion_contenido"],
                30: ["maestria_barista", "teorias_complejas"]
            },
            "outfits": {
                3: ["outfit_casual"],
                8: ["outfit_cafeteria"],
                12: ["outfit_anime_con"],
                18: ["outfit_zombie_survival"],
                22: ["outfit_astronauta"],
                28: ["outfit_chef_panadero"],
                35: ["outfit_sabia"],
                45: ["outfit_legendario"]
            }
        }

        if self.milestones_file.exists():
            try:
                with open(self.milestones_file, 'r', encoding='utf-8') as f:
                    loaded = json.load(f)
                    # Convertir claves a enteros
                    converted = {}
                    for key, value in default_milestones.items():
                        if key in loaded:
                            if isinstance(loaded[key], dict):
                                # Convertir claves numéricas
                                converted_dict = {}
                                for k, v in loaded[key].items():
                                    try:
                                        converted_dict[int(k)] = v
                                    except (ValueError, TypeError):
                                        converted_dict[k] = v
                                converted[key] = converted_dict
                            else:
                                converted[key] = loaded[key]
                        else:
                            converted[key] = value
                    return converted
            except Exception as e:
                self.logger.error(f"Error cargando hitos: {e}")
                return default_milestones

        return default_milestones

    def save_profile(self):
        """Guardar perfil"""
        try:
            self.profile["last_active"] = datetime.now().isoformat()
            with open(self.profile_file, 'w', encoding='utf-8') as f:
                json.dump(self.profile, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            self.logger.error(f"Error guardando perfil: {e}")
            return False

    def add_experience(self, amount, category="general", reason=""):
        """
        Agregar experiencia y verificar subida de nivel - VERSIÓN CORREGIDA

        Args:
            amount: Cantidad de XP
            category: Categoría
            reason: Razón

        Returns:
            tuple: (leveled_up, new_level)
        """
        # Validar amount
        try:
            amount = int(float(amount)) if amount else 0
        except (ValueError, TypeError):
            amount = 0

        if amount <= 0:
            return False, self._get_level()

        # Guardar nivel anterior (como entero)
        old_level = self._get_level()

        # Agregar experiencia
        self.profile["experience"] = self.profile.get("experience", 0) + amount
        self.profile["total_experience"] = self.profile.get("total_experience", 0) + amount

        # Agregar a especialización
        if category in self.profile["specializations"]:
            self.profile["specializations"][category] = self.profile["specializations"].get(category, 0) + amount

        # Calcular nuevo nivel (como entero)
        new_level = self._calculate_level()
        leveled_up = new_level > old_level  # Ambos son enteros ahora

        if leveled_up:
            self._handle_level_up(old_level, new_level)

        # Guardar
        self.save_profile()

        return leveled_up, new_level

    def _calculate_level(self):
        """Calcular nivel basado en experiencia - RETORNA ENTERO"""
        xp = self.profile.get("experience", 0)
        levels = self.milestones.get("levels", {})

        current_level = 1
        # Ordenar niveles como enteros
        for level, data in sorted(levels.items()):
            try:
                level_int = int(level)
                xp_required = int(data.get("xp_required", 0))
                if xp >= xp_required:
                    current_level = level_int
                else:
                    break
            except (ValueError, TypeError):
                continue

        return current_level

    def _handle_level_up(self, old_level, new_level):
        """Manejar subida de nivel"""
        self.profile["level"] = new_level

        # Actualizar título
        levels = self.milestones.get("levels", {})
        if new_level in levels:
            self.profile["title"] = levels[new_level].get("title", f"Nivel {new_level}")

        # Desbloquear habilidades
        abilities = self.milestones.get("abilities", {})
        for level, new_abilities in abilities.items():
            try:
                level_int = int(level)
                if old_level < level_int <= new_level:
                    for ability in new_abilities:
                        if ability not in self.profile["unlocked_abilities"]:
                            self.profile["unlocked_abilities"].append(ability)
                            self.logger.info(f"🔓 Habilidad desbloqueada: {ability}")
            except (ValueError, TypeError):
                continue

        # Desbloquear outfits
        outfits = self.milestones.get("outfits", {})
        for level, new_outfits in outfits.items():
            try:
                level_int = int(level)
                if old_level < level_int <= new_level:
                    for outfit in new_outfits:
                        if outfit not in self.profile["unlocked_outfits"]:
                            self.profile["unlocked_outfits"].append(outfit)
                            self.logger.info(f"👕 Outfit desbloqueado: {outfit}")
            except (ValueError, TypeError):
                continue

        # Registrar en historial
        level_up_event = {
            "date": datetime.now().isoformat(),
            "from_level": old_level,
            "to_level": new_level,
            "title": self.profile.get("title", f"Nivel {new_level}"),
            "experience": self.profile.get("experience", 0)
        }
        self.profile["level_up_history"].append(level_up_event)

        self.logger.info(f"🎉 ¡SUBIDA DE NIVEL! {old_level} → {new_level} - {self.profile.get('title', '')}")

    def get_progress_to_next_level(self):
        """Obtener progreso hacia el siguiente nivel"""
        current_level = self._get_level()
        current_xp = self.profile.get("experience", 0)

        # Encontrar siguiente nivel
        levels = self.milestones.get("levels", {})
        next_level = None
        next_xp = None

        # Ordenar niveles
        sorted_levels = sorted(levels.items())

        for i, (level, data) in enumerate(sorted_levels):
            try:
                level_int = int(level)
                if level_int == current_level:
                    if i + 1 < len(sorted_levels):
                        next_level_data = sorted_levels[i + 1]
                        next_level = int(next_level_data[0])
                        next_xp = int(next_level_data[1].get("xp_required", 0))
                    break
            except (ValueError, TypeError):
                continue

        if next_level is None:
            return {"percent": 100, "xp_needed": 0, "next_level": None}

        # XP requerida para nivel actual
        current_xp_required = 0
        for level, data in sorted_levels:
            try:
                level_int = int(level)
                if level_int == current_level:
                    current_xp_required = int(data.get("xp_required", 0))
                    break
            except (ValueError, TypeError):
                continue

        xp_for_current = current_xp - current_xp_required
        xp_needed = next_xp - current_xp_required

        if xp_needed > 0:
            percent = (xp_for_current / xp_needed) * 100
        else:
            percent = 100

        return {
            "percent": round(percent, 1),
            "xp_needed": max(0, next_xp - current_xp),
            "next_level": next_level,
            "next_title": levels.get(str(next_level), {}).get("title", f"Nivel {next_level}")
        }

    def get_level_up_message(self, old_level, new_level):
        """Obtener mensaje de subida de nivel"""
        messages = {
            5: "¡Nivel 5! Ahora puedo analizar cafés básicos ☕",
            10: "¡Nivel 10! Soy Experta en Café 🎌",
            15: "¡Nivel 15! Mi conocimiento anime ha crecido 📺",
            20: "¡Nivel 20! Zombie Survivalist certificada 🧟",
            25: "¡Nivel 25! Maestra del Isekai ✨",
            30: "¡Nivel 30! Los secretos del cosmos se revelan 🌌",
            40: "¡Nivel 40! Panadera Maestra 🍞",
            50: "¡Nivel 50! Leyenda Zombie 🏆"
        }
        return messages.get(new_level, f"¡Subiste al nivel {new_level}! ✨")

    def get_statistics(self):
        """Obtener estadísticas completas"""
        progress = self.get_progress_to_next_level()

        return {
            "level": self._get_level(),
            "title": self.profile.get("title", "Ania"),
            "experience": self.profile.get("experience", 0),
            "total_experience": self.profile.get("total_experience", 0),
            "specializations": self.profile.get("specializations", {}),
            "specialization_titles": self._get_specialization_titles(),
            "unlocked_abilities": len(self.profile.get("unlocked_abilities", [])),
            "unlocked_outfits": len(self.profile.get("unlocked_outfits", [])),
            "daily_goals_completed": self.profile.get("daily_goals_completed", 0),
            "streak_days": self.profile.get("streak_days", 0),
            "level_up_history": len(self.profile.get("level_up_history", [])),
            "progress": progress,
            "creation_date": self.profile.get("creation_date"),
            "days_active": self._get_days_active()
        }

    def _get_specialization_titles(self):
        """Obtener títulos de especialización"""
        titles = {}
        specializations = self.profile.get("specializations", {})
        for cat, points in specializations.items():
            try:
                points_int = int(points)
                if points_int < 10:
                    titles[cat] = "Novato"
                elif points_int < 25:
                    titles[cat] = "Aprendiz"
                elif points_int < 50:
                    titles[cat] = "Experto"
                elif points_int < 100:
                    titles[cat] = "Maestro"
                else:
                    titles[cat] = "Legendario"
            except (ValueError, TypeError):
                titles[cat] = "Novato"
        return titles

    def _get_days_active(self):
        """Calcular días activos"""
        try:
            creation = self.profile.get("creation_date")
            if creation:
                creation_date = datetime.fromisoformat(creation)
                return max(1, (datetime.now() - creation_date).days)
        except:
            pass
        return 1

    def check_streak(self):
        """Verificar y actualizar racha diaria"""
        try:
            last_active = self.profile.get("last_active")
            if last_active:
                last_date = datetime.fromisoformat(last_active).date()
                today = datetime.now().date()

                if (today - last_date).days > 1:
                    self.profile["streak_days"] = 1
                elif (today - last_date).days == 1:
                    current_streak = self.profile.get("streak_days", 0)
                    try:
                        self.profile["streak_days"] = int(current_streak) + 1
                    except:
                        self.profile["streak_days"] = 1

            self.profile["last_active"] = datetime.now().isoformat()
            self.save_profile()

            return self.profile.get("streak_days", 0)

        except Exception as e:
            self.logger.error(f"Error en check_streak: {e}")
            return 0