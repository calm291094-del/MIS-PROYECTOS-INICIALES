"""
bases/emotional_persistence.py
Sistema de persistencia emocional con memoria a largo plazo y análisis de patrones.
"""

import json
import numpy as np
from datetime import datetime, timedelta
from pathlib import Path
from collections import defaultdict, Counter
import logging
import threading
import time

class EmotionalPersistence:
    """
    Sistema de persistencia para datos emocionales con capacidad de análisis y predicción.
    """
    
    def __init__(self, data_dir):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        
        # Archivos de datos
        self.emotional_db_file = self.data_dir / "emotional_database.json"
        self.patterns_file = self.data_dir / "emotional_patterns.json"
        self.insights_file = self.data_dir / "emotional_insights.json"
        
        # Base de datos emocional
        self.database = self._load_database()
        self.patterns = self._load_patterns()
        self.insights = self._load_insights()
        
        # Lock para threading
        self.lock = threading.Lock()
        
        # Logger
        self.logger = logging.getLogger("EmotionalPersistence")
        
        # Iniciar análisis periódico
        self.running = True
        self.analysis_thread = None
        self._start_analysis()
        
        print(f"✅ EmotionalPersistence: {len(self.database.get('entries', []))} registros")
    
    def _load_database(self):
        """Cargar base de datos emocional"""
        default_db = {
            "metadata": {
                "version": "2.0",
                "created": datetime.now().isoformat(),
                "last_updated": datetime.now().isoformat(),
                "total_entries": 0
            },
            "entries": [],
            "daily_summaries": [],
            "weekly_reports": [],
            "monthly_analyses": []
        }
        
        if self.emotional_db_file.exists():
            try:
                with open(self.emotional_db_file, 'r', encoding='utf-8') as f:
                    loaded = json.load(f)
                    # Asegurar estructura
                    for key in default_db:
                        if key not in loaded:
                            loaded[key] = default_db[key]
                    return loaded
            except Exception as e:
                self.logger.error(f"Error cargando DB emocional: {e}")
                return default_db
        return default_db
    
    def _load_patterns(self):
        """Cargar patrones emocionales"""
        default_patterns = {
            "metadata": {
                "last_analysis": None,
                "patterns_found": 0
            },
            "daily_patterns": {},
            "weekly_patterns": {},
            "triggers": {},
            "correlations": [],
            "predictions": {}
        }
        
        if self.patterns_file.exists():
            try:
                with open(self.patterns_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return default_patterns
        return default_patterns
    
    def _load_insights(self):
        """Cargar insights emocionales"""
        default_insights = {
            "metadata": {
                "last_generated": None,
                "total_insights": 0
            },
            "recent_insights": [],
            "favorite_insights": [],
            "recommendations": []
        }
        
        if self.insights_file.exists():
            try:
                with open(self.insights_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return default_insights
        return default_insights
    
    def _start_analysis(self):
        """Iniciar hilo de análisis periódico"""
        def analysis_loop():
            while self.running:
                time.sleep(3600)  # Cada hora
                self._perform_analysis()
        
        self.analysis_thread = threading.Thread(target=analysis_loop, daemon=True)
        self.analysis_thread.start()
    
    def add_entry(self, entry_data):
        """
        Agregar una entrada emocional a la base de datos
        
        Args:
            entry_data: Diccionario con datos emocionales
                       (debe incluir timestamp, emotion, intensity, context)
        """
        with self.lock:
            # Asegurar timestamp
            if "timestamp" not in entry_data:
                entry_data["timestamp"] = datetime.now().isoformat()
            
            # Agregar ID
            entry_data["id"] = len(self.database["entries"]) + 1
            
            # Agregar a la base de datos
            self.database["entries"].append(entry_data)
            self.database["metadata"]["total_entries"] += 1
            self.database["metadata"]["last_updated"] = datetime.now().isoformat()
            
            # Limitar tamaño (mantener últimas 1000 entradas)
            if len(self.database["entries"]) > 1000:
                self.database["entries"] = self.database["entries"][-1000:]
            
            # Guardar
            self._save_database()
            
            # Generar resumen diario si es necesario
            self._check_daily_summary()
            
            return entry_data["id"]
    
    def _check_daily_summary(self):
        """Verificar si es necesario generar resumen diario"""
        today = datetime.now().date()
        
        # Verificar si ya hay resumen hoy
        for summary in self.database["daily_summaries"]:
            summary_date = datetime.fromisoformat(summary["date"]).date()
            if summary_date == today:
                return
        
        # Generar nuevo resumen
        self.generate_daily_summary()
    
    def generate_daily_summary(self):
        """Generar resumen emocional del día"""
        today = datetime.now().date()
        today_start = datetime.combine(today, datetime.min.time())
        today_end = datetime.combine(today, datetime.max.time())
        
        # Filtrar entradas de hoy
        today_entries = []
        for entry in self.database["entries"]:
            entry_date = datetime.fromisoformat(entry["timestamp"])
            if today_start <= entry_date <= today_end:
                today_entries.append(entry)
        
        if not today_entries:
            return None
        
        # Analizar
        emotions = Counter()
        intensities = []
        topics = Counter()
        
        for entry in today_entries:
            emotions[entry.get("emotion", "neutral")] += 1
            intensities.append(entry.get("intensity", 0.5))
            
            for topic in entry.get("context", {}).get("topics", []):
                topics[topic] += 1
        
        # Calcular métricas
        dominant_emotion = emotions.most_common(1)[0][0] if emotions else "neutral"
        avg_intensity = sum(intensities) / len(intensities) if intensities else 0.5
        main_topics = [t for t, _ in topics.most_common(3)]
        
        summary = {
            "date": today.isoformat(),
            "total_entries": len(today_entries),
            "dominant_emotion": dominant_emotion,
            "average_intensity": round(avg_intensity, 2),
            "emotion_distribution": dict(emotions),
            "main_topics": main_topics,
            "generated": datetime.now().isoformat()
        }
        
        self.database["daily_summaries"].append(summary)
        
        # Limitar resúmenes (mantener últimos 30 días)
        if len(self.database["daily_summaries"]) > 30:
            self.database["daily_summaries"] = self.database["daily_summaries"][-30:]
        
        self._save_database()
        
        return summary
    
    def generate_weekly_report(self):
        """Generar reporte semanal emocional"""
        today = datetime.now()
        week_ago = today - timedelta(days=7)
        
        # Filtrar entradas de la última semana
        week_entries = []
        for entry in self.database["entries"]:
            entry_date = datetime.fromisoformat(entry["timestamp"])
            if week_ago <= entry_date <= today:
                week_entries.append(entry)
        
        if not week_entries:
            return None
        
        # Análisis por día
        daily_breakdown = defaultdict(list)
        for entry in week_entries:
            day = entry["timestamp"][:10]  # YYYY-MM-DD
            daily_breakdown[day].append(entry)
        
        # Métricas semanales
        all_emotions = [e.get("emotion", "neutral") for e in week_entries]
        emotion_trend = Counter(all_emotions)
        
        # Progresión emocional
        progression = []
        for entry in sorted(week_entries, key=lambda x: x["timestamp"]):
            progression.append({
                "timestamp": entry["timestamp"],
                "emotion": entry.get("emotion", "neutral"),
                "intensity": entry.get("intensity", 0.5)
            })
        
        # Patrones temporales
        time_patterns = defaultdict(list)
        for entry in week_entries:
            hour = datetime.fromisoformat(entry["timestamp"]).hour
            time_patterns[hour].append(entry.get("emotion", "neutral"))
        
        report = {
            "week_start": week_ago.date().isoformat(),
            "week_end": today.date().isoformat(),
            "total_entries": len(week_entries),
            "emotion_trend": dict(emotion_trend),
            "dominant_emotion": emotion_trend.most_common(1)[0][0] if emotion_trend else "neutral",
            "emotional_stability": self._calculate_stability(week_entries),
            "progression": progression[-10:],  # Últimas 10
            "time_patterns": {
                str(hour): Counter(emotions).most_common(1)[0][0] if emotions else "neutral"
                for hour, emotions in time_patterns.items()
            },
            "generated": today.isoformat()
        }
        
        self.database["weekly_reports"].append(report)
        
        # Limitar reportes
        if len(self.database["weekly_reports"]) > 12:  # 3 meses
            self.database["weekly_reports"] = self.database["weekly_reports"][-12:]
        
        self._save_database()
        
        return report
    
    def _calculate_stability(self, entries):
        """Calcular estabilidad emocional basada en cambios"""
        if len(entries) < 2:
            return 1.0
        
        emotions = [e.get("emotion", "neutral") for e in entries]
        changes = 0
        for i in range(1, len(emotions)):
            if emotions[i] != emotions[i-1]:
                changes += 1
        
        # Normalizar: 0 = inestable, 1 = estable
        max_changes = len(emotions) - 1
        stability = 1 - (changes / max_changes) if max_changes > 0 else 1.0
        
        return round(stability, 2)
    
    def _perform_analysis(self):
        """Realizar análisis profundo de patrones emocionales"""
        with self.lock:
            entries = self.database["entries"]
            
            if len(entries) < 10:
                return
            
            # 1. Detectar patrones diarios
            self._analyze_daily_patterns(entries)
            
            # 2. Detectar triggers emocionales
            self._analyze_triggers(entries)
            
            # 3. Encontrar correlaciones
            self._find_correlations(entries)
            
            # 4. Generar predicciones
            self._generate_predictions(entries)
            
            # 5. Actualizar metadata
            self.patterns["metadata"]["last_analysis"] = datetime.now().isoformat()
            self.patterns["metadata"]["patterns_found"] = len(self.patterns.get("daily_patterns", {}))
            
            # Guardar
            self._save_patterns()
    
    def _analyze_daily_patterns(self, entries):
        """Analizar patrones por hora del día"""
        hourly_emotions = defaultdict(list)
        
        for entry in entries:
            hour = datetime.fromisoformat(entry["timestamp"]).hour
            hourly_emotions[hour].append(entry.get("emotion", "neutral"))
        
        patterns = {}
        for hour, emotions in hourly_emotions.items():
            if len(emotions) > 3:  # Suficientes muestras
                counter = Counter(emotions)
                dominant = counter.most_common(1)[0][0]
                confidence = counter[dominant] / len(emotions)
                
                patterns[str(hour)] = {
                    "dominant_emotion": dominant,
                    "confidence": round(confidence, 2),
                    "sample_size": len(emotions)
                }
        
        self.patterns["daily_patterns"] = patterns
    
    def _analyze_triggers(self, entries):
        """Analizar qué desencadena emociones fuertes"""
        triggers = defaultdict(list)
        
        for entry in entries:
            intensity = entry.get("intensity", 0.5)
            if intensity > 0.7:  # Emoción fuerte
                context = entry.get("context", {})
                topic = context.get("topic", "general")
                
                triggers[topic].append({
                    "emotion": entry.get("emotion"),
                    "intensity": intensity,
                    "timestamp": entry["timestamp"]
                })
        
        # Procesar triggers
        processed_triggers = {}
        for topic, occurrences in triggers.items():
            if len(occurrences) > 2:
                emotions = [o["emotion"] for o in occurrences]
                counter = Counter(emotions)
                
                processed_triggers[topic] = {
                    "count": len(occurrences),
                    "most_common_emotion": counter.most_common(1)[0][0],
                    "average_intensity": round(sum(o["intensity"] for o in occurrences) / len(occurrences), 2),
                    "last_occurrence": max(o["timestamp"] for o in occurrences)
                }
        
        self.patterns["triggers"] = processed_triggers
    
    def _find_correlations(self, entries):
        """Encontrar correlaciones entre emociones y otros factores"""
        correlations = []
        
        # Correlación con hora del día
        hour_emotion_matrix = defaultdict(lambda: defaultdict(int))
        for entry in entries:
            hour = datetime.fromisoformat(entry["timestamp"]).hour
            emotion = entry.get("emotion", "neutral")
            hour_emotion_matrix[hour][emotion] += 1
        
        # Encontrar horas con emociones consistentes
        for hour, emotions in hour_emotion_matrix.items():
            total = sum(emotions.values())
            if total > 5:
                dominant_emotion = max(emotions, key=emotions.get)
                ratio = emotions[dominant_emotion] / total
                
                if ratio > 0.6:  # Correlación fuerte
                    correlations.append({
                        "type": "hour_correlation",
                        "hour": hour,
                        "emotion": dominant_emotion,
                        "strength": round(ratio, 2),
                        "samples": total
                    })
        
        # Correlación con temas
        topic_emotion_matrix = defaultdict(lambda: defaultdict(int))
        for entry in entries:
            for topic in entry.get("context", {}).get("topics", []):
                emotion = entry.get("emotion", "neutral")
                topic_emotion_matrix[topic][emotion] += 1
        
        for topic, emotions in topic_emotion_matrix.items():
            total = sum(emotions.values())
            if total > 3:
                dominant_emotion = max(emotions, key=emotions.get)
                ratio = emotions[dominant_emotion] / total
                
                if ratio > 0.5:
                    correlations.append({
                        "type": "topic_correlation",
                        "topic": topic,
                        "emotion": dominant_emotion,
                        "strength": round(ratio, 2),
                        "samples": total
                    })
        
        self.patterns["correlations"] = correlations
    
    def _generate_predictions(self, entries):
        """Generar predicciones basadas en patrones históricos"""
        predictions = {}
        
        # Predecir emoción basada en hora
        current_hour = datetime.now().hour
        hour_pattern = self.patterns.get("daily_patterns", {}).get(str(current_hour))
        
        if hour_pattern and hour_pattern["confidence"] > 0.6:
            predictions["current_hour"] = {
                "predicted_emotion": hour_pattern["dominant_emotion"],
                "confidence": hour_pattern["confidence"],
                "based_on": f"patrón histórico a las {current_hour}:00"
            }
        
        # Predecir basado en temas recientes
        recent_topics = self._get_recent_topics(entries, days=1)
        if recent_topics:
            topic_predictions = []
            for topic in recent_topics[:3]:
                for corr in self.patterns.get("correlations", []):
                    if corr.get("type") == "topic_correlation" and corr.get("topic") == topic:
                        topic_predictions.append({
                            "topic": topic,
                            "predicted_emotion": corr["emotion"],
                            "confidence": corr["strength"]
                        })
            
            if topic_predictions:
                predictions["topics"] = topic_predictions
        
        self.patterns["predictions"] = predictions
    
    def _get_recent_topics(self, entries, days=1):
        """Obtener temas recientes"""
        cutoff = datetime.now() - timedelta(days=days)
        topics = []
        
        for entry in entries:
            entry_date = datetime.fromisoformat(entry["timestamp"])
            if entry_date > cutoff:
                topics.extend(entry.get("context", {}).get("topics", []))
        
        # Contar frecuencia
        topic_counts = Counter(topics)
        return [t for t, _ in topic_counts.most_common(5)]
    
    def generate_insight(self):
        """
        Generar un insight emocional basado en los datos
        
        Returns:
            dict: Insight generado
        """
        entries = self.database["entries"]
        
        if len(entries) < 5:
            return {
                "type": "info",
                "message": "Aún no tengo suficientes datos para generar insights profundos. ¡Sigue conversando conmigo!"
            }
        
        # Tipos de insights
        insights_templates = [
            {
                "type": "pattern",
                "message": "He notado que cuando hablamos de {topic}, sueles sentirte {emotion}. ¿Es algo que quieras explorar más?"
            },
            {
                "type": "trend",
                "message": "En las últimas {days} semanas, tu estado de ánimo predominante ha sido {emotion}. ¿Cómo te sientes al respecto?"
            },
            {
                "type": "recommendation",
                "message": "Basado en nuestros patrones, creo que disfrutarías {activity} cuando te sientes {emotion}."
            },
            {
                "type": "milestone",
                "message": "¡Hemos compartido {count} momentos emocionales juntos! Gracias por confiar en mí."
            }
        ]
        
        # Elegir tipo de insight
        template = random.choice(insights_templates)
        
        if template["type"] == "pattern":
            # Buscar un patrón interesante
            correlations = self.patterns.get("correlations", [])
            if correlations:
                corr = random.choice(correlations)
                if corr["type"] == "topic_correlation":
                    insight = {
                        "type": "pattern",
                        "message": template["message"].format(
                            topic=corr["topic"],
                            emotion=corr["emotion"]
                        ),
                        "confidence": corr["strength"]
                    }
                else:
                    insight = {
                        "type": "time_pattern",
                        "message": f"Noto que a las {corr['hour']}:00 sueles estar más {corr['emotion']}. ¿Es algo que has notado?",
                        "confidence": corr["strength"]
                    }
            else:
                insight = {
                    "type": "general",
                    "message": "Cada conversación contigo es única y especial. Me encanta aprender de ti.",
                    "confidence": 0.8
                }
        
        elif template["type"] == "trend":
            # Analizar tendencia reciente
            weekly = self.database["weekly_reports"]
            if weekly:
                last_week = weekly[-1]
                insight = {
                    "type": "trend",
                    "message": template["message"].format(
                        days=7,
                        emotion=last_week["dominant_emotion"]
                    ),
                    "confidence": 0.7
                }
            else:
                insight = {
                    "type": "trend",
                    "message": "Estamos construyendo nuestra historia emocional juntos. Cada día es un nuevo capítulo.",
                    "confidence": 0.6
                }
        
        elif template["type"] == "recommendation":
            # Generar recomendación
            activities = {
                "feliz": "ver un anime alegre como Spy x Family",
                "triste": "tomar un café reconfortante y hablar de ello",
                "ansioso": "hacer un ejercicio de respiración conmigo",
                "cansado": "preparar una infusión relajante",
                "emocionado": "compartir esa emoción y ver qué la causa",
                "neutral": "explorar un tema nuevo que te interese"
            }
            
            dominant = self._get_dominant_emotion_recent(entries)
            activity = activities.get(dominant, "charlar un rato")
            
            insight = {
                "type": "recommendation",
                "message": template["message"].format(
                    activity=activity,
                    emotion=dominant
                ),
                "confidence": 0.65
            }
        
        else:  # milestone
            insight = {
                "type": "milestone",
                "message": template["message"].format(
                    count=len(entries)
                ),
                "confidence": 1.0
            }
        
        # Guardar insight
        insight["timestamp"] = datetime.now().isoformat()
        insight["id"] = len(self.insights["recent_insights"]) + 1
        
        self.insights["recent_insights"].append(insight)
        self.insights["metadata"]["last_generated"] = datetime.now().isoformat()
        self.insights["metadata"]["total_insights"] += 1
        
        # Limitar insights recientes
        if len(self.insights["recent_insights"]) > 20:
            self.insights["recent_insights"] = self.insights["recent_insights"][-20:]
        
        self._save_insights()
        
        return insight
    
    def _get_dominant_emotion_recent(self, entries, days=3):
        """Obtener emoción dominante en período reciente"""
        cutoff = datetime.now() - timedelta(days=days)
        recent_emotions = []
        
        for entry in entries:
            entry_date = datetime.fromisoformat(entry["timestamp"])
            if entry_date > cutoff:
                recent_emotions.append(entry.get("emotion", "neutral"))
        
        if recent_emotions:
            counter = Counter(recent_emotions)
            return counter.most_common(1)[0][0]
        
        return "neutral"
    
    def get_emotional_timeline(self, days=30):
        """Obtener línea de tiempo emocional"""
        cutoff = datetime.now() - timedelta(days=days)
        timeline = []
        
        for entry in self.database["entries"]:
            entry_date = datetime.fromisoformat(entry["timestamp"])
            if entry_date > cutoff:
                timeline.append({
                    "date": entry["timestamp"][:10],
                    "time": entry["timestamp"][11:16],
                    "emotion": entry.get("emotion", "neutral"),
                    "intensity": entry.get("intensity", 0.5),
                    "topic": entry.get("context", {}).get("topic", "general")
                })
        
        return timeline
    
    def get_statistics(self):
        """Obtener estadísticas emocionales completas"""
        entries = self.database["entries"]
        
        if not entries:
            return {
                "total_entries": 0,
                "message": "Aún no hay suficientes datos emocionales"
            }
        
        # Estadísticas generales
        emotions = Counter(e.get("emotion", "neutral") for e in entries)
        intensities = [e.get("intensity", 0.5) for e in entries]
        
        # Última semana
        week_ago = datetime.now() - timedelta(days=7)
        recent_entries = [
            e for e in entries 
            if datetime.fromisoformat(e["timestamp"]) > week_ago
        ]
        
        return {
            "total_entries": len(entries),
            "first_entry": entries[0]["timestamp"][:10] if entries else None,
            "last_entry": entries[-1]["timestamp"][:10] if entries else None,
            "emotion_distribution": dict(emotions),
            "average_intensity": round(sum(intensities) / len(intensities), 2),
            "recent_activity": len(recent_entries),
            "patterns_found": self.patterns["metadata"]["patterns_found"],
            "insights_generated": self.insights["metadata"]["total_insights"],
            "daily_patterns": self.patterns.get("daily_patterns", {}),
            "emotional_triggers": self.patterns.get("triggers", {}),
            "current_predictions": self.patterns.get("predictions", {})
        }
    
    def _save_database(self):
        """Guardar base de datos emocional"""
        try:
            with open(self.emotional_db_file, 'w', encoding='utf-8') as f:
                json.dump(self.database, f, indent=2, ensure_ascii=False)
        except Exception as e:
            self.logger.error(f"Error guardando DB emocional: {e}")
    
    def _save_patterns(self):
        """Guardar patrones emocionales"""
        try:
            with open(self.patterns_file, 'w', encoding='utf-8') as f:
                json.dump(self.patterns, f, indent=2, ensure_ascii=False)
        except Exception as e:
            self.logger.error(f"Error guardando patrones: {e}")
    
    def _save_insights(self):
        """Guardar insights emocionales"""
        try:
            with open(self.insights_file, 'w', encoding='utf-8') as f:
                json.dump(self.insights, f, indent=2, ensure_ascii=False)
        except Exception as e:
            self.logger.error(f"Error guardando insights: {e}")
    
    def stop(self):
        """Detener el sistema"""
        self.running = False
        if self.analysis_thread:
            self.analysis_thread.join(timeout=2)
        self._save_database()
        self._save_patterns()
        self._save_insights()