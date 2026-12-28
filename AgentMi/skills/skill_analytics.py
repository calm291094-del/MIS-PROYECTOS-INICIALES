# skills/skill_analytics.py
"""
Análisis de datos avanzado, predicciones y reportes inteligentes.
Usa estadística, machine learning básico y procesamiento de lenguaje.
"""

import json
import math
from datetime import datetime, timedelta
from typing import List, Dict, Any
import re
from .skill_utils import guardar_json, cargar_json, fecha_actual

class StrategicAnalytics:
    """Motor de análisis estratégico"""
    
    @staticmethod
    def forecast_trend(data: List[float], periods: int = 5) -> Dict:
        """Predicción de tendencias usando regresión lineal simple"""
        n = len(data)
        if n < 3:
            return {"error": "Se necesitan al menos 3 puntos para predicción"}
        
        # Regresión lineal
        x = list(range(n))
        x_mean = sum(x) / n
        y_mean = sum(data) / n
        
        numerator = sum((x[i] - x_mean) * (data[i] - y_mean) for i in range(n))
        denominator = sum((x[i] - x_mean) ** 2 for i in range(n))
        
        if denominator == 0:
            slope = 0
        else:
            slope = numerator / denominator
        
        intercept = y_mean - slope * x_mean
        
        # Predicciones
        predictions = []
        for i in range(n, n + periods):
            pred = slope * i + intercept
            predictions.append(pred)
        
        # Métricas de confianza
        residuals = [data[i] - (slope * x[i] + intercept) for i in range(n)]
        mse = sum(r**2 for r in residuals) / n
        confidence = max(0, min(100, 100 - (mse / (abs(y_mean) + 1)) * 20))
        
        return {
            "trend": "up" if slope > 0 else "down" if slope < 0 else "stable",
            "slope": slope,
            "predictions": predictions,
            "confidence": confidence,
            "next_value": predictions[0] if predictions else None
        }
    
    @staticmethod
    def detect_anomalies(data: List[float], threshold: float = 2.0) -> List[int]:
        """Detecta anomalías usando desviación estándar"""
        if len(data) < 3:
            return []
        
        mean = sum(data) / len(data)
        variance = sum((x - mean) ** 2 for x in data) / len(data)
        std_dev = math.sqrt(variance)
        
        anomalies = []
        for i, value in enumerate(data):
            z_score = abs((value - mean) / std_dev) if std_dev > 0 else 0
            if z_score > threshold:
                anomalies.append(i)
        
        return anomalies
    
    @staticmethod
    def generate_insights(data: Dict, context: str = "") -> List[str]:
        """Genera insights automáticos a partir de datos"""
        insights = []
        
        # Análisis de métricas clave
        for key, value in data.items():
            if isinstance(value, (int, float)):
                if key in ["ventas", "ingresos", "beneficios"]:
                    if value > 0:
                        insights.append(f"📈 {key.capitalize()} positivos: {value:,.2f}")
                    else:
                        insights.append(f"⚠️ {key.capitalize()} negativos: {value:,.2f}")
        
        # Tendencias temporales
        if "historico" in data:
            hist = data["historico"]
            if isinstance(hist, list) and len(hist) > 1:
                trend = StrategicAnalytics.forecast_trend(hist)
                if trend.get("trend") == "up":
                    insights.append(f"📊 Tendencia al alza detectada ({trend['confidence']:.0f}% confianza)")
                elif trend.get("trend") == "down":
                    insights.append(f"📉 Tendencia a la baja detectada - revisar estrategia")
        
        return insights

analytics = StrategicAnalytics()

