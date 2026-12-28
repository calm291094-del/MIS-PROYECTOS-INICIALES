# skills/skill_ceo_leadership.py
# Herramientas de liderazgo y gestión ejecutiva (solo accesible para CEO)
# Incluye: evaluación de equipos, OKRs, feedback ejecutivo, toma de decisiones

from datetime import datetime
from .skill_utils import guardar_json, cargar_json, formatear_moneda, fecha_actual

# Credencial del CEO (puedes cambiarla)
CEO_KEY = "ceo_master_2026"
CEO_ALIASES = ["ceo", "director", "presidente", "ceo@empresa.com"]

def liderazgo_ejecutivo(mensaje: str, usuario: str = None) -> str:
    """
    Comandos (solo CEO):
    - "ceo evaluar equipo ventas"
    - "ceo okr q1 aumentar ventas 20%"
    - "ceo feedback juan rendimiento excelente"
    - "ceo decision contratar nuevo gerente"
    - "ceo metricas equipo"
    - "ceo reuniones pendientes"
    - "ceo agenda hoy"
    - "ceo liderazgo principios"
    """
    
    # Verificar permisos (solo CEO)
    if usuario and usuario.lower() not in CEO_ALIASES:
        return "🔒 Acceso denegado. Esta función es solo para el CEO/Director de la empresa."
    
    mensaje = mensaje.lower()
    
    # === EVALUAR EQUIPO ===
    if "evaluar equipo" in mensaje:
        partes = mensaje.split("evaluar equipo")
        equipo = partes[-1].strip() if len(partes) > 1 else "general"
        
        evaluaciones = cargar_json("evaluaciones_equipo", default={"evaluaciones": []})
        
        if not evaluaciones["evaluaciones"]:
            return f"📊 No hay evaluaciones previas para el equipo '{equipo}'. Usa 'ceo feedback' para agregar."
        
        resp = f"🏆 **Evaluación de equipo: {equipo.upper()}**\n"
        for ev in evaluaciones["evaluaciones"][-5:]:  # últimas 5
            resp += f"- {ev['fecha']}: {ev['equipo']} → {ev['nota']}/10 | {ev['comentario']}\n"
        return resp
    
    # === OKRs (Objetivos y Resultados Clave) ===
    if "okr" in mensaje:
        # Extraer objetivo y métrica
        import re
        objetivo_match = re.search(r'okr\s+([a-záéíóúñ\s]+?)(?:\s+\d+%|\s*$)', mensaje)
        meta_match = re.search(r'(\d+)%', mensaje)
        
        if objetivo_match:
            objetivo = objetivo_match.group(1).strip()
            meta = int(meta_match.group(1)) if meta_match else 100
            
            okrs = cargar_json("okrs", default={"objetivos": []})
            nuevo_okr = {
                "id": len(okrs["objetivos"]) + 1,
                "objetivo": objetivo,
                "meta": f"{meta}%",
                "fecha_inicio": fecha_actual(),
                "estado": "activo"
            }
            okrs["objetivos"].append(nuevo_okr)
            guardar_json("okrs", okrs)
            return f"🎯 OKR registrado: '{objetivo}' con meta {meta}%"
        else:
            # Listar OKRs activos
            okrs = cargar_json("okrs", default={"objetivos": []})
            if not okrs["objetivos"]:
                return "No hay OKRs registrados. Crea uno: 'ceo okr aumentar ventas 25%'"
            resp = "📌 **OKRs Activos:**\n"
            for okr in okrs["objetivos"]:
                if okr.get("estado") == "activo":
                    resp += f"  🎯 {okr['objetivo']} → Meta: {okr['meta']}\n"
            return resp
    
    # === FEEDBACK ejecutivo ===
    if "feedback" in mensaje:
        import re
        persona_match = re.search(r'feedback\s+([a-záéíóúñ]+)', mensaje)
        comentario_match = re.search(r'(excelente|mejorable|regular|bueno|malo|pésimo|destacado)', mensaje)
        
        if not persona_match:
            return "Especifica: 'ceo feedback [nombre] [comentario]'"
        
        persona = persona_match.group(1)
        comentario = comentario_match.group(1) if comentario_match else "sin calificación"
        
        feedbacks = cargar_json("feedback_ceo", default={"feedbacks": []})
        feedbacks["feedbacks"].append({
            "para": persona,
            "comentario": comentario,
            "fecha": fecha_actual()
        })
        guardar_json("feedback_ceo", feedbacks)
        return f"📝 Feedback registrado para '{persona}': {comentario}"
    
    # === DECISIONES ejecutivas ===
    if "decision" in mensaje:
        decision_texto = mensaje.replace("decision", "").strip()
        if not decision_texto:
            return "¿Qué decisión quieres registrar? Ej: 'ceo decision contratar nuevo CTO'"
        
        decisiones = cargar_json("decisiones_ceo", default={"decisiones": []})
        decisiones["decisiones"].append({
            "decision": decision_texto,
            "fecha": fecha_actual(),
            "implementada": False
        })
        guardar_json("decisiones_ceo", decisiones)
        return f"✅ Decisión ejecutiva registrada: '{decision_texto}'\n📌 Pendiente de implementación."
    
    # === MÉTRICAS de equipo ===
    if "metricas" in mensaje or "métricas" in mensaje:
        metricas = cargar_json("metricas_equipo", default={
            "productividad": 85,
            "clima_laboral": 78,
            "rotacion": 5,
            "cumplimiento_objetivos": 82
        })
        return f"""
📊 **PANEL DE LIDERAZGO (CEO)**

🏭 Productividad del equipo: {metricas.get('productividad', 0)}%
😊 Clima laboral: {metricas.get('clima_laboral', 0)}%
🔄 Rotación de personal: {metricas.get('rotacion', 0)}%
🎯 Cumplimiento de objetivos: {metricas.get('cumplimiento_objetivos', 0)}%

💡 *Actualiza métricas: modifica el archivo data/metricas_equipo.json*
"""
    
    # === REUNIONES pendientes ===
    if "reuniones" in mensaje:
        reuniones = cargar_json("reuniones", default={"pendientes": []})
        if not reuniones["pendientes"]:
            return "📅 No hay reuniones pendientes registradas."
        resp = "🗓️ **Reuniones pendientes (CEO):**\n"
        for r in reuniones["pendientes"]:
            resp += f"  • {r.get('tema', 'Sin tema')} - {r.get('fecha', 'Sin fecha')}\n"
        return resp
    
    # === AGENDA del día ===
    if "agenda" in mensaje:
        agenda = cargar_json("agenda_ceo", default={"hoy": []})
        hoy = datetime.now().strftime("%Y-%m-%d")
        if not agenda["hoy"]:
            return f"📋 Agenda para hoy ({hoy}) vacía. Usa 'ceo reunion agregar [tema]'"
        resp = f"📅 **Agenda del CEO - {hoy}**\n"
        for item in agenda["hoy"]:
            resp += f"  ⏰ {item.get('hora', '??:??')} - {item.get('actividad')}\n"
        return resp
    
    # === PRINCIPIOS de liderazgo ===
    if "liderazgo" in mensaje and "principios" in mensaje:
        return """
🏛️ **PRINCIPIOS DE LIDERAZGO EJECUTIVO**

1. 🎯 **Visión clara**: Define el norte, el equipo traza el camino.
2. 🤝 **Delegación inteligente**: No hagas lo que otros pueden hacer.
3. 📊 **Decisiones basadas en datos**: Intuición + evidencia.
4. 🔥 **Liderazgo servicial**: Tu éxito es el éxito de tu equipo.
5. 💬 **Feedback continuo**: No esperes a la evaluación anual.
6. 🛡️ **Asume riesgos calculados**: El estancamiento es más peligroso.
7. 🌱 **Cultiva líderes**: Tu legado son las personas que formaste.

*Frase del día: "Los empleados no renuncian a las empresas, renuncian a los malos jefes"*
"""
    
    # Comando por defecto
    return """
📌 **COMANDOS DE LIDERAZGO (CEO)**

• `ceo evaluar equipo [nombre]` - Ver evaluaciones del equipo
• `ceo okr [objetivo] [%]` - Registrar OKR con meta
• `ceo feedback [nombre] [comentario]` - Dar feedback ejecutivo
• `ceo decision [decisión]` - Registrar decisión importante
• `ceo metricas` - Ver métricas clave del equipo
• `ceo reuniones` - Listar reuniones pendientes
• `ceo agenda hoy` - Ver agenda diaria
• `ceo liderazgo principios` - Mostrar principios de liderazgo
"""

# Exportar skill
skill_ceo_leadership = liderazgo_ejecutivo