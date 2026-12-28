# bases/metrics_analyzer.py
"""
Sistema de análisis de métricas y rendimiento del sistema.
Monitorea interacciones, tiempos de respuesta, y genera reportes.
"""

import json
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from collections import defaultdict


class MetricsAnalyzer:
    """Analizador de métricas y rendimiento del sistema"""
    
    def __init__(self):
        self.metrics_dir = Path("./data/metrics")
        self.metrics_dir.mkdir(parents=True, exist_ok=True)
        self.daily_stats: Dict[str, Dict] = defaultdict(lambda: defaultdict(int))
        self._load_daily_stats()
    
    def _load_daily_stats(self):
        """Carga estadísticas diarias de archivos existentes"""
        for file_path in self.metrics_dir.glob("daily_*.json"):
            try:
                data = json.loads(file_path.read_text(encoding='utf-8'))
                date = file_path.stem.replace("daily_", "")
                self.daily_stats[date] = data
            except:
                pass
    
    def _save_daily_stats(self, date: str):
        """Guarda estadísticas de un día específico"""
        file_path = self.metrics_dir / f"daily_{date}.json"
        file_path.write_text(json.dumps(dict(self.daily_stats[date]), indent=2, ensure_ascii=False))
    
    def record_interaction(self, agent_name: str, success: bool, duration: float = 0, user_id: str = "default"):
        """Registra una interacción para métricas"""
        date_str = datetime.now().strftime("%Y-%m-%d")
        
        self.daily_stats[date_str][f"{agent_name}_total"] += 1
        self.daily_stats[date_str]["total_interactions"] += 1
        
        if success:
            self.daily_stats[date_str][f"{agent_name}_success"] += 1
            self.daily_stats[date_str]["total_success"] += 1
        
        self.daily_stats[date_str][f"{agent_name}_duration"] += duration
        self.daily_stats[date_str]["total_duration"] += duration
        
        # Guardar métrica detallada
        metric = {
            "timestamp": datetime.now().isoformat(),
            "agent": agent_name,
            "success": success,
            "duration": duration,
            "user_id": user_id
        }
        
        metrics_file = self.metrics_dir / f"interactions_{date_str}.json"
        if metrics_file.exists():
            try:
                data = json.loads(metrics_file.read_text(encoding='utf-8'))
            except:
                data = []
        else:
            data = []
        
        data.append(metric)
        # Mantener solo últimas 1000 interacciones por día
        if len(data) > 1000:
            data = data[-1000:]
        metrics_file.write_text(json.dumps(data, indent=2, ensure_ascii=False))
        
        self._save_daily_stats(date_str)
    
    def get_summary(self, days: int = 7) -> Dict[str, Any]:
        """Obtiene resumen de métricas de los últimos N días"""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        total_interactions = 0
        total_success = 0
        total_duration = 0
        agent_stats = defaultdict(lambda: {"total": 0, "success": 0, "duration": 0})
        
        for date_str, stats in self.daily_stats.items():
            try:
                date = datetime.strptime(date_str, "%Y-%m-%d")
                if date >= start_date and date <= end_date:
                    total_interactions += stats.get("total_interactions", 0)
                    total_success += stats.get("total_success", 0)
                    total_duration += stats.get("total_duration", 0)
                    
                    # Extraer estadísticas por agente
                    for key, value in stats.items():
                        if key.endswith("_total") and key not in ["total_interactions", "total_success", "total_duration"]:
                            agent = key.replace("_total", "")
                            agent_stats[agent]["total"] += value
                        elif key.endswith("_success"):
                            agent = key.replace("_success", "")
                            agent_stats[agent]["success"] += value
                        elif key.endswith("_duration"):
                            agent = key.replace("_duration", "")
                            agent_stats[agent]["duration"] += value
            except:
                continue
        
        success_rate = total_success / max(total_interactions, 1)
        avg_duration = total_duration / max(total_interactions, 1)
        
        # Calcular tasa de éxito por agente
        agent_performance = []
        for agent, stats in agent_stats.items():
            if stats["total"] > 0:
                agent_performance.append({
                    "agent": agent,
                    "total": stats["total"],
                    "success_rate": round(stats["success"] / stats["total"] * 100, 1),
                    "avg_duration": round(stats["duration"] / stats["total"], 2)
                })
        
        agent_performance.sort(key=lambda x: x["total"], reverse=True)
        
        return {
            "period_days": days,
            "start_date": start_date.strftime("%Y-%m-%d"),
            "end_date": end_date.strftime("%Y-%m-%d"),
            "total_interactions": total_interactions,
            "success_rate": round(success_rate * 100, 1),
            "avg_response_time": round(avg_duration, 2),
            "top_agents": agent_performance[:5],
            "daily_average": round(total_interactions / max(days, 1), 1)
        }
    
    def get_agent_performance(self, agent_name: str, days: int = 30) -> Dict:
        """Obtiene rendimiento detallado de un agente específico"""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        daily_performance = []
        total_interactions = 0
        total_success = 0
        
        for date_str, stats in self.daily_stats.items():
            try:
                date = datetime.strptime(date_str, "%Y-%m-%d")
                if date >= start_date and date <= end_date:
                    interactions = stats.get(f"{agent_name}_total", 0)
                    success = stats.get(f"{agent_name}_success", 0)
                    duration = stats.get(f"{agent_name}_duration", 0)
                    
                    if interactions > 0:
                        daily_performance.append({
                            "date": date_str,
                            "interactions": interactions,
                            "success_rate": round(success / interactions * 100, 1),
                            "avg_duration": round(duration / interactions, 2)
                        })
                    
                    total_interactions += interactions
                    total_success += success
            except:
                continue
        
        return {
            "agent": agent_name,
            "period_days": days,
            "total_interactions": total_interactions,
            "success_rate": round(total_success / max(total_interactions, 1) * 100, 1),
            "daily_performance": daily_performance[-30:],
            "trend": self._calculate_trend(daily_performance)
        }
    
    def _calculate_trend(self, daily_performance: List[Dict]) -> str:
        """Calcula tendencia de rendimiento"""
        if len(daily_performance) < 3:
            return "insufficient_data"
        
        recent = [p["success_rate"] for p in daily_performance[-5:]]
        older = [p["success_rate"] for p in daily_performance[:5]]
        
        if not recent or not older:
            return "stable"
        
        recent_avg = sum(recent) / len(recent)
        older_avg = sum(older) / len(older)
        
        if recent_avg > older_avg + 5:
            return "improving"
        elif recent_avg < older_avg - 5:
            return "declining"
        else:
            return "stable"
    
    def generate_report(self) -> str:
        """Genera reporte formateado para mostrar al usuario"""
        summary = self.get_summary(7)
        
        report = f"""
╔═══════════════════════════════════════════════════════════════╗
║                    📈 REPORTE DE MÉTRICAS                     ║
╠═══════════════════════════════════════════════════════════════╣
║ Período: {summary['start_date']} a {summary['end_date']:<29} ║
║ Total interacciones: {summary['total_interactions']:<43} ║
║ Tasa de éxito: {summary['success_rate']}%{' ' * (43 - len(str(summary['success_rate'])))}║
║ Tiempo promedio respuesta: {summary['avg_response_time']}s{' ' * (36 - len(str(summary['avg_response_time'])))}║
║ Promedio diario: {summary['daily_average']:<43} ║
╠═══════════════════════════════════════════════════════════════╣
║ 🏆 Agentes más activos:                                      ║
"""
        for agent in summary['top_agents'][:5]:
            report += f"║    • {agent['agent'][:30]:<30} {agent['total']:<5} interacciones, {agent['success_rate']}% éxito{' ' * 8}║\n"
        
        report += "╚═══════════════════════════════════════════════════════════════╝"
        return report
    
    def get_live_stats(self) -> Dict:
        """Estadísticas en vivo del día actual"""
        today = datetime.now().strftime("%Y-%m-%d")
        stats = self.daily_stats.get(today, {})
        
        return {
            "date": today,
            "interactions_today": stats.get("total_interactions", 0),
            "success_today": stats.get("total_success", 0),
            "success_rate": round(stats.get("total_success", 0) / max(stats.get("total_interactions", 0), 1) * 100, 1),
            "active_agents": [k.replace("_total", "") for k in stats.keys() if k.endswith("_total") and k not in ["total_interactions", "total_success", "total_duration"]]
        }