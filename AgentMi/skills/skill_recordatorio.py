# skills/skill_recordatorio.py
# Recordatorios simples (fecha, texto). Persistencia en JSON.

from datetime import datetime
from .skill_utils import guardar_json, cargar_json, fecha_actual

def recordatorio(mensaje: str) -> str:
    """
    Uso: "recuerda revisar inventario el 2026-05-10"
    "recordatorio mañana a las 10am reunión"
    "lista recordatorios"
    """
    mensaje = mensaje.lower()
    if "lista" in mensaje:
        records = cargar_json("recordatorios", default=[])
        if not records:
            return "No hay recordatorios pendientes."
        respuesta = "⏰ **Recordatorios:**\n"
        for r in records:
            respuesta += f"- {r['fecha']}: {r['texto']}\n"
        return respuesta
    
    # Detectar fecha
    import re
    fecha_match = re.search(r'\d{4}-\d{2}-\d{2}', mensaje)
    if not fecha_match:
        # intentar palabras relativas: hoy, mañana
        if "mañana" in mensaje:
            from datetime import timedelta
            fecha_obj = datetime.now() + timedelta(days=1)
            fecha_str = fecha_obj.strftime("%Y-%m-%d")
        elif "hoy" in mensaje:
            fecha_str = datetime.now().strftime("%Y-%m-%d")
        elif "semana" in mensaje:
            fecha_obj = datetime.now() + timedelta(days=7)
            fecha_str = fecha_obj.strftime("%Y-%m-%d")
        else:
            return "No entendí la fecha. Usa formato YYYY-MM-DD o palabras: hoy, mañana."
    else:
        fecha_str = fecha_match.group(0)
    
    # Extraer el texto del recordatorio (lo que sigue a la fecha)
    partes = mensaje.split()
    # buscar índice donde aparece la fecha
    idx = -1
    for i, p in enumerate(partes):
        if re.match(r'\d{4}-\d{2}-\d{2}', p):
            idx = i
            break
    if idx != -1:
        texto = " ".join(partes[idx+1:])
    else:
        # sin fecha explícita, todo después de la palabra relativa
        texto = mensaje.split("mañana")[-1] if "mañana" in mensaje else mensaje.split("hoy")[-1]
    
    if not texto.strip():
        texto = "Recordatorio sin descripción"
    
    record = {"fecha": fecha_str, "texto": texto.strip(), "creado": fecha_actual()}
    records = cargar_json("recordatorios", default=[])
    records.append(record)
    guardar_json("recordatorios", records)
    return f"✅ Recordatorio guardado para el {fecha_str}: {texto}"

skill_recordatorio = recordatorio