def analytics_command(mensaje: str) -> str:
    """Comandos de análisis estratégico"""
    
    # Predicción de tendencias
    if "predecir" in mensaje or "forecast" in mensaje:
        # Extraer datos numéricos
        numeros = re.findall(r'\d+(?:\.\d+)?', mensaje)
        if len(numeros) >= 3:
            data = [float(n) for n in numeros]
            periods = 3
            result = analytics.forecast_trend(data, periods)
            
            if "error" in result:
                return f"❌ {result['error']}"
            
            trend_icon = "📈" if result["trend"] == "up" else "📉" if result["trend"] == "down" else "➡️"
            resp = f"{trend_icon} **Predicción de Tendencia**\n"
            resp += f"Dirección: {result['trend'].upper()}\n"
            resp += f"Confianza: {result['confidence']:.1f}%\n"
            resp += f"Próximo valor estimado: {result['next_value']:.2f}\n"
            resp += f"Predicciones: {', '.join([f'{p:.2f}' for p in result['predictions']])}"
            return resp
        else:
            return "❌ Necesito al menos 3 números. Ej: 'predecir 100 120 115 130 125'"
    
    # Detección de anomalías
    if "anomalias" in mensaje or "anomalías" in mensaje:
        numeros = re.findall(r'\d+(?:\.\d+)?', mensaje)
        if len(numeros) >= 3:
            data = [float(n) for n in numeros]
            anomalies = analytics.detect_anomalies(data)
            
            if anomalies:
                resp = f"⚠️ **Detección de Anomalías**\n"
                resp += f"Se encontraron {len(anomalies)} anomalías en posiciones: {anomalies}\n"
                resp += f"Valores sospechosos: {', '.join([str(data[i]) for i in anomalies])}"
                return resp
            else:
                return "✅ No se detectaron anomalías significativas en los datos"
        return "❌ Necesito al menos 3 números"
    
    # Generación de insights
    if "insights" in mensaje:
        # Cargar datos del proyecto
        datos_proyecto = cargar_json("datos_proyecto", default={})
        if not datos_proyecto:
            # Datos de ejemplo
            datos_proyecto = {
                "ventas": 125000,
                "beneficios": 37500,
                "clientes": 245,
                "historico": [100, 110, 115, 130, 125, 140, 135]
            }
        
        insights = analytics.generate_insights(datos_proyecto)
        
        resp = "💡 **INSIGHTS ESTRATÉGICOS**\n\n"
        for insight in insights:
            resp += f"{insight}\n"
        
        # Recomendaciones automáticas
        resp += "\n🎯 **Recomendaciones:**\n"
        if datos_proyecto.get("beneficios", 0) < datos_proyecto.get("ventas", 1) * 0.2:
            resp += "• Optimizar márgenes de beneficio (actual <20%)\n"
        if datos_proyecto.get("clientes", 0) < 300:
            resp += "• Acelerar estrategia de adquisición de clientes\n"
        
        return resp
    
    # Análisis de sentimiento en feedback
    if "sentimiento" in mensaje and ("feedback" in mensaje or "comentario" in mensaje):
        texto = mensaje.replace("sentimiento", "").replace("feedback", "").replace("comentario", "").strip()
        if texto:
            # Análisis simple de sentimiento
            palabras_positivas = ["bueno", "excelente", "genial", "bien", "positivo", "rápido", "eficiente"]
            palabras_negativas = ["malo", "terrible", "lento", "error", "problema", "falla", "negativo"]
            
            texto_lower = texto.lower()
            score = 0
            for word in palabras_positivas:
                if word in texto_lower:
                    score += 1
            for word in palabras_negativas:
                if word in texto_lower:
                    score -= 1
            
            if score > 0:
                sentimiento = "POSITIVO 😊"
                color = "🟢"
            elif score < 0:
                sentimiento = "NEGATIVO 😞"
                color = "🔴"
            else:
                sentimiento = "NEUTRAL 😐"
                color = "🟡"
            
            return f"{color} **Análisis de sentimiento:** {sentimiento}\nPuntuación: {score}\nTexto analizado: '{texto}'"
        return "❌ Proporciona texto para analizar: 'sentimiento feedback [comentario]'"
    
    # Dashboard ejecutivo
    if "dashboard" in mensaje or "tablero" in mensaje:
        return generar_dashboard_ejecutivo()
    
    return """
📊 **ANÁLISIS ESTRATÉGICO**

Comandos:
• `predecir [números]` - Forecast de tendencias (mínimo 3 números)
• `anomalias [números]` - Detecta valores anómalos
• `insights` - Genera insights automáticos del proyecto
• `sentimiento feedback [texto]` - Análisis de sentimiento
• `dashboard` - Tablero ejecutivo con métricas clave
"""

def generar_dashboard_ejecutivo() -> str:
    """Genera dashboard ejecutivo interactivo"""
    
    # Cargar métricas
    metricas = cargar_json("metricas_dashboard", default={
        "kpi": {
            "ingresos": 500000,
            "gastos": 350000,
            "beneficio": 150000,
            "clientes": 1250,
            "satisfaccion": 4.2,
            "productividad": 87
        },
        "tendencias": {
            "ingresos_3m": [450000, 480000, 500000],
            "clientes_3m": [1100, 1180, 1250]
        }
    })
    
    kpi = metricas.get("kpi", {})
    margen = (kpi.get("beneficio", 0) / kpi.get("ingresos", 1)) * 100
    
    # Análisis de tendencias
    tendencia_ingresos = analytics.forecast_trend(metricas.get("tendencias", {}).get("ingresos_3m", [0,0,0]))
    
    dashboard = f"""
╔══════════════════════════════════════════════════════════════╗
║                    📊 DASHBOARD EJECUTIVO                     ║
║                      {fecha_actual()}                         ║
╠══════════════════════════════════════════════════════════════╣
║  📈 **KPI PRINCIPALES**                                       ║
║  ┌─────────────────────────────────────────────────────┐    ║
║  │ Ingresos:      {kpi.get('ingresos', 0):>12,.0f} CUP    │    ║
║  │ Gastos:        {kpi.get('gastos', 0):>12,.0f} CUP      │    ║
║  │ Beneficio:     {kpi.get('beneficio', 0):>12,.0f} CUP    │    ║
║  │ Margen:        {margen:>12.1f}%                        │    ║
║  │ Clientes:      {kpi.get('clientes', 0):>12,}           │    ║
║  │ Satisfacción:  {kpi.get('satisfaccion', 0):>12.1f}/5   │    ║
║  │ Productividad: {kpi.get('productividad', 0):>12}%      │    ║
║  └─────────────────────────────────────────────────────┘    ║
╠══════════════════════════════════════════════════════════════╣
║  📊 **TENDENCIAS**                                           ║
║  ┌─────────────────────────────────────────────────────┐    ║
║  │ Ingresos: {'📈' if tendencia_ingresos.get('trend') == 'up' else '📉'}      │    ║
║  │ Confianza predicción: {tendencia_ingresos.get('confidence', 0):.1f}%       │    ║
║  │ Próximo trimestre estimado: {tendencia_ingresos.get('next_value', 0):.0f}  │    ║
║  └─────────────────────────────────────────────────────┘    ║
╠══════════════════════════════════════════════════════════════╣
║  🎯 **ACCIONES RECOMENDADAS**                                ║
║  • {'Aumentar inversión en marketing' if kpi.get('margen', 0) > 20 else 'Optimizar costos para mejorar margen'}  ║
║  • {'Expandir equipo comercial' if kpi.get('clientes', 0) < 2000 else 'Fidelizar clientes existentes'}           ║
╚══════════════════════════════════════════════════════════════╝
"""
    
    return dashboard

skill_analytics = analytics_command