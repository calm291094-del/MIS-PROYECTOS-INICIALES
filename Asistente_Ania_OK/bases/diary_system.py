"""
bases/diary_system.py

Sistema de diario para Ania - VERSIÓN COMPLETA
"""

import json
import logging
from datetime import datetime, timedelta
from pathlib import Path
from collections import defaultdict
import random


class DiarySystem:
    """
    Sistema de diario para registrar eventos, reflexiones y estadísticas
    """

    def __init__(self, data_dir="data"):
        """
        Inicializar sistema de diario

        Args:
            data_dir: Directorio para datos persistentes
        """
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)

        # Archivos
        self.diary_file = self.data_dir / "ania_diary.json"

        # LOGGER
        self.logger = logging.getLogger("DiarySystem")
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
            self.logger.setLevel(logging.INFO)

        # Referencias
        self.level_system = None

        # Cargar diario
        self.diary = self._load_diary()

        self.logger.info(f"✅ DiarySystem inicializado - {len(self.diary.get('entries', []))} entradas")

    def _load_diary(self):
        """Cargar diario desde archivo"""
        default_diary = {
            "metadata": {
                "version": "1.0",
                "created": datetime.now().isoformat(),
                "last_modified": datetime.now().isoformat()
            },
            "entries": [],
            "entry_count": 0,
            "word_count": 0,
            "themes_covered": [],
            "emotional_tone": "neutral"
        }

        if self.diary_file.exists():
            try:
                with open(self.diary_file, 'r', encoding='utf-8') as f:
                    loaded = json.load(f)
                    # Combinar con estructura por defecto
                    for key in default_diary:
                        if key not in loaded:
                            loaded[key] = default_diary[key]
                    return loaded
            except Exception as e:
                self.logger.error(f"Error cargando diario: {e}")
                return default_diary

        # Guardar diario por defecto
        try:
            with open(self.diary_file, 'w', encoding='utf-8') as f:
                json.dump(default_diary, f, indent=2, ensure_ascii=False)
        except Exception as e:
            self.logger.error(f"Error guardando diario por defecto: {e}")

        return default_diary

    def save_all(self):
        """Guardar diario"""
        try:
            self.diary["metadata"]["last_modified"] = datetime.now().isoformat()
            with open(self.diary_file, 'w', encoding='utf-8') as f:
                json.dump(self.diary, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            self.logger.error(f"Error guardando diario: {e}")
            return False

    def add_diary_entry(self, content, category="general", mood="neutral", tags=None):
        """
        Agregar entrada al diario

        Args:
            content: Contenido de la entrada
            category: Categoría
            mood: Estado de ánimo
            tags: Lista de etiquetas

        Returns:
            dict: Entrada creada o None si hay error
        """
        try:
            # Validar contenido
            if not content or not content.strip():
                self.logger.warning("Intento de agregar entrada vacía")
                return None

            # Procesar tags
            if tags is None:
                tags = []
            elif isinstance(tags, str):
                tags = [tags]

            # Crear entrada
            entry = {
                "id": len(self.diary["entries"]) + 1,
                "timestamp": datetime.now().isoformat(),
                "date": datetime.now().strftime("%Y-%m-%d"),
                "time": datetime.now().strftime("%H:%M:%S"),
                "content": content,
                "category": category,
                "mood": mood,
                "tags": tags,
                "word_count": len(content.split()),
                "themes": self._extract_themes(content)
            }

            # Agregar a la lista
            self.diary["entries"].append(entry)

            # Actualizar estadísticas
            self.diary["entry_count"] = len(self.diary["entries"])
            self.diary["word_count"] = sum(e.get("word_count", 0) for e in self.diary["entries"])

            # Actualizar temas
            for theme in entry["themes"]:
                if theme not in self.diary["themes_covered"]:
                    self.diary["themes_covered"].append(theme)

            # Actualizar tono emocional
            self._update_emotional_tone()

            # Guardar
            self.save_all()

            self.logger.info(f"✅ Entrada agregada: {entry['date']} - {category} - {mood}")

            # Si hay level_system, ganar XP
            if self.level_system:
                try:
                    self.level_system.add_experience(5, "reflection", "Entrada en diario")
                except:
                    pass

            return entry

        except Exception as e:
            self.logger.error(f"Error agregando entrada: {e}")
            return None

    def _extract_themes(self, content):
        """Extraer temas del contenido"""
        themes = []
        content_lower = content.lower()

        theme_keywords = {
            "cafe": ["café", "cafe", "espresso", "barista", "taza"],
            "anime": ["anime", "manga", "isekai", "personaje"],
            "zombie": ["zombie", "apocalipsis", "supervivencia"],
            "astronomy": ["estrella", "constelación", "universo", "planeta"],
            "technology": ["tecnología", "programación", "código"],
            "baking": ["pan", "masa", "hornear", "receta"],
            "productivity": ["productividad", "meta", "tarea", "trabajo"],
            "learning": ["aprender", "estudio", "conocimiento"]
        }

        for theme, keywords in theme_keywords.items():
            for keyword in keywords:
                if keyword in content_lower:
                    themes.append(theme)
                    break

        return themes if themes else ["general"]

    def _update_emotional_tone(self):
        """Actualizar tono emocional basado en últimas entradas"""
        if not self.diary["entries"]:
            self.diary["emotional_tone"] = "neutral"
            return

        # Analizar últimas 10 entradas
        recent = self.diary["entries"][-10:]
        moods = [e.get("mood", "neutral") for e in recent]

        # Contar frecuencias
        from collections import Counter
        mood_counts = Counter(moods)

        if mood_counts:
            self.diary["emotional_tone"] = mood_counts.most_common(1)[0][0]
        else:
            self.diary["emotional_tone"] = "neutral"

    def get_entries(self, limit=20):
        """Obtener entradas recientes"""
        entries = self.diary.get("entries", [])
        return sorted(entries, key=lambda x: x.get("timestamp", ""), reverse=True)[:limit]

    def get_statistics(self):
        """Obtener estadísticas del diario"""
        entries = self.diary.get("entries", [])

        if not entries:
            return {
                "diary": {
                    "total_entries": 0,
                    "word_count": 0,
                    "themes_covered": 0,
                    "emotional_tone": "neutral",
                    "last_entry": None,
                    "avg_words_per_entry": 0
                }
            }

        return {
            "diary": {
                "total_entries": len(entries),
                "word_count": self.diary.get("word_count", 0),
                "themes_covered": len(self.diary.get("themes_covered", [])),
                "emotional_tone": self.diary.get("emotional_tone", "neutral"),
                "last_entry": entries[-1].get("date") if entries else None,
                "avg_words_per_entry": round(
                    self.diary.get("word_count", 0) / len(entries), 1
                )
            }
        }

    def generate_daily_reflection(self):
        """Generar reflexión diaria automática"""
        today = datetime.now().strftime("%Y-%m-%d")
        
        # Buscar entradas de hoy
        today_entries = [
            e for e in self.diary.get("entries", [])
            if e.get("date") == today
        ]

        if len(today_entries) < 3:
            return None

        # Crear reflexión
        themes = list(set(t for e in today_entries for t in e.get("themes", [])))
        mood = self.diary.get("emotional_tone", "neutral")

        reflection = (
            f"📖 Reflexión del {today}\n\n"
            f"Hoy tuviste {len(today_entries)} momentos para recordar.\n"
        )

        if themes:
            reflection += f"Temas principales: {', '.join(themes[:3])}\n"

        if mood != "neutral":
            reflection += f"Estado de ánimo predominante: {mood}\n"

        reflection += "\n✨ Cada día es una nueva página en nuestra historia."

        return {
            "date": today,
            "content": reflection,
            "entries": len(today_entries)
        }

    def generate_weekly_report(self):
        """Generar reporte semanal"""
        today = datetime.now()
        week_ago = (today - timedelta(days=7)).strftime("%Y-%m-%d")

        week_entries = [
            e for e in self.diary.get("entries", [])
            if e.get("date", "") >= week_ago
        ]

        if not week_entries:
            return None

        themes = list(set(t for e in week_entries for t in e.get("themes", [])))
        word_count = sum(e.get("word_count", 0) for e in week_entries)

        return {
            "week_start": week_ago,
            "week_end": today.strftime("%Y-%m-%d"),
            "entries": len(week_entries),
            "words": word_count,
            "themes": themes[:5],
            "avg_per_day": round(len(week_entries) / 7, 1)
        